//! Linux GPU compute. Drivers and shader compilers are optional at runtime.
//! All three backends use the same expanded DAG, register numbering and Gate-0 flags.
use crate::{
    dag::{DagArena, Node},
    exact_eval::{self, Complex, ExactVal},
};
use std::{
    ffi::{c_char, c_void, CStr, CString},
    ptr, slice,
    sync::{Mutex, OnceLock},
};

#[link(name = "dl")]
extern "C" {
    fn dlopen(name: *const c_char, flags: i32) -> *mut c_void;
    fn dlsym(handle: *mut c_void, name: *const c_char) -> *mut c_void;
    fn dlclose(handle: *mut c_void) -> i32;
}
struct Library(*mut c_void);
// Driver handles are process-wide. All context operations are mutex-protected.
unsafe impl Send for Library {}
impl Library {
    fn open(names: &[&str]) -> Result<Self, String> {
        for name in names {
            let s = CString::new(*name).unwrap();
            let h = unsafe { dlopen(s.as_ptr(), 2) };
            if !h.is_null() {
                return Ok(Self(h));
            }
        }
        Err(format!("missing {}", names.join(" or ")))
    }
    unsafe fn symbol<T: Copy>(&self, name: &CStr) -> Result<T, String> {
        let p = dlsym(self.0, name.as_ptr());
        if p.is_null() {
            return Err(format!("missing {}", name.to_string_lossy()));
        }
        Ok(std::mem::transmute_copy(&p))
    }
}
impl Drop for Library {
    fn drop(&mut self) {
        unsafe {
            dlclose(self.0);
        }
    }
}

#[derive(Debug)]
pub struct WavefrontDag {
    pub levels: Vec<Vec<(u32, u32, u32)>>,
    pub roots: Vec<u32>,
    registers: usize,
}
impl WavefrontDag {
    pub fn new(trees: &[&[u8]]) -> Result<Self, &'static str> {
        if trees.is_empty() {
            return Err("empty forest");
        }
        let mut a = DagArena::new();
        let mut roots = Vec::new();
        let mut reachable = std::collections::BTreeSet::new();
        for bytes in trees {
            let root = a.deserialize_tree(bytes)?;
            let root = a.expand_macros(root);
            reachable.extend(a.postorder(root));
            roots.push(root);
        }
        let mut reg = std::collections::HashMap::new();
        let mut levels: Vec<Vec<(u32, u32, u32)>> = vec![];
        let mut registers = 4usize;
        for id in reachable {
            let dst = match a.node(id) {
                Node::Leaf(k @ 0..=3) => k as u32,
                Node::Leaf(_) => return Err("structural marker in expression"),
                Node::Eml(l, r) => {
                    let level = a.metadata(id).depth as usize;
                    levels.resize_with(level.max(levels.len()), Vec::new);
                    let dst = registers.try_into().map_err(|_| "register overflow")?;
                    levels[level - 1].push((dst, reg[&l], reg[&r]));
                    registers += 1;
                    dst
                }
            };
            reg.insert(id, dst);
        }
        Ok(Self {
            levels,
            roots: roots.iter().map(|id| reg[id]).collect(),
            registers,
        })
    }
    pub fn stats(&self) -> (usize, usize, usize, f64) {
        let gates = self.registers - 4;
        let depth = self.levels.len();
        (
            gates,
            depth,
            self.levels.iter().map(Vec::len).max().unwrap_or(0),
            if depth == 0 {
                0.
            } else {
                gates as f64 / depth as f64
            },
        )
    }
}
pub fn wavefront_stats(trees: &[&[u8]]) -> Result<(usize, usize, usize, f64), &'static str> {
    Ok(WavefrontDag::new(trees)?.stats())
}

// One dispatch uses a packed storage buffer. Offsets are in 64-bit words.
// Eval uses four separate register-major planes: real, imaginary, phase and flags.
#[repr(C)]
#[derive(Default, Clone, Copy)]
struct Params {
    rows: u32,
    points: u32,
    right_rows: u32,
    bits: u32,
    right: u32,
    output: u32,
    keys: u32,
    valid: u32,
    plane: u32,
    ops: u32,
    op_count: u32,
    groups_x: u32,
    tiny: f64,
}
#[derive(Copy, Clone)]
enum Kernel {
    Keys,
    Join,
    Wave,
    CopyRegs,
    RealWave,
}
#[derive(Copy, Clone)]
struct Dispatch {
    kind: Kernel,
    p: Params,
    x: u32,
    y: u32,
}
impl Dispatch {
    fn linear(kind: Kernel, mut p: Params, items: u32) -> Self {
        let groups = items.div_ceil(64);
        let x = groups.clamp(1, 65535);
        p.groups_x = x;
        Self {
            kind,
            p,
            x,
            y: groups.div_ceil(x),
        }
    }
}
#[allow(non_snake_case, dead_code)]
mod vk {
    use super::*;
    #[repr(C)]
    pub struct ApplicationInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub pApplicationName: *const c_char,
        pub applicationVersion: u32,
        pub pEngineName: *const c_char,
        pub engineVersion: u32,
        pub apiVersion: u32,
    }
    impl Default for ApplicationInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 0;
            s
        }
    }
    #[repr(C)]
    pub struct InstanceCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub pApplicationInfo: *const ApplicationInfo,
        pub enabledLayerCount: u32,
        pub ppEnabledLayerNames: *const *const c_char,
        pub enabledExtensionCount: u32,
        pub ppEnabledExtensionNames: *const *const c_char,
    }
    impl Default for InstanceCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 1;
            s
        }
    }
    #[repr(C)]
    pub struct PhysicalDeviceFeatures {
        pub robustBufferAccess: u32,
        pub fullDrawIndexUint32: u32,
        pub imageCubeArray: u32,
        pub independentBlend: u32,
        pub geometryShader: u32,
        pub tessellationShader: u32,
        pub sampleRateShading: u32,
        pub dualSrcBlend: u32,
        pub logicOp: u32,
        pub multiDrawIndirect: u32,
        pub drawIndirectFirstInstance: u32,
        pub depthClamp: u32,
        pub depthBiasClamp: u32,
        pub fillModeNonSolid: u32,
        pub depthBounds: u32,
        pub wideLines: u32,
        pub largePoints: u32,
        pub alphaToOne: u32,
        pub multiViewport: u32,
        pub samplerAnisotropy: u32,
        pub textureCompressionETC2: u32,
        pub textureCompressionASTC_LDR: u32,
        pub textureCompressionBC: u32,
        pub occlusionQueryPrecise: u32,
        pub pipelineStatisticsQuery: u32,
        pub vertexPipelineStoresAndAtomics: u32,
        pub fragmentStoresAndAtomics: u32,
        pub shaderTessellationAndGeometryPointSize: u32,
        pub shaderImageGatherExtended: u32,
        pub shaderStorageImageExtendedFormats: u32,
        pub shaderStorageImageMultisample: u32,
        pub shaderStorageImageReadWithoutFormat: u32,
        pub shaderStorageImageWriteWithoutFormat: u32,
        pub shaderUniformBufferArrayDynamicIndexing: u32,
        pub shaderSampledImageArrayDynamicIndexing: u32,
        pub shaderStorageBufferArrayDynamicIndexing: u32,
        pub shaderStorageImageArrayDynamicIndexing: u32,
        pub shaderClipDistance: u32,
        pub shaderCullDistance: u32,
        pub shaderFloat64: u32,
        pub shaderInt64: u32,
        pub shaderInt16: u32,
        pub shaderResourceResidency: u32,
        pub shaderResourceMinLod: u32,
        pub sparseBinding: u32,
        pub sparseResidencyBuffer: u32,
        pub sparseResidencyImage2D: u32,
        pub sparseResidencyImage3D: u32,
        pub sparseResidency2Samples: u32,
        pub sparseResidency4Samples: u32,
        pub sparseResidency8Samples: u32,
        pub sparseResidency16Samples: u32,
        pub sparseResidencyAliased: u32,
        pub variableMultisampleRate: u32,
        pub inheritedQueries: u32,
    }
    impl Default for PhysicalDeviceFeatures {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct PhysicalDeviceLimits {
        pub maxImageDimension1D: u32,
        pub maxImageDimension2D: u32,
        pub maxImageDimension3D: u32,
        pub maxImageDimensionCube: u32,
        pub maxImageArrayLayers: u32,
        pub maxTexelBufferElements: u32,
        pub maxUniformBufferRange: u32,
        pub maxStorageBufferRange: u32,
        pub maxPushConstantsSize: u32,
        pub maxMemoryAllocationCount: u32,
        pub maxSamplerAllocationCount: u32,
        pub bufferImageGranularity: u64,
        pub sparseAddressSpaceSize: u64,
        pub maxBoundDescriptorSets: u32,
        pub maxPerStageDescriptorSamplers: u32,
        pub maxPerStageDescriptorUniformBuffers: u32,
        pub maxPerStageDescriptorStorageBuffers: u32,
        pub maxPerStageDescriptorSampledImages: u32,
        pub maxPerStageDescriptorStorageImages: u32,
        pub maxPerStageDescriptorInputAttachments: u32,
        pub maxPerStageResources: u32,
        pub maxDescriptorSetSamplers: u32,
        pub maxDescriptorSetUniformBuffers: u32,
        pub maxDescriptorSetUniformBuffersDynamic: u32,
        pub maxDescriptorSetStorageBuffers: u32,
        pub maxDescriptorSetStorageBuffersDynamic: u32,
        pub maxDescriptorSetSampledImages: u32,
        pub maxDescriptorSetStorageImages: u32,
        pub maxDescriptorSetInputAttachments: u32,
        pub maxVertexInputAttributes: u32,
        pub maxVertexInputBindings: u32,
        pub maxVertexInputAttributeOffset: u32,
        pub maxVertexInputBindingStride: u32,
        pub maxVertexOutputComponents: u32,
        pub maxTessellationGenerationLevel: u32,
        pub maxTessellationPatchSize: u32,
        pub maxTessellationControlPerVertexInputComponents: u32,
        pub maxTessellationControlPerVertexOutputComponents: u32,
        pub maxTessellationControlPerPatchOutputComponents: u32,
        pub maxTessellationControlTotalOutputComponents: u32,
        pub maxTessellationEvaluationInputComponents: u32,
        pub maxTessellationEvaluationOutputComponents: u32,
        pub maxGeometryShaderInvocations: u32,
        pub maxGeometryInputComponents: u32,
        pub maxGeometryOutputComponents: u32,
        pub maxGeometryOutputVertices: u32,
        pub maxGeometryTotalOutputComponents: u32,
        pub maxFragmentInputComponents: u32,
        pub maxFragmentOutputAttachments: u32,
        pub maxFragmentDualSrcAttachments: u32,
        pub maxFragmentCombinedOutputResources: u32,
        pub maxComputeSharedMemorySize: u32,
        pub maxComputeWorkGroupCount: [u32; 3],
        pub maxComputeWorkGroupInvocations: u32,
        pub maxComputeWorkGroupSize: [u32; 3],
        pub subPixelPrecisionBits: u32,
        pub subTexelPrecisionBits: u32,
        pub mipmapPrecisionBits: u32,
        pub maxDrawIndexedIndexValue: u32,
        pub maxDrawIndirectCount: u32,
        pub maxSamplerLodBias: f32,
        pub maxSamplerAnisotropy: f32,
        pub maxViewports: u32,
        pub maxViewportDimensions: [u32; 2],
        pub viewportBoundsRange: [f32; 2],
        pub viewportSubPixelBits: u32,
        pub minMemoryMapAlignment: usize,
        pub minTexelBufferOffsetAlignment: u64,
        pub minUniformBufferOffsetAlignment: u64,
        pub minStorageBufferOffsetAlignment: u64,
        pub minTexelOffset: i32,
        pub maxTexelOffset: u32,
        pub minTexelGatherOffset: i32,
        pub maxTexelGatherOffset: u32,
        pub minInterpolationOffset: f32,
        pub maxInterpolationOffset: f32,
        pub subPixelInterpolationOffsetBits: u32,
        pub maxFramebufferWidth: u32,
        pub maxFramebufferHeight: u32,
        pub maxFramebufferLayers: u32,
        pub framebufferColorSampleCounts: u32,
        pub framebufferDepthSampleCounts: u32,
        pub framebufferStencilSampleCounts: u32,
        pub framebufferNoAttachmentsSampleCounts: u32,
        pub maxColorAttachments: u32,
        pub sampledImageColorSampleCounts: u32,
        pub sampledImageIntegerSampleCounts: u32,
        pub sampledImageDepthSampleCounts: u32,
        pub sampledImageStencilSampleCounts: u32,
        pub storageImageSampleCounts: u32,
        pub maxSampleMaskWords: u32,
        pub timestampComputeAndGraphics: u32,
        pub timestampPeriod: f32,
        pub maxClipDistances: u32,
        pub maxCullDistances: u32,
        pub maxCombinedClipAndCullDistances: u32,
        pub discreteQueuePriorities: u32,
        pub pointSizeRange: [f32; 2],
        pub lineWidthRange: [f32; 2],
        pub pointSizeGranularity: f32,
        pub lineWidthGranularity: f32,
        pub strictLines: u32,
        pub standardSampleLocations: u32,
        pub optimalBufferCopyOffsetAlignment: u64,
        pub optimalBufferCopyRowPitchAlignment: u64,
        pub nonCoherentAtomSize: u64,
    }
    impl Default for PhysicalDeviceLimits {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct PhysicalDeviceSparseProperties {
        pub residencyStandard2DBlockShape: u32,
        pub residencyStandard2DMultisampleBlockShape: u32,
        pub residencyStandard3DBlockShape: u32,
        pub residencyAlignedMipSize: u32,
        pub residencyNonResidentStrict: u32,
    }
    impl Default for PhysicalDeviceSparseProperties {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct PhysicalDeviceProperties {
        pub apiVersion: u32,
        pub driverVersion: u32,
        pub vendorID: u32,
        pub deviceID: u32,
        pub deviceType: u32,
        pub deviceName: [c_char; 256],
        pub pipelineCacheUUID: [u8; 16],
        pub limits: PhysicalDeviceLimits,
        pub sparseProperties: PhysicalDeviceSparseProperties,
    }
    impl Default for PhysicalDeviceProperties {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct Extent3D {
        pub width: u32,
        pub height: u32,
        pub depth: u32,
    }
    impl Default for Extent3D {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct QueueFamilyProperties {
        pub queueFlags: u32,
        pub queueCount: u32,
        pub timestampValidBits: u32,
        pub minImageTransferGranularity: Extent3D,
    }
    impl Default for QueueFamilyProperties {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct DeviceQueueCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub queueFamilyIndex: u32,
        pub queueCount: u32,
        pub pQueuePriorities: *const f32,
    }
    impl Default for DeviceQueueCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 2;
            s
        }
    }
    #[repr(C)]
    pub struct DeviceCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub queueCreateInfoCount: u32,
        pub pQueueCreateInfos: *const DeviceQueueCreateInfo,
        pub enabledLayerCount: u32,
        pub ppEnabledLayerNames: *const *const c_char,
        pub enabledExtensionCount: u32,
        pub ppEnabledExtensionNames: *const *const c_char,
        pub pEnabledFeatures: *const PhysicalDeviceFeatures,
    }
    impl Default for DeviceCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 3;
            s
        }
    }
    #[repr(C)]
    pub struct MemoryType {
        pub propertyFlags: u32,
        pub heapIndex: u32,
    }
    impl Default for MemoryType {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct MemoryHeap {
        pub size: u64,
        pub flags: u32,
    }
    impl Default for MemoryHeap {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct PhysicalDeviceMemoryProperties {
        pub memoryTypeCount: u32,
        pub memoryTypes: [MemoryType; 32],
        pub memoryHeapCount: u32,
        pub memoryHeaps: [MemoryHeap; 16],
    }
    impl Default for PhysicalDeviceMemoryProperties {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct ShaderModuleCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub codeSize: usize,
        pub pCode: *const u32,
    }
    impl Default for ShaderModuleCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 16;
            s
        }
    }
    #[repr(C)]
    pub struct DescriptorSetLayoutBinding {
        pub binding: u32,
        pub descriptorType: u32,
        pub descriptorCount: u32,
        pub stageFlags: u32,
        pub pImmutableSamplers: *const usize,
    }
    impl Default for DescriptorSetLayoutBinding {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct DescriptorSetLayoutCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub bindingCount: u32,
        pub pBindings: *const DescriptorSetLayoutBinding,
    }
    impl Default for DescriptorSetLayoutCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 32;
            s
        }
    }
    #[repr(C)]
    pub struct PushConstantRange {
        pub stageFlags: u32,
        pub offset: u32,
        pub size: u32,
    }
    impl Default for PushConstantRange {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct PipelineLayoutCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub setLayoutCount: u32,
        pub pSetLayouts: *const usize,
        pub pushConstantRangeCount: u32,
        pub pPushConstantRanges: *const PushConstantRange,
    }
    impl Default for PipelineLayoutCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 30;
            s
        }
    }
    #[repr(C)]
    pub struct PipelineShaderStageCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub stage: u32,
        pub module: usize,
        pub pName: *const c_char,
        pub pSpecializationInfo: *const c_void,
    }
    impl Default for PipelineShaderStageCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 18;
            s
        }
    }
    #[repr(C)]
    pub struct ComputePipelineCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub stage: PipelineShaderStageCreateInfo,
        pub layout: usize,
        pub basePipelineHandle: usize,
        pub basePipelineIndex: i32,
    }
    impl Default for ComputePipelineCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 29;
            s
        }
    }
    #[repr(C)]
    pub struct CommandPoolCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub queueFamilyIndex: u32,
    }
    impl Default for CommandPoolCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 39;
            s
        }
    }
    #[repr(C)]
    pub struct CommandBufferAllocateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub commandPool: usize,
        pub level: u32,
        pub commandBufferCount: u32,
    }
    impl Default for CommandBufferAllocateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 40;
            s
        }
    }
    #[repr(C)]
    pub struct DescriptorPoolSize {
        pub ty: u32,
        pub descriptorCount: u32,
    }
    impl Default for DescriptorPoolSize {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct DescriptorPoolCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub maxSets: u32,
        pub poolSizeCount: u32,
        pub pPoolSizes: *const DescriptorPoolSize,
    }
    impl Default for DescriptorPoolCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 33;
            s
        }
    }
    #[repr(C)]
    pub struct DescriptorSetAllocateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub descriptorPool: usize,
        pub descriptorSetCount: u32,
        pub pSetLayouts: *const usize,
    }
    impl Default for DescriptorSetAllocateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 34;
            s
        }
    }
    #[repr(C)]
    pub struct BufferCreateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub size: u64,
        pub usage: u32,
        pub sharingMode: u32,
        pub queueFamilyIndexCount: u32,
        pub pQueueFamilyIndices: *const u32,
    }
    impl Default for BufferCreateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 12;
            s
        }
    }
    #[repr(C)]
    pub struct MemoryRequirements {
        pub size: u64,
        pub alignment: u64,
        pub memoryTypeBits: u32,
    }
    impl Default for MemoryRequirements {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct MemoryAllocateInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub allocationSize: u64,
        pub memoryTypeIndex: u32,
    }
    impl Default for MemoryAllocateInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 5;
            s
        }
    }
    #[repr(C)]
    pub struct DescriptorBufferInfo {
        pub buffer: usize,
        pub offset: u64,
        pub range: u64,
    }
    impl Default for DescriptorBufferInfo {
        fn default() -> Self {
            unsafe { std::mem::zeroed() }
        }
    }
    #[repr(C)]
    pub struct WriteDescriptorSet {
        pub sType: u32,
        pub pNext: *const c_void,
        pub dstSet: usize,
        pub dstBinding: u32,
        pub dstArrayElement: u32,
        pub descriptorCount: u32,
        pub descriptorType: u32,
        pub pImageInfo: *const c_void,
        pub pBufferInfo: *const DescriptorBufferInfo,
        pub pTexelBufferView: *const usize,
    }
    impl Default for WriteDescriptorSet {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 35;
            s
        }
    }
    #[repr(C)]
    pub struct CommandBufferBeginInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub flags: u32,
        pub pInheritanceInfo: *const c_void,
    }
    impl Default for CommandBufferBeginInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 42;
            s
        }
    }
    #[repr(C)]
    pub struct MemoryBarrier {
        pub sType: u32,
        pub pNext: *const c_void,
        pub srcAccessMask: u32,
        pub dstAccessMask: u32,
    }
    impl Default for MemoryBarrier {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 46;
            s
        }
    }
    #[repr(C)]
    pub struct SubmitInfo {
        pub sType: u32,
        pub pNext: *const c_void,
        pub waitSemaphoreCount: u32,
        pub pWaitSemaphores: *const usize,
        pub pWaitDstStageMask: *const u32,
        pub commandBufferCount: u32,
        pub pCommandBuffers: *const usize,
        pub signalSemaphoreCount: u32,
        pub pSignalSemaphores: *const usize,
    }
    impl Default for SubmitInfo {
        fn default() -> Self {
            let mut s: Self = unsafe { std::mem::zeroed() };
            s.sType = 4;
            s
        }
    }
    pub struct Api {
        pub DestroyInstance: unsafe extern "system" fn(usize, *const c_void),
        pub EnumeratePhysicalDevices: unsafe extern "system" fn(usize, *mut u32, *mut usize) -> i32,
        pub GetPhysicalDeviceProperties:
            unsafe extern "system" fn(usize, *mut PhysicalDeviceProperties),
        pub GetPhysicalDeviceFeatures:
            unsafe extern "system" fn(usize, *mut PhysicalDeviceFeatures),
        pub GetPhysicalDeviceQueueFamilyProperties:
            unsafe extern "system" fn(usize, *mut u32, *mut QueueFamilyProperties),
        pub GetPhysicalDeviceMemoryProperties:
            unsafe extern "system" fn(usize, *mut PhysicalDeviceMemoryProperties),
        pub CreateDevice: unsafe extern "system" fn(
            usize,
            *const DeviceCreateInfo,
            *const c_void,
            *mut usize,
        ) -> i32,
        pub DestroyDevice: unsafe extern "system" fn(usize, *const c_void),
        pub GetDeviceQueue: unsafe extern "system" fn(usize, u32, u32, *mut usize),
        pub CreateShaderModule: unsafe extern "system" fn(
            usize,
            *const ShaderModuleCreateInfo,
            *const c_void,
            *mut usize,
        ) -> i32,
        pub DestroyShaderModule: unsafe extern "system" fn(usize, usize, *const c_void),
        pub CreateDescriptorSetLayout: unsafe extern "system" fn(
            usize,
            *const DescriptorSetLayoutCreateInfo,
            *const c_void,
            *mut usize,
        ) -> i32,
        pub DestroyDescriptorSetLayout: unsafe extern "system" fn(usize, usize, *const c_void),
        pub CreatePipelineLayout: unsafe extern "system" fn(
            usize,
            *const PipelineLayoutCreateInfo,
            *const c_void,
            *mut usize,
        ) -> i32,
        pub DestroyPipelineLayout: unsafe extern "system" fn(usize, usize, *const c_void),
        pub CreateComputePipelines: unsafe extern "system" fn(
            usize,
            usize,
            u32,
            *const ComputePipelineCreateInfo,
            *const c_void,
            *mut usize,
        ) -> i32,
        pub DestroyPipeline: unsafe extern "system" fn(usize, usize, *const c_void),
        pub CreateCommandPool: unsafe extern "system" fn(
            usize,
            *const CommandPoolCreateInfo,
            *const c_void,
            *mut usize,
        ) -> i32,
        pub DestroyCommandPool: unsafe extern "system" fn(usize, usize, *const c_void),
        pub AllocateCommandBuffers:
            unsafe extern "system" fn(usize, *const CommandBufferAllocateInfo, *mut usize) -> i32,
        pub CreateDescriptorPool: unsafe extern "system" fn(
            usize,
            *const DescriptorPoolCreateInfo,
            *const c_void,
            *mut usize,
        ) -> i32,
        pub DestroyDescriptorPool: unsafe extern "system" fn(usize, usize, *const c_void),
        pub AllocateDescriptorSets:
            unsafe extern "system" fn(usize, *const DescriptorSetAllocateInfo, *mut usize) -> i32,
        pub CreateBuffer: unsafe extern "system" fn(
            usize,
            *const BufferCreateInfo,
            *const c_void,
            *mut usize,
        ) -> i32,
        pub DestroyBuffer: unsafe extern "system" fn(usize, usize, *const c_void),
        pub GetBufferMemoryRequirements:
            unsafe extern "system" fn(usize, usize, *mut MemoryRequirements),
        pub AllocateMemory: unsafe extern "system" fn(
            usize,
            *const MemoryAllocateInfo,
            *const c_void,
            *mut usize,
        ) -> i32,
        pub FreeMemory: unsafe extern "system" fn(usize, usize, *const c_void),
        pub BindBufferMemory: unsafe extern "system" fn(usize, usize, usize, u64) -> i32,
        pub MapMemory:
            unsafe extern "system" fn(usize, usize, u64, u64, u32, *mut *mut c_void) -> i32,
        pub UnmapMemory: unsafe extern "system" fn(usize, usize),
        pub UpdateDescriptorSets:
            unsafe extern "system" fn(usize, u32, *const WriteDescriptorSet, u32, *const c_void),
        pub ResetCommandPool: unsafe extern "system" fn(usize, usize, u32) -> i32,
        pub BeginCommandBuffer:
            unsafe extern "system" fn(usize, *const CommandBufferBeginInfo) -> i32,
        pub EndCommandBuffer: unsafe extern "system" fn(usize) -> i32,
        pub CmdBindPipeline: unsafe extern "system" fn(usize, u32, usize),
        pub CmdBindDescriptorSets:
            unsafe extern "system" fn(usize, u32, usize, u32, u32, *const usize, u32, *const u32),
        pub CmdPushConstants: unsafe extern "system" fn(usize, usize, u32, u32, u32, *const c_void),
        pub CmdDispatch: unsafe extern "system" fn(usize, u32, u32, u32),
        pub CmdPipelineBarrier: unsafe extern "system" fn(
            usize,
            u32,
            u32,
            u32,
            u32,
            *const MemoryBarrier,
            u32,
            *const c_void,
            u32,
            *const c_void,
        ),
        pub QueueSubmit: unsafe extern "system" fn(usize, u32, *const SubmitInfo, usize) -> i32,
        pub QueueWaitIdle: unsafe extern "system" fn(usize) -> i32,
    }
    pub type GetProc = unsafe extern "system" fn(usize, *const c_char) -> *mut c_void;
    pub unsafe fn proc<T: Copy>(get: GetProc, instance: usize, n: &CStr) -> Result<T, String> {
        let p = get(instance, n.as_ptr());
        if p.is_null() {
            Err(n.to_string_lossy().into_owned())
        } else {
            Ok(std::mem::transmute_copy(&p))
        }
    }
    impl Api {
        pub unsafe fn load(get: GetProc, i: usize) -> Result<Self, String> {
            Ok(Self {
                DestroyInstance: proc(get, i, c"vkDestroyInstance")?,
                EnumeratePhysicalDevices: proc(get, i, c"vkEnumeratePhysicalDevices")?,
                GetPhysicalDeviceProperties: proc(get, i, c"vkGetPhysicalDeviceProperties")?,
                GetPhysicalDeviceFeatures: proc(get, i, c"vkGetPhysicalDeviceFeatures")?,
                GetPhysicalDeviceQueueFamilyProperties: proc(
                    get,
                    i,
                    c"vkGetPhysicalDeviceQueueFamilyProperties",
                )?,
                GetPhysicalDeviceMemoryProperties: proc(
                    get,
                    i,
                    c"vkGetPhysicalDeviceMemoryProperties",
                )?,
                CreateDevice: proc(get, i, c"vkCreateDevice")?,
                DestroyDevice: proc(get, i, c"vkDestroyDevice")?,
                GetDeviceQueue: proc(get, i, c"vkGetDeviceQueue")?,
                CreateShaderModule: proc(get, i, c"vkCreateShaderModule")?,
                DestroyShaderModule: proc(get, i, c"vkDestroyShaderModule")?,
                CreateDescriptorSetLayout: proc(get, i, c"vkCreateDescriptorSetLayout")?,
                DestroyDescriptorSetLayout: proc(get, i, c"vkDestroyDescriptorSetLayout")?,
                CreatePipelineLayout: proc(get, i, c"vkCreatePipelineLayout")?,
                DestroyPipelineLayout: proc(get, i, c"vkDestroyPipelineLayout")?,
                CreateComputePipelines: proc(get, i, c"vkCreateComputePipelines")?,
                DestroyPipeline: proc(get, i, c"vkDestroyPipeline")?,
                CreateCommandPool: proc(get, i, c"vkCreateCommandPool")?,
                DestroyCommandPool: proc(get, i, c"vkDestroyCommandPool")?,
                AllocateCommandBuffers: proc(get, i, c"vkAllocateCommandBuffers")?,
                CreateDescriptorPool: proc(get, i, c"vkCreateDescriptorPool")?,
                DestroyDescriptorPool: proc(get, i, c"vkDestroyDescriptorPool")?,
                AllocateDescriptorSets: proc(get, i, c"vkAllocateDescriptorSets")?,
                CreateBuffer: proc(get, i, c"vkCreateBuffer")?,
                DestroyBuffer: proc(get, i, c"vkDestroyBuffer")?,
                GetBufferMemoryRequirements: proc(get, i, c"vkGetBufferMemoryRequirements")?,
                AllocateMemory: proc(get, i, c"vkAllocateMemory")?,
                FreeMemory: proc(get, i, c"vkFreeMemory")?,
                BindBufferMemory: proc(get, i, c"vkBindBufferMemory")?,
                MapMemory: proc(get, i, c"vkMapMemory")?,
                UnmapMemory: proc(get, i, c"vkUnmapMemory")?,
                UpdateDescriptorSets: proc(get, i, c"vkUpdateDescriptorSets")?,
                ResetCommandPool: proc(get, i, c"vkResetCommandPool")?,
                BeginCommandBuffer: proc(get, i, c"vkBeginCommandBuffer")?,
                EndCommandBuffer: proc(get, i, c"vkEndCommandBuffer")?,
                CmdBindPipeline: proc(get, i, c"vkCmdBindPipeline")?,
                CmdBindDescriptorSets: proc(get, i, c"vkCmdBindDescriptorSets")?,
                CmdPushConstants: proc(get, i, c"vkCmdPushConstants")?,
                CmdDispatch: proc(get, i, c"vkCmdDispatch")?,
                CmdPipelineBarrier: proc(get, i, c"vkCmdPipelineBarrier")?,
                QueueSubmit: proc(get, i, c"vkQueueSubmit")?,
                QueueWaitIdle: proc(get, i, c"vkQueueWaitIdle")?,
            })
        }
    }
}

const GLSL: &str = r#"#version 450
#extension GL_ARB_gpu_shader_fp64 : require
#extension GL_ARB_gpu_shader_int64 : require
layout(local_size_x=64) in;
layout(set=0,binding=0,std430) buffer Data {uint64_t w[];};
layout(push_constant,std430) uniform Parameters {
 uint rows,points,right_rows,bits,right,output_at,keys,valid,plane,ops,op_count,groups_x;
 double tiny;
} p;
const double PI=3.1415926535897932384626433832795LF;
const double LN2=0.693147180559945309417232121458LF;
double load64(uint i){return uint64BitsToDouble(w[i]);}
void store64(uint i,double x){w[i]=doubleBitsToUint64(x);}
uint64_t mix64(uint64_t x){
 x=(x^(x>>30))*0xBF58476D1CE4E5B9ul;
 x=(x^(x>>27))*0x94D049BB133111EBul;
 return x^(x>>31);
}
int exponent64(uint64_t mag){
 int e=int(mag>>52);
 if(e!=0)return e-1023;
 uint hi=uint(mag>>32);return (hi!=0?32+findMSB(hi):findMSB(uint(mag)))-1074;
}
int64_t quant(double x,int grid){
 if(isnan(x)||x==0.0LF)return 0l;
 uint64_t mag=doubleBitsToUint64(x)&0x7ffffffffffffffful;
 if(grid < -1074)return x>0.0LF?0x7fffffffffffffffl:int64_t(0x8000000000000000ul);
 int e=exponent64(mag);
 if(e-grid < -1)return 0l;
 uint64_t normalized=mag;
 if((mag>>52)==0)normalized<<=(-1022-e);
 double mant=uint64BitsToDouble((normalized & 0xffffffffffffful)|0x3ff0000000000000ul);
 int64_t q=int64_t(roundEven(ldexp(mant,e-grid)));
 return x<0.0LF?-q:q;
}
uint64_t foldkey(uint64_t h,double re,double im){
 double m=max(max(isnan(re)?0.0LF:abs(re),isnan(im)?0.0LF:abs(im)),p.tiny);
 uint64_t mag=doubleBitsToUint64(m);
 int e=exponent64(mag);
 uint64_t normalized=mag;
 if((mag>>52)==0)normalized<<=(-1022-e);
 double f=uint64BitsToDouble((normalized&0xffffffffffffful)|0x3fe0000000000000ul);
 // log2 rounds to an integer for representable values just below some powers.
 int upper=e+1;
 if(f>0.99LF && upper!=0){
   int ue;frexp(double(abs(upper)),ue);
   double halfUlp=ldexp(1.0LF,ue-54);
   if(upper>0 && (upper&(upper-1))==0)halfUlp*=0.5LF;
   if(1.0LF-f<=halfUlp*LN2)e=upper;
 }
 int step=e-int(p.bits);
 if(isinf(m)){re=0.0LF;im=0.0LF;}
 h=mix64(h^mix64(uint64_t(quant(re,step))+0x9E3779B97F4A7C15ul));
 h=mix64(h^mix64(uint64_t(quant(im,step))+0x94D049BB133111EBul));
 return mix64(h^mix64((isinf(m)?0x7ffffffffffffffful:uint64_t(int64_t(e)))+0xBF58476D1CE4E5B9ul));
}
// Split constants retain low bits when a large multiple is subtracted.
double exp64(double x){
 if(x>709.782712893384LF)return uint64BitsToDouble(0x7ff0000000000000ul);
 if(x< -745.133219101941LF)return 0.0LF;
 int k=int(roundEven(x/LN2));
 precise double r=(x-double(k)*0.69314718036912381649LF)-double(k)*1.90821492927058770002e-10LF;
 double poly=1.0LF;for(int n=16;n>=1;--n)poly=fma(poly,r/double(n),1.0LF);
 return ldexp(poly,k);
}
double ln64(double x){
 if(x==0.0LF)return uint64BitsToDouble(0xfff0000000000000ul);
 if(isinf(x)||isnan(x))return x;
 int e;double m=frexp(x,e);
 if(m<0.7071067811865475244LF){m*=2.0LF;--e;}
 double u=(m-1.0LF)/(m+1.0LF),u2=u*u,s=1.0LF/25.0LF;
 for(int n=23;n>=1;n-=2)s=fma(s,u2,1.0LF/double(n));
 return fma(double(e),LN2,2.0LF*u*s);
}
// Payne-Hanek reduction for large finite arguments, using 1152 bits of 2/pi.
// Base-2^24 limbs keep each multiply and carry exact in uint64.
const uint invpio2[48]=uint[48](0x8d5d08u, 0x5fb11fu, 0xea6bfbu, 0x8a5292u, 0x739f7u, 0xf17b3du, 0xc7ebe5u, 0x7527bau, 0x5fea2du, 0x3f669eu, 0xb74f46u, 0x27cb09u, 0x367ecfu, 0x6d1f6du, 0x8b5a0au, 0xef2f11u, 0x5980fu, 0x97ffdeu, 0x3b1ff8u, 0xbdf928u, 0x845f8bu, 0x39f49cu, 0x398353u, 0x3991d6u, 0x5f7e41u, 0x7026b4u, 0x84e99cu, 0x2ebb44u, 0x8235f5u, 0xa73ee8u, 0x1cb129u, 0xfe1debu, 0xd1921cu, 0x2eea09u, 0xe00649u, 0x424dd2u, 0x246e3au, 0xc561b7u, 0xabdebbu, 0xfe5163u, 0x439041u, 0x95993cu, 0xc0db62u, 0xf534ddu, 0x2757d1u, 0x1529fcu, 0x6e4e44u, 0xa2f983u);
uint window24(uint limbs[51],int pos){
 int i=pos/24,b=pos%24;
 return ((limbs[i]>>b)|(limbs[i+1]<<(24-b)))&0xffffffu;
}
dvec2 sincos64(double x){
 if(isinf(x)||isnan(x))return dvec2(uint64BitsToDouble(0x7ff8000000000000ul));
 int q;precise double r;
 if(abs(x)<1048576.0LF){
   double k=roundEven(x*0.63661977236758134308LF);
   r=x-k*1.57079632673412561417LF;
   r=r-k*6.07710050650619224932e-11LF;q=int(k)&3;
 }else{
   uint64_t mag=doubleBitsToUint64(abs(x));
   int split=1152+52-exponent64(mag);
   uint64_t mant=(mag&0xffffffffffffful)|(1ul<<52);
   uint limbs[51];uint64_t carry=0ul;
   for(int i=0;i<51;i++){
     for(int j=0;j<3;j++)if(i>=j && i-j<48)carry+=uint64_t(invpio2[i-j])*((mant>>(24*j))&0xfffffful);
     limbs[i]=uint(carry)&0xffffffu;carry>>=24;
   }
   q=int(window24(limbs,split)&3u);
   double frac=ldexp(double(window24(limbs,split-24)),-24)+ldexp(double(window24(limbs,split-48)),-48)+ldexp(double(window24(limbs,split-72)),-72);
   if(frac>0.5LF){frac-=1.0LF;++q;}
   r=frac*(PI/2.0LF);
   if(x<0.0LF){q=-q;r=-r;}q&=3;
 }
 double z=-r*r,sp=1.0LF,cp=1.0LF;
 for(int n=18;n>=2;n-=2){sp=fma(sp,z/double(n*(n+1)),1.0LF);cp=fma(cp,z/double(n*(n-1)),1.0LF);}
 double s=r*sp;
 if(q==0)return dvec2(s,cp); if(q==1)return dvec2(cp,-s);
 if(q==2)return dvec2(-s,-cp);return dvec2(-cp,s);
}
double atan2_64(double y,double x){
 double a=abs(x),b=abs(y);if(max(a,b)==0.0LF)return 0.0LF;
 double t=min(a,b)/max(a,b);bool shift=t>0.4142135623730950488LF;
 if(shift)t=(t-1.0LF)/(t+1.0LF);
 double z=-t*t,s=1.0LF/43.0LF;
 for(int n=41;n>=1;n-=2)s=fma(s,z,1.0LF/double(n));
 double v=t*s+(shift?PI/4.0LF:0.0LF);if(b>a)v=PI/2.0LF-v;
 if(x<0.0LF)v=PI-v;return y<0.0LF?-v:v;
}
double norm64(double x,double y){
 double a=max(abs(x),abs(y)),b=min(abs(x),abs(y));
 if(a==0.0LF||isinf(a))return a;
 return a*sqrt(fma(b/a,b/a,1.0LF));
}
struct V {double re,im;int k;uint flags;};
V leaf(uint addr){double x=load64(addr),y=load64(addr+1);
 return V(x,y,y==0.0LF?0:99,uint(isnan(x)||isnan(y)||isinf(x)||isinf(y)));}
V step64(V a,V b){
 double mag=norm64(b.re,b.im),amp=exp64(a.re);
 dvec2 sc=a.k==99?sincos64(a.im):dvec2(0.0LF,(a.k&1)==0?1.0LF:-1.0LF);
 bool near=b.k!=0 && b.re<0.0LF && abs(b.im)<=1e-10LF*mag;
 int kg=b.k==0?int(b.re<0.0LF):99,k=(a.k!=99 && kg!=99)?-kg:99;
 double gr=ln64(b.k==0?abs(b.re):mag);
 double gi=b.k==0?double(kg)*PI:((near||(b.re<0.0LF && b.im==0.0LF))?PI:atan2_64(b.im,b.re));
 precise double re=amp*sc.y-gr,im=k==99?(a.k==99?amp*sc.x:0.0LF)-gi:double(k)*PI;
 bool bad=a.re< -460.0LF||a.re>700.0LF||mag<1e-10LF||isnan(re)||isnan(im)||isinf(re)||isinf(im)||norm64(re,im)>1e10LF;
 return V(re,im,k,a.flags|b.flags|uint(bad)|(uint(near)<<1));
}
V regval(uint a){return V(load64(a),load64(a+p.plane),int(w[a+2*p.plane]),uint(w[a+3*p.plane]));}
void main(){
 uint row=(gl_WorkGroupID.y*p.groups_x+gl_WorkGroupID.x)*64+gl_LocalInvocationID.x;
#if KERNEL == 3
 if(row>=p.rows*p.points)return;
 uint col=row/p.points, pt=row%p.points;
 uint src=uint(w[p.ops+col])*p.points+pt,dst=p.right*p.points+row;
 for(uint j=0;j<4;j++)w[dst+j*p.plane]=w[src+j*p.plane];
 if(p.valid!=0){uint at=p.output_at+2*(pt*p.rows+col);w[at]=w[src];w[at+1]=w[src+p.plane];}
#elif KERNEL == 2
 uint pt=gl_GlobalInvocationID.x,op=gl_GlobalInvocationID.y;
 if(pt>=p.points||op>=p.op_count)return;
 uint addr=p.ops+3*op,dst=uint(w[addr])*p.points+pt;
 V v=step64(regval(uint(w[addr+1])*p.points+pt),regval(uint(w[addr+2])*p.points+pt));
 store64(dst,v.re);store64(dst+p.plane,v.im);w[dst+2*p.plane]=uint64_t(v.k);w[dst+3*p.plane]=v.flags;
#else
 if(row>=p.rows)return;
 uint64_t h=0x2545F4914F6CDD1Dul;uint flags=0;
 for(uint j=0;j<p.points;++j){
#if KERNEL == 0
 uint a=2*(row*p.points+j);double re=load64(a),im=load64(a+1);
#else
 V v=step64(leaf(2*((row/p.right_rows)*p.points+j)),leaf(p.right+2*((row%p.right_rows)*p.points+j)));
 double re=v.re,im=v.im;uint dst=p.output_at+2*(row*p.points+j);store64(dst,re);store64(dst+1,im);flags|=v.flags;
#endif
 h=foldkey(h,re,im);
 }
 w[p.keys+row]=h;
#if KERNEL == 1
 w[p.valid+row]=uint64_t((flags&1)==0);
#endif
#endif
}
"#;

const REAL_GLSL: &str = r#"#version 450
layout(local_size_x=64) in;
layout(set=0,binding=0,std430) buffer Storage { uint words[]; };
layout(push_constant,std430) uniform Parameters {
    uint rows, points, right_rows, bits, right, output_at, keys, valid, plane, ops;
} p;
void main() {
    uint pt = gl_GlobalInvocationID.x;
    if (pt >= p.points) return;
    uint i = p.ops + 3 * gl_WorkGroupID.y;
    float l = uintBitsToFloat(words[words[i+1]*p.plane+pt]);
    uint rb = words[words[i+2]*p.plane+pt];
    float r = uintBitsToFloat(rb);
    // Some SFUs flush subnormal log operands to zero. Reconstruct their
    // log from the integer significand (r = rb * 2^-149).
    float lr = -87.4982335338; // log(1e-38)
    if (rb >= 0x00800000u && rb <= 0x7f800000u) lr = log(r);
    else if (rb > 7136238u && rb < 0x00800000u) lr = log(float(rb)) - 103.2789299034;
    float v = exp(l) - lr;
    if (rb == 0 || (rb >> 31) != 0 || isnan(r) || isinf(r) || isnan(l) || isinf(l) || isnan(v) || isinf(v))
        atomicAdd(words[p.valid+pt], 1);
    words[words[i]*p.plane+pt] = floatBitsToUint(v);
}
"#;

fn checked(rc: i32, op: &str) -> Result<(), String> {
    if rc == 0 {
        Ok(())
    } else {
        Err(format!("{op} returned {rc}"))
    }
}
fn spirv(kind: usize) -> Result<Vec<u32>, String> {
    use std::{
        io::Write,
        process::{Command, Stdio},
    };
    let compiler = if std::path::Path::new("/usr/sbin/glslc").is_file() {
        "/usr/sbin/glslc"
    } else {
        "glslc"
    };
    let mut child = Command::new(compiler)
        .args([
            "--target-env=vulkan1.2",
            "-O",
            "-fshader-stage=compute",
            &format!("-DKERNEL={kind}"),
            "-o",
            "-",
            "-",
        ])
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|e| e.to_string())?;
    child
        .stdin
        .take()
        .unwrap()
        .write_all(
            if kind == Kernel::RealWave as usize {
                REAL_GLSL
            } else {
                GLSL
            }
            .as_bytes(),
        )
        .map_err(|e| e.to_string())?;
    let out = child.wait_with_output().map_err(|e| e.to_string())?;
    if !out.status.success() {
        return Err(String::from_utf8_lossy(&out.stderr).into());
    }
    Ok(out
        .stdout
        .as_chunks::<4>()
        .0
        .iter()
        .map(|b| u32::from_le_bytes(*b))
        .collect())
}

struct Transfers {
    upload: Vec<std::ops::Range<usize>>,
    download: Vec<std::ops::Range<usize>>,
}
impl Transfers {
    fn split(at: usize, end: usize) -> Self {
        Self {
            upload: std::iter::once(0..at).collect(),
            download: std::iter::once(at..end).collect(),
        }
    }
}
struct VulkanBackend {
    _lib: Library,
    api: vk::Api,
    instance: usize,
    device: usize,
    queue: usize,
    name: String,
    memory_types: vk::PhysicalDeviceMemoryProperties,
    max_range: usize,
    layout: usize,
    set_layout: usize,
    descriptor_pool: usize,
    set: usize,
    command_pool: usize,
    cmd: usize,
    pipelines: [usize; 5],
    buffer: usize,
    memory: usize,
    mapped: *mut u64,
    capacity: usize,
    prefer_local: bool,
}
// The mutex serializes submission, buffer mapping, and destruction.
unsafe impl Send for VulkanBackend {}
impl VulkanBackend {
    unsafe fn new() -> Result<Self, String> {
        use vk::*;
        let lib = Library::open(&["libvulkan.so.1"])?;
        let get: GetProc = lib.symbol(c"vkGetInstanceProcAddr")?;
        let create: unsafe extern "system" fn(
            *const InstanceCreateInfo,
            *const c_void,
            *mut usize,
        ) -> i32 = proc(get, 0, c"vkCreateInstance")?;
        let app = ApplicationInfo {
            apiVersion: (1 << 22) | (2 << 12),
            ..Default::default()
        };
        let ci = InstanceCreateInfo {
            pApplicationInfo: &app,
            ..Default::default()
        };
        let mut instance = 0;
        checked(create(&ci, ptr::null(), &mut instance), "vkCreateInstance")?;
        let destroy_instance: unsafe extern "system" fn(usize, *const c_void) =
            proc(get, instance, c"vkDestroyInstance")?;
        let api =
            Api::load(get, instance).inspect_err(|_| destroy_instance(instance, ptr::null()))?;
        let mut ctx = Self {
            _lib: lib,
            api,
            instance,
            device: 0,
            queue: 0,
            name: String::new(),
            memory_types: Default::default(),
            max_range: 0,
            layout: 0,
            set_layout: 0,
            descriptor_pool: 0,
            set: 0,
            command_pool: 0,
            cmd: 0,
            pipelines: [0; 5],
            buffer: 0,
            memory: 0,
            mapped: ptr::null_mut(),
            capacity: 0,
            prefer_local: false,
        };
        let api = &ctx.api;
        let mut count = 0;
        checked(
            (api.EnumeratePhysicalDevices)(instance, &mut count, ptr::null_mut()),
            "enumerate",
        )?;
        let mut devices = vec![0; count as usize];
        checked(
            (api.EnumeratePhysicalDevices)(instance, &mut count, devices.as_mut_ptr()),
            "enumerate devices",
        )?;
        let mut options = Vec::new();
        for &phys in &devices {
            let mut props = PhysicalDeviceProperties::default();
            (api.GetPhysicalDeviceProperties)(phys, &mut props);
            let mut features = PhysicalDeviceFeatures::default();
            (api.GetPhysicalDeviceFeatures)(phys, &mut features);
            if features.shaderFloat64 == 0
                || features.shaderInt64 == 0
                || props.apiVersion < app.apiVersion
            {
                continue;
            }
            let mut n = 0;
            (api.GetPhysicalDeviceQueueFamilyProperties)(phys, &mut n, ptr::null_mut());
            let mut families: Vec<_> = (0..n).map(|_| QueueFamilyProperties::default()).collect();
            (api.GetPhysicalDeviceQueueFamilyProperties)(phys, &mut n, families.as_mut_ptr());
            if let Some(family) = families
                .iter()
                .position(|f| f.queueFlags & 2 != 0 && f.queueCount > 0)
            {
                options.push((props.deviceType == 2, phys, family as u32, props));
            }
        }
        let (_, phys, family, props) = options
            .into_iter()
            .max_by_key(|o| o.0)
            .ok_or("no Vulkan 1.2 compute device with fp64 and int64")?;
        ctx.name = CStr::from_ptr(props.deviceName.as_ptr())
            .to_string_lossy()
            .into();
        ctx.max_range = props.limits.maxStorageBufferRange as usize;
        (api.GetPhysicalDeviceMemoryProperties)(phys, &mut ctx.memory_types);
        let priority = 1f32;
        let qinfo = DeviceQueueCreateInfo {
            queueFamilyIndex: family,
            queueCount: 1,
            pQueuePriorities: &priority,
            ..Default::default()
        };
        let features = PhysicalDeviceFeatures {
            shaderFloat64: 1,
            shaderInt64: 1,
            ..Default::default()
        };
        let info = DeviceCreateInfo {
            pEnabledFeatures: &features,
            queueCreateInfoCount: 1,
            pQueueCreateInfos: &qinfo,
            ..Default::default()
        };
        let null = ptr::null();
        checked(
            (api.CreateDevice)(phys, &info, null, &mut ctx.device),
            "vkCreateDevice",
        )?;
        let d = ctx.device;
        (api.GetDeviceQueue)(d, family, 0, &mut ctx.queue);
        let binding = DescriptorSetLayoutBinding {
            descriptorCount: 1,
            descriptorType: 7,
            stageFlags: 32,
            ..Default::default()
        };
        let info = DescriptorSetLayoutCreateInfo {
            bindingCount: 1,
            pBindings: &binding,
            ..Default::default()
        };
        checked(
            (api.CreateDescriptorSetLayout)(d, &info, null, &mut ctx.set_layout),
            "descriptor layout",
        )?;
        let range = PushConstantRange {
            stageFlags: 32,
            size: std::mem::size_of::<Params>() as u32,
            ..Default::default()
        };
        let info = PipelineLayoutCreateInfo {
            setLayoutCount: 1,
            pSetLayouts: &ctx.set_layout,
            pushConstantRangeCount: 1,
            pPushConstantRanges: &range,
            ..Default::default()
        };
        checked(
            (api.CreatePipelineLayout)(d, &info, null, &mut ctx.layout),
            "pipeline layout",
        )?;
        for (kind, pipeline) in ctx.pipelines.iter_mut().enumerate() {
            let code = spirv(kind)?;
            let info = ShaderModuleCreateInfo {
                codeSize: code.len() * 4,
                pCode: code.as_ptr(),
                ..Default::default()
            };
            let mut module = 0;
            checked(
                (api.CreateShaderModule)(d, &info, null, &mut module),
                "shader module",
            )?;
            let stage = PipelineShaderStageCreateInfo {
                stage: 32,
                module,
                pName: c"main".as_ptr(),
                ..Default::default()
            };
            let info = ComputePipelineCreateInfo {
                stage,
                layout: ctx.layout,
                basePipelineIndex: -1,
                ..Default::default()
            };
            let rc = (api.CreateComputePipelines)(d, 0, 1, &info, null, pipeline);
            (api.DestroyShaderModule)(d, module, null);
            checked(rc, "compute pipeline")?;
        }
        let ps = DescriptorPoolSize {
            descriptorCount: 1,
            ty: 7,
        };
        let info = DescriptorPoolCreateInfo {
            maxSets: 1,
            poolSizeCount: 1,
            pPoolSizes: &ps,
            ..Default::default()
        };
        checked(
            (api.CreateDescriptorPool)(d, &info, null, &mut ctx.descriptor_pool),
            "descriptor pool",
        )?;
        let info = DescriptorSetAllocateInfo {
            descriptorPool: ctx.descriptor_pool,
            descriptorSetCount: 1,
            pSetLayouts: &ctx.set_layout,
            ..Default::default()
        };
        checked(
            (api.AllocateDescriptorSets)(d, &info, &mut ctx.set),
            "descriptor set",
        )?;
        let info = CommandPoolCreateInfo {
            queueFamilyIndex: family,
            ..Default::default()
        };
        checked(
            (api.CreateCommandPool)(d, &info, null, &mut ctx.command_pool),
            "command pool",
        )?;
        let info = CommandBufferAllocateInfo {
            commandPool: ctx.command_pool,
            commandBufferCount: 1,
            ..Default::default()
        };
        checked(
            (api.AllocateCommandBuffers)(d, &info, &mut ctx.cmd),
            "command buffer",
        )?;
        Ok(ctx)
    }
    unsafe fn release_buffer(&mut self) {
        let a = &self.api;
        let d = self.device;
        if !self.mapped.is_null() {
            (a.UnmapMemory)(d, self.memory);
            self.mapped = ptr::null_mut();
        }
        (a.DestroyBuffer)(d, self.buffer, ptr::null());
        (a.FreeMemory)(d, self.memory, ptr::null());
        self.buffer = 0;
        self.memory = 0;
        self.capacity = 0;
    }
    unsafe fn reserve(&mut self, bytes: usize, prefer_local: bool) -> Result<(), String> {
        use vk::*;
        if bytes <= self.capacity && self.prefer_local == prefer_local {
            return Ok(());
        }
        if bytes > self.max_range {
            return Err("exceeds maxStorageBufferRange".into());
        }
        self.release_buffer();
        self.prefer_local = prefer_local;
        let a = &self.api;
        let d = self.device;
        let info = BufferCreateInfo {
            size: bytes as u64,
            usage: 32,
            ..Default::default()
        };
        checked(
            (a.CreateBuffer)(d, &info, ptr::null(), &mut self.buffer),
            "storage buffer",
        )?;
        let mut req = MemoryRequirements::default();
        (a.GetBufferMemoryRequirements)(d, self.buffer, &mut req);
        let mt = (0..self.memory_types.memoryTypeCount)
            .filter(|i| {
                req.memoryTypeBits & (1 << i) != 0
                    && self.memory_types.memoryTypes[*i as usize].propertyFlags & 6 == 6
            })
            .max_by_key(|i| {
                let f = self.memory_types.memoryTypes[*i as usize].propertyFlags;
                (prefer_local && f & 1 != 0, f & 8 != 0)
            })
            .ok_or("no host coherent storage memory")?;
        let info = MemoryAllocateInfo {
            allocationSize: req.size,
            memoryTypeIndex: mt,
            ..Default::default()
        };
        checked(
            (a.AllocateMemory)(d, &info, ptr::null(), &mut self.memory),
            "allocate memory",
        )?;
        checked(
            (a.BindBufferMemory)(d, self.buffer, self.memory, 0),
            "bind memory",
        )?;
        let mut p = ptr::null_mut();
        checked(
            (a.MapMemory)(d, self.memory, 0, bytes as u64, 0, &mut p),
            "map buffer",
        )?;
        self.mapped = p.cast();
        let bi = DescriptorBufferInfo {
            buffer: self.buffer,
            offset: 0,
            range: bytes as u64,
        };
        let info = WriteDescriptorSet {
            dstSet: self.set,
            descriptorCount: 1,
            descriptorType: 7,
            pBufferInfo: &bi,
            ..Default::default()
        };
        (a.UpdateDescriptorSets)(d, 1, &info, 0, ptr::null());
        self.capacity = bytes;
        Ok(())
    }
    unsafe fn run(
        &mut self,
        data: &mut [u64],
        jobs: &[Dispatch],
        transfers: &Transfers,
    ) -> Result<(), String> {
        use vk::*;
        self.reserve(
            std::mem::size_of_val(data),
            jobs.iter()
                .any(|j| matches!(j.kind, Kernel::CopyRegs | Kernel::RealWave)),
        )?;
        for r in &transfers.upload {
            ptr::copy_nonoverlapping(data[r.clone()].as_ptr(), self.mapped.add(r.start), r.len());
        }
        let a = &self.api;
        let cmd = self.cmd;
        checked(
            (a.ResetCommandPool)(self.device, self.command_pool, 0),
            "reset pool",
        )?;
        let begin = CommandBufferBeginInfo {
            flags: 1,
            ..Default::default()
        };
        checked((a.BeginCommandBuffer)(cmd, &begin), "begin command")?;
        (a.CmdBindDescriptorSets)(cmd, 1, self.layout, 0, 1, &self.set, 0, ptr::null());
        for (i, j) in jobs.iter().enumerate() {
            if i > 0 {
                let barrier = MemoryBarrier {
                    srcAccessMask: 0x40,
                    dstAccessMask: 0x20 | 0x40,
                    ..Default::default()
                };
                (a.CmdPipelineBarrier)(
                    cmd,
                    0x800,
                    0x800,
                    0,
                    1,
                    &barrier,
                    0,
                    ptr::null(),
                    0,
                    ptr::null(),
                );
            }
            (a.CmdBindPipeline)(cmd, 1, self.pipelines[j.kind as usize]);
            (a.CmdPushConstants)(
                cmd,
                self.layout,
                32,
                0,
                std::mem::size_of::<Params>() as u32,
                (&j.p as *const Params).cast(),
            );
            (a.CmdDispatch)(cmd, j.x, j.y, 1);
        }
        let barrier = MemoryBarrier {
            srcAccessMask: 0x40,
            dstAccessMask: 0x2000,
            ..Default::default()
        };
        (a.CmdPipelineBarrier)(
            cmd,
            0x800,
            0x4000,
            0,
            1,
            &barrier,
            0,
            ptr::null(),
            0,
            ptr::null(),
        );
        checked((a.EndCommandBuffer)(cmd), "end command")?;
        let info = SubmitInfo {
            commandBufferCount: 1,
            pCommandBuffers: &cmd,
            ..Default::default()
        };
        checked((a.QueueSubmit)(self.queue, 1, &info, 0), "submit")?;
        checked((a.QueueWaitIdle)(self.queue), "wait for GPU")?;
        for r in &transfers.download {
            ptr::copy_nonoverlapping(
                self.mapped.add(r.start),
                data[r.clone()].as_mut_ptr(),
                r.len(),
            );
        }
        Ok(())
    }
}
impl Drop for VulkanBackend {
    fn drop(&mut self) {
        unsafe {
            let d = self.device;
            let null = ptr::null();
            if d != 0 {
                self.release_buffer();
                let a = &self.api;
                (a.DestroyCommandPool)(d, self.command_pool, null);
                (a.DestroyDescriptorPool)(d, self.descriptor_pool, null);
                for p in self.pipelines {
                    (a.DestroyPipeline)(d, p, null);
                }
                (a.DestroyPipelineLayout)(d, self.layout, null);
                (a.DestroyDescriptorSetLayout)(d, self.set_layout, null);
                (a.DestroyDevice)(d, null);
            }
            (self.api.DestroyInstance)(self.instance, null);
        }
    }
}

pub const CUDA_KERNELS_SRC: &str = r#"
typedef unsigned long long W;
struct Params { unsigned rows,points,right_rows,bits,right,output,keys,valid,plane,ops,op_count,groups_x; double tiny; };
struct V {double re,im; signed char k; unsigned flags;};
__device__ W mix64(W x){x=(x^(x>>30))*0xBF58476D1CE4E5B9ULL;x=(x^(x>>27))*0x94D049BB133111EBULL;return x^(x>>31);}
__device__ long long quant(double x,double step){
 if(isnan(x))return 0;
 if(step==0.0)return x==0.0?0:(x>0?0x7fffffffffffffffLL:(long long)0x8000000000000000ULL);
 return llrint(x/step);
}
__device__ W foldkey(W h,double re,double im,Params p){
 double mag=fmax(fmax(fabs(re),fabs(im)),p.tiny);
 if(isinf(mag)){
   h=mix64(h^mix64(0x9E3779B97F4A7C15ULL));h=mix64(h^mix64(0x94D049BB133111EBULL));
   return mix64(h^mix64(0x7fffffffffffffffULL+0xBF58476D1CE4E5B9ULL));
 }
 int e=(int)floor(log2(mag));
 double step=ldexp(1.,e-(int)p.bits);
 h=mix64(h^mix64((W)quant(re,step)+0x9E3779B97F4A7C15ULL));
 h=mix64(h^mix64((W)quant(im,step)+0x94D049BB133111EBULL));
 return mix64(h^mix64((W)e+0xBF58476D1CE4E5B9ULL));
}
__device__ double get(W *w,unsigned i){return __longlong_as_double(w[i]);}
__device__ V leaf(W *w,unsigned i){double re=get(w,i),im=get(w,i+1);return {re,im,(signed char)(im==0?0:99),(unsigned)(!isfinite(re)||!isfinite(im))};}
__device__ V eval(V a,V b){
 const double pi=3.14159265358979323846;
 double r=hypot(b.re,b.im),amp=exp(a.re),s=0.,c=(a.k&1)?-1.:1.;
 if(a.k==99)sincos(a.im,&s,&c);
 bool near=b.k!=0&&b.re<0&&fabs(b.im)<=1e-10*r;
 int kg=b.k==0?(int)(b.re<0):99, k=a.k!=99&&kg!=99?-kg:99;
 double re=amp*c-log(b.k==0?fabs(b.re):r);
 double phase=b.k==0?kg*pi:(near||(b.re<0&&b.im==0)?pi:atan2(b.im,b.re));
 double im=k==99?(a.k==99?amp*s:0.)-phase:k*pi;
 unsigned bad=a.re< -460.||a.re>700.||r<1e-10||!isfinite(re)||!isfinite(im)||hypot(re,im)>1e10;
 return {re,im,(signed char)k,a.flags|b.flags|bad|((unsigned)near<<1)};
}
__device__ unsigned row_id(Params p){return (blockIdx.y*p.groups_x+blockIdx.x)*64+threadIdx.x;}
extern "C" __global__ void eml_cuda_value_keys_f64(W *w,Params p){
 unsigned row=row_id(p);if(row>=p.rows)return; W h=0x2545F4914F6CDD1DULL;
 for(unsigned j=0;j<p.points;j++){unsigned i=2*(row*p.points+j);h=foldkey(h,get(w,i),get(w,i+1),p);}w[p.keys+row]=h;
}
extern "C" __global__ void eml_cuda_join_frontier_f64(W *w,Params p){
 unsigned row=row_id(p);if(row>=p.rows)return;W h=0x2545F4914F6CDD1DULL;unsigned flags=0;
 for(unsigned j=0;j<p.points;j++){
  V v=eval(leaf(w,2*((row/p.right_rows)*p.points+j)),leaf(w,p.right+2*((row%p.right_rows)*p.points+j)));
  unsigned dst=p.output+2*(row*p.points+j);w[dst]=__double_as_longlong(v.re);w[dst+1]=__double_as_longlong(v.im);
  flags|=v.flags;h=foldkey(h,v.re,v.im,p);
 }w[p.valid+row]=(flags&1)==0;w[p.keys+row]=h;
}
__device__ V regval(W*w,unsigned i,unsigned plane){return {get(w,i),get(w,i+plane),(signed char)w[i+2*plane],(unsigned)w[i+3*plane]};}
extern "C" __global__ void eml_cuda_copy_regs(W*w,Params p){
 unsigned row=row_id(p);if(row>=p.rows*p.points)return;
 unsigned col=row/p.points,pt=row%p.points,src=w[p.ops+col]*p.points+pt,dst=p.right*p.points+row;
 for(unsigned j=0;j<4;j++)w[dst+j*p.plane]=w[src+j*p.plane];
 if(p.valid){unsigned at=p.output+2*(pt*p.rows+col);w[at]=w[src];w[at+1]=w[src+p.plane];}
}
extern "C" __global__ void eml_cuda_real_wave(unsigned *w, Params p) {
 unsigned pt=blockIdx.x*64+threadIdx.x;
 if(pt>=p.points)return;
 unsigned i=p.ops+3*blockIdx.y;
 unsigned rb=w[w[i+2]*p.plane+pt];
 float l=__uint_as_float(w[w[i+1]*p.plane+pt]), r=__uint_as_float(rb);
 float lr=-87.4982335338f;
 if(rb>=0x00800000u && rb<=0x7f800000u) lr=__logf(r);
 else if(rb>7136238u && rb<0x00800000u) lr=__logf((float)rb)-103.2789299034f;
 float v=__expf(l)-lr;
 if(rb==0 || (rb>>31)!=0 || !isfinite(r) || !isfinite(l) || !isfinite(v)) atomicAdd(w+p.valid+pt,1u);
 w[w[i]*p.plane+pt]=__float_as_uint(v);
}
extern "C" __global__ void eml_cuda_wavefront_step_f64(W*w,Params p){
 unsigned pt=blockIdx.x*64+threadIdx.x,op=blockIdx.y;
 if(pt>=p.points||op>=p.op_count)return;unsigned i=p.ops+3*op,dst=w[i]*p.points+pt;
 V v=eval(regval(w,w[i+1]*p.points+pt,p.plane),regval(w,w[i+2]*p.points+pt,p.plane));
 w[dst]=__double_as_longlong(v.re);w[dst+p.plane]=__double_as_longlong(v.im);w[dst+2*p.plane]=v.k;w[dst+3*p.plane]=v.flags;
}
"#;

type Handle = *mut c_void;
type CuLaunch = unsafe extern "C" fn(
    Handle,
    u32,
    u32,
    u32,
    u32,
    u32,
    u32,
    u32,
    Handle,
    *mut Handle,
    *mut Handle,
) -> i32;
struct CudaBackend {
    lib: Library,
    ctx: Handle,
    module: Handle,
    functions: [Handle; 5],
    name: String,
    mem: u64,
    capacity: usize,
    launch: CuLaunch,
    push: unsafe extern "C" fn(Handle) -> i32,
    pop: unsafe extern "C" fn(*mut Handle) -> i32,
    alloc: unsafe extern "C" fn(*mut u64, usize) -> i32,
    free: unsafe extern "C" fn(u64) -> i32,
    upload: unsafe extern "C" fn(u64, *const c_void, usize) -> i32,
    download: unsafe extern "C" fn(Handle, u64, usize) -> i32,
}
unsafe impl Send for CudaBackend {}
unsafe fn compile_cuda(arch: &str) -> Result<Vec<u8>, String> {
    let lib = Library::open(&[
        "libnvrtc.so",
        "libnvrtc.so.13",
        "libnvrtc.so.12",
        "libnvrtc.so.11.2",
    ])?;
    let create: unsafe extern "C" fn(
        *mut Handle,
        *const c_char,
        *const c_char,
        i32,
        *const *const c_char,
        *const *const c_char,
    ) -> i32 = lib.symbol(c"nvrtcCreateProgram")?;
    let compile: unsafe extern "C" fn(Handle, i32, *const *const c_char) -> i32 =
        lib.symbol(c"nvrtcCompileProgram")?;
    type Len = unsafe extern "C" fn(Handle, *mut usize) -> i32;
    type Get = unsafe extern "C" fn(Handle, *mut c_char) -> i32;
    let len: Len = lib.symbol(c"nvrtcGetPTXSize")?;
    let get: Get = lib.symbol(c"nvrtcGetPTX")?;
    let loglen: Len = lib.symbol(c"nvrtcGetProgramLogSize")?;
    let log: Get = lib.symbol(c"nvrtcGetProgramLog")?;
    let destroy: unsafe extern "C" fn(*mut Handle) -> i32 = lib.symbol(c"nvrtcDestroyProgram")?;
    let mut prog = ptr::null_mut();
    let src = CString::new(CUDA_KERNELS_SRC).unwrap();
    checked(
        create(
            &mut prog,
            src.as_ptr(),
            c"eml.cu".as_ptr(),
            0,
            ptr::null(),
            ptr::null(),
        ),
        "nvrtcCreateProgram",
    )?;
    let arch = CString::new(format!("--gpu-architecture=compute_{arch}")).unwrap();
    let opts = [
        arch.as_ptr(),
        c"--fmad=false".as_ptr(),
        c"--std=c++14".as_ptr(),
    ];
    let result = (|| {
        if compile(prog, opts.len() as i32, opts.as_ptr()) != 0 {
            let mut n = 0;
            checked(loglen(prog, &mut n), "NVRTC log length")?;
            let mut msg = vec![0u8; n];
            checked(log(prog, msg.as_mut_ptr().cast()), "NVRTC log")?;
            return Err(String::from_utf8_lossy(&msg).into_owned());
        }
        let mut n = 0;
        checked(len(prog, &mut n), "PTX length")?;
        let mut data = vec![0; n];
        checked(get(prog, data.as_mut_ptr().cast()), "get PTX")?;
        Ok(data)
    })();
    destroy(&mut prog);
    result
}
impl CudaBackend {
    unsafe fn new() -> Result<Self, String> {
        let lib = Library::open(&["libcuda.so.1"])?;
        let init: unsafe extern "C" fn(u32) -> i32 = lib.symbol(c"cuInit")?;
        checked(init(0), "cuInit")?;
        let get: unsafe extern "C" fn(*mut i32, i32) -> i32 = lib.symbol(c"cuDeviceGet")?;
        let getname: unsafe extern "C" fn(*mut c_char, i32, i32) -> i32 =
            lib.symbol(c"cuDeviceGetName")?;
        let attribute: unsafe extern "C" fn(*mut i32, i32, i32) -> i32 =
            lib.symbol(c"cuDeviceGetAttribute")?;
        let create: unsafe extern "C" fn(*mut Handle, u32, i32) -> i32 =
            lib.symbol(c"cuCtxCreate_v2")?;
        let load: unsafe extern "C" fn(*mut Handle, *const c_void) -> i32 =
            lib.symbol(c"cuModuleLoadData")?;
        let function: unsafe extern "C" fn(*mut Handle, Handle, *const c_char) -> i32 =
            lib.symbol(c"cuModuleGetFunction")?;
        let mut dev = 0;
        checked(get(&mut dev, 0), "get CUDA device")?;
        let mut name = [0; 256];
        checked(getname(name.as_mut_ptr(), 256, dev), "device name")?;
        let (mut major, mut minor) = (0, 0);
        checked(attribute(&mut major, 75, dev), "compute major")?;
        checked(attribute(&mut minor, 76, dev), "compute minor")?;
        let ptx = compile_cuda(&format!("{major}{minor}"))?;
        let mut s = Self {
            launch: lib.symbol(c"cuLaunchKernel")?,
            alloc: lib.symbol(c"cuMemAlloc_v2")?,
            free: lib.symbol(c"cuMemFree_v2")?,
            upload: lib.symbol(c"cuMemcpyHtoD_v2")?,
            download: lib.symbol(c"cuMemcpyDtoH_v2")?,
            push: lib.symbol(c"cuCtxPushCurrent_v2")?,
            pop: lib.symbol(c"cuCtxPopCurrent_v2")?,
            lib,
            ctx: ptr::null_mut(),
            module: ptr::null_mut(),
            functions: [ptr::null_mut(); 5],
            mem: 0,
            capacity: 0,
            name: CStr::from_ptr(name.as_ptr()).to_string_lossy().into_owned(),
        };
        checked(create(&mut s.ctx, 0, dev), "CUDA context")?;
        checked(load(&mut s.module, ptx.as_ptr().cast()), "load PTX")?;
        for (slot, name) in s.functions.iter_mut().zip([
            c"eml_cuda_value_keys_f64",
            c"eml_cuda_join_frontier_f64",
            c"eml_cuda_wavefront_step_f64",
            c"eml_cuda_copy_regs",
            c"eml_cuda_real_wave",
        ]) {
            checked(function(slot, s.module, name.as_ptr()), "CUDA kernel")?;
        }
        let mut prev = ptr::null_mut();
        checked((s.pop)(&mut prev), "pop context")?;
        Ok(s)
    }
    unsafe fn run(
        &mut self,
        data: &mut [u64],
        jobs: &[Dispatch],
        transfers: &Transfers,
    ) -> Result<(), String> {
        checked((self.push)(self.ctx), "push CUDA context")?;
        let result = (|| {
            let bytes = std::mem::size_of_val(data);
            if bytes > self.capacity {
                if self.mem != 0 {
                    checked((self.free)(self.mem), "free CUDA storage")?;
                    self.mem = 0;
                    self.capacity = 0;
                }
                checked((self.alloc)(&mut self.mem, bytes), "allocate CUDA storage")?;
                self.capacity = bytes;
            }
            for r in &transfers.upload {
                checked(
                    (self.upload)(
                        self.mem + (8 * r.start) as u64,
                        data[r.clone()].as_ptr().cast(),
                        8 * r.len(),
                    ),
                    "CUDA upload",
                )?;
            }
            for job in jobs {
                let mut args = [
                    (&mut self.mem as *mut u64).cast(),
                    (&job.p as *const Params).cast_mut().cast(),
                ];
                checked(
                    (self.launch)(
                        self.functions[job.kind as usize],
                        job.x,
                        job.y,
                        1,
                        64,
                        1,
                        1,
                        0,
                        ptr::null_mut(),
                        args.as_mut_ptr(),
                        ptr::null_mut(),
                    ),
                    "CUDA launch",
                )?;
            }
            for r in &transfers.download {
                checked(
                    (self.download)(
                        data[r.clone()].as_mut_ptr().cast(),
                        self.mem + (8 * r.start) as u64,
                        8 * r.len(),
                    ),
                    "CUDA download",
                )?;
            }
            Ok(())
        })();
        let mut prev = ptr::null_mut();
        checked((self.pop)(&mut prev), "pop CUDA context")?;
        result
    }
}
impl Drop for CudaBackend {
    fn drop(&mut self) {
        unsafe {
            if !self.ctx.is_null() {
                if let Ok(destroy) = self
                    .lib
                    .symbol::<unsafe extern "C" fn(Handle) -> i32>(c"cuCtxDestroy_v2")
                {
                    destroy(self.ctx);
                }
            }
        }
    }
}

fn vk_context() -> &'static Result<Mutex<VulkanBackend>, String> {
    static VK: OnceLock<Result<Mutex<VulkanBackend>, String>> = OnceLock::new();
    VK.get_or_init(|| unsafe { VulkanBackend::new().map(Mutex::new) })
}
fn cuda_context() -> &'static Result<Mutex<CudaBackend>, String> {
    static CUDA: OnceLock<Result<Mutex<CudaBackend>, String>> = OnceLock::new();
    CUDA.get_or_init(|| unsafe { CudaBackend::new().map(Mutex::new) })
}
#[derive(Clone, Copy, PartialEq)]
#[repr(u8)]
pub enum Backend {
    CudaRtc = 1,
    VulkanCompute = 2,
    CpuSoa = 3,
}
impl Backend {
    pub fn select(id: u8) -> Result<Self, String> {
        match id {
            0 if cuda_context().is_ok() => Ok(Self::CudaRtc),
            0 if vk_context().is_ok() => Ok(Self::VulkanCompute),
            0 | 3 => Ok(Self::CpuSoa),
            1 => cuda_context()
                .as_ref()
                .map(|_| Self::CudaRtc)
                .map_err(Clone::clone),
            2 => vk_context()
                .as_ref()
                .map(|_| Self::VulkanCompute)
                .map_err(Clone::clone),
            _ => Err("invalid backend".into()),
        }
    }
    fn run(self, w: &mut [u64], jobs: &[Dispatch], transfers: &Transfers) -> Result<(), String> {
        unsafe {
            match self {
                Self::VulkanCompute => vk_context()
                    .as_ref()
                    .map_err(Clone::clone)?
                    .lock()
                    .map_err(|_| "Vulkan mutex poisoned")?
                    .run(w, jobs, transfers),
                Self::CudaRtc => cuda_context()
                    .as_ref()
                    .map_err(Clone::clone)?
                    .lock()
                    .map_err(|_| "CUDA mutex poisoned")?
                    .run(w, jobs, transfers),
                Self::CpuSoa => Err("GPU dispatch on CPU".into()),
            }
        }
    }
}
fn json_string(value: &str) -> String {
    let mut s = String::from("\"");
    for c in value.chars() {
        match c {
            '"' => s.push_str("\\\""),
            '\\' => s.push_str("\\\\"),
            c if c < ' ' => s.push_str(&format!("\\u{:04x}", c as u32)),
            _ => s.push(c),
        }
    }
    s.push('"');
    s
}
pub fn info_json() -> String {
    let vk = vk_context();
    let cuda = cuda_context();
    let (active, name) = if let Ok(c) = cuda {
        ("cuda", c.lock().unwrap().name.clone())
    } else if let Ok(v) = vk {
        ("vulkan", v.lock().unwrap().name.clone())
    } else {
        ("cpu_soa", "CPU SoA".into())
    };
    format!(
        r#"{{"active_backend":"{active}","device_name":{},"cuda_available":{},"vulkan_available":{},"fp64":true,"int64":true,"vulkan_error":{},"cuda_error":{}}}"#,
        json_string(&name),
        cuda.is_ok(),
        vk.is_ok(),
        json_string(vk.as_ref().err().map_or("", String::as_str)),
        json_string(cuda.as_ref().err().map_or("", String::as_str))
    )
}
fn threads(n: usize) -> usize {
    std::thread::available_parallelism()
        .map_or(1, usize::from)
        .min(n.div_ceil(256))
        .max(1)
}
fn words(data: &[Complex]) -> impl Iterator<Item = u64> + '_ {
    data.iter().flat_map(|v| [v.0.to_bits(), v.1.to_bits()])
}
fn key_parameters(bits: u32, tiny: f64) -> Result<(), String> {
    if bits > 61 || !tiny.is_finite() || tiny <= 0. {
        return Err("bits must be <=61 and tiny must be finite and positive".into());
    }
    Ok(())
}
fn u32size(n: usize) -> Result<u32, String> {
    n.try_into().map_err(|_| "GPU word offset overflow".into())
}
pub fn keys(
    vals: &[Complex],
    p: usize,
    bits: u32,
    tiny: f64,
    backend: Backend,
) -> Result<Vec<u64>, String> {
    key_parameters(bits, tiny)?;
    if p == 0 || vals.is_empty() || !vals.len().is_multiple_of(p) {
        return Err("invalid probe dimensions".into());
    }
    let n = vals.len() / p;
    let mut out = vec![0; n];
    if backend == Backend::CpuSoa {
        if threads(n) == 1 {
            for (dst, row) in out.iter_mut().zip(vals.chunks_exact(p)) {
                *dst = exact_eval::value_key(row, bits, tiny);
            }
            return Ok(out);
        }
        let chunk = n.div_ceil(threads(n));
        std::thread::scope(|s| {
            for (i, dst) in out.chunks_mut(chunk).enumerate() {
                s.spawn(move || {
                    for (j, v) in dst.iter_mut().enumerate() {
                        let at = (i * chunk + j) * p;
                        *v = exact_eval::value_key(&vals[at..at + p], bits, tiny);
                    }
                });
            }
        });
    } else {
        let total = 2 * vals.len() + n;
        u32size(total)?;
        let mut w = Vec::with_capacity(total);
        w.extend(words(vals));
        let param = Params {
            rows: n as u32,
            points: p as u32,
            bits,
            tiny,
            keys: w.len() as u32,
            ..Default::default()
        };
        w.resize(total, 0);
        backend.run(
            &mut w,
            &[Dispatch::linear(Kernel::Keys, param, n as u32)],
            &Transfers::split(param.keys as usize, total),
        )?;
        out.copy_from_slice(&w[param.keys as usize..]);
    }
    Ok(out)
}
fn leaf(v: Complex) -> ExactVal {
    exact_eval::leaf_exact(v.0, v.1)
}
fn flags(v: ExactVal) -> u8 {
    v.bad as u8 | ((v.amb as u8) << 1)
}
pub struct JoinResult {
    pub vals: Vec<Complex>,
    pub keys: Vec<u64>,
    pub valid: Vec<u8>,
}
pub fn join_frontier(
    left: &[Complex],
    right: &[Complex],
    p: usize,
    bits: u32,
    tiny: f64,
    backend: Backend,
) -> Result<JoinResult, String> {
    key_parameters(bits, tiny)?;
    if p == 0
        || left.is_empty()
        || right.is_empty()
        || !left.len().is_multiple_of(p)
        || !right.len().is_multiple_of(p)
    {
        return Err("invalid frontiers".into());
    }
    let n = right.len() / p;
    let rows = (left.len() / p)
        .checked_mul(n)
        .ok_or("frontier too large")?;
    let count = rows.checked_mul(p).ok_or("frontier too large")?;
    let total = ((left.len() as u128 + right.len() as u128 + count as u128 + rows as u128) * 2)
        .try_into()
        .map_err(|_| "frontier too large")?;
    u32size(total)?;
    let mut out = JoinResult {
        vals: vec![Complex::default(); count],
        keys: vec![0; rows],
        valid: vec![0; rows],
    };
    if backend == Backend::CpuSoa {
        let chunk = rows.div_ceil(threads(rows));
        std::thread::scope(|s| {
            for (block, ((values, keys), valid)) in out
                .vals
                .chunks_mut(chunk * p)
                .zip(out.keys.chunks_mut(chunk))
                .zip(out.valid.chunks_mut(chunk))
                .enumerate()
            {
                s.spawn(move || {
                    for (i, row) in values.chunks_exact_mut(p).enumerate() {
                        let index = block * chunk + i;
                        let a = (index / n) * p;
                        let b = (index % n) * p;
                        let mut ok = true;
                        for (j, dst) in row.iter_mut().enumerate() {
                            let v =
                                exact_eval::eml_exact_step(leaf(left[a + j]), leaf(right[b + j]));
                            *dst = Complex(v.re, v.im);
                            ok &= !v.bad;
                        }
                        keys[i] = exact_eval::value_key(row, bits, tiny);
                        valid[i] = ok as u8;
                    }
                });
            }
        });
    } else {
        let mut w = Vec::with_capacity(total);
        w.extend(words(left));
        let right_at = w.len() as u32;
        w.extend(words(right));
        let output = w.len() as u32;
        let keys = output + 2 * count as u32;
        let valid = keys + rows as u32;
        let param = Params {
            rows: rows as u32,
            right_rows: n as u32,
            points: p as u32,
            right: right_at,
            output,
            keys,
            valid,
            bits,
            tiny,
            ..Default::default()
        };
        w.resize(total, 0);
        backend.run(
            &mut w,
            &[Dispatch::linear(Kernel::Join, param, rows as u32)],
            &Transfers::split(output as usize, total),
        )?;
        for (v, src) in out
            .vals
            .iter_mut()
            .zip(w[output as usize..].as_chunks::<2>().0.iter())
        {
            *v = Complex(f64::from_bits(src[0]), f64::from_bits(src[1]));
        }
        out.keys.copy_from_slice(&w[keys as usize..valid as usize]);
        for (v, &src) in out.valid.iter_mut().zip(&w[valid as usize..]) {
            *v = src as u8;
        }
    }
    Ok(out)
}
struct CpuSoaBackend {
    re: Vec<f64>,
    im: Vec<f64>,
    k: Vec<i8>,
    flags: Vec<u8>,
}
impl CpuSoaBackend {
    fn new(len: usize) -> Self {
        Self {
            re: vec![0.; len],
            im: vec![0.; len],
            k: vec![0; len],
            flags: vec![0; len],
        }
    }
    fn set(&mut self, i: usize, v: ExactVal) {
        self.re[i] = v.re;
        self.im[i] = v.im;
        self.k[i] = v.k;
        self.flags[i] = flags(v);
    }
    fn get(&self, i: usize) -> ExactVal {
        ExactVal {
            re: self.re[i],
            im: self.im[i],
            k: self.k[i],
            bad: self.flags[i] & 1 != 0,
            amb: self.flags[i] & 2 != 0,
        }
    }
}
fn leaf_value(
    reg: usize,
    i: usize,
    x: &[Complex],
    y: &[Complex],
    z: Option<&[Complex]>,
) -> ExactVal {
    leaf(match reg {
        0 => Complex(1., 0.),
        1 => x[i],
        2 => y[i],
        _ => z.map_or(Complex(f64::NAN, 0.), |v| v[i]),
    })
}
fn cpu_eval(
    dag: &WavefrontDag,
    x: &[Complex],
    y: &[Complex],
    z: Option<&[Complex]>,
) -> Vec<ExactVal> {
    let n = x.len();
    let chunk = n.div_ceil(threads(n));
    let mut result = vec![leaf(Complex::default()); dag.roots.len() * n];
    std::thread::scope(|s| {
        let jobs: Vec<_> = (0..n)
            .step_by(chunk)
            .map(|start| {
                s.spawn(move || {
                    let p = chunk.min(n - start);
                    let mut w = CpuSoaBackend::new(dag.registers * p);
                    for reg in 0..4 {
                        for j in 0..p {
                            w.set(reg * p + j, leaf_value(reg, start + j, x, y, z));
                        }
                    }
                    for level in &dag.levels {
                        for &(dst, l, r) in level {
                            for j in 0..p {
                                w.set(
                                    dst as usize * p + j,
                                    exact_eval::eml_exact_step(
                                        w.get(l as usize * p + j),
                                        w.get(r as usize * p + j),
                                    ),
                                );
                            }
                        }
                    }
                    let mut block = Vec::with_capacity(p * dag.roots.len());
                    for &root in &dag.roots {
                        block.extend((0..p).map(|j| w.get(root as usize * p + j)));
                    }
                    (start, p, block)
                })
            })
            .collect();
        for job in jobs {
            let (start, p, block) = job.join().unwrap();
            for (i, src) in block.chunks_exact(p).enumerate() {
                result[i * n + start..i * n + start + p].copy_from_slice(src);
            }
        }
    });
    result
}
pub fn eval_dag_batch(
    dag: &WavefrontDag,
    x: &[Complex],
    y: &[Complex],
    z: Option<&[Complex]>,
    backend: Backend,
) -> Result<Vec<ExactVal>, String> {
    let n = x.len();
    if n == 0 || n != y.len() || z.is_some_and(|z| z.len() != n) {
        return Err("probe dimensions disagree".into());
    }
    if backend == Backend::CpuSoa {
        return Ok(cpu_eval(dag, x, y, z));
    }
    // Cap each dispatch's scratch space to 64 MiB, below Vulkan's guaranteed
    // 128 MiB storage-buffer range. Independent probe tiles need no barriers.
    let tile = (8 * 1024 * 1024 / (4 * dag.registers)).clamp(1, 65535 * 64);
    let mut result = vec![leaf(Complex::default()); dag.roots.len() * n];
    for start in (0..n).step_by(tile) {
        let p = tile.min(n - start);
        let plane = p * dag.registers;
        u32size(4 * plane + 3 * (dag.registers - 4))?;
        let mut w = vec![0; 4 * plane];
        let mut jobs = Vec::new();
        for reg in 0..4 {
            for j in 0..p {
                let idx = reg * p + j;
                let v = leaf_value(reg, start + j, x, y, z);
                w[idx] = v.re.to_bits();
                w[idx + plane] = v.im.to_bits();
                w[idx + 2 * plane] = v.k as u64;
                w[idx + 3 * plane] = flags(v) as u64;
            }
        }
        for level in &dag.levels {
            for batch in level.chunks(65535) {
                let args = Params {
                    points: p as u32,
                    plane: plane as u32,
                    ops: w.len() as u32,
                    op_count: batch.len() as u32,
                    ..Default::default()
                };
                for &(dst, l, r) in batch {
                    w.extend([dst as u64, l as u64, r as u64]);
                }
                jobs.push(Dispatch {
                    kind: Kernel::Wave,
                    p: args,
                    x: p.div_ceil(64) as u32,
                    y: batch.len() as u32,
                });
            }
        }
        if !jobs.is_empty() {
            let mut upload: Vec<_> = (0..4).map(|i| i * plane..i * plane + 4 * p).collect();
            upload.push(4 * plane..w.len());
            let download = (0..4)
                .flat_map(|i| {
                    dag.roots.iter().map(move |&r| {
                        let start = i * plane + r as usize * p;
                        start..start + p
                    })
                })
                .collect();
            backend.run(&mut w, &jobs, &Transfers { upload, download })?;
        }
        for (i, &root) in dag.roots.iter().enumerate() {
            for j in 0..p {
                let idx = root as usize * p + j;
                let f = w[idx + 3 * plane];
                result[i * n + start + j] = ExactVal {
                    re: f64::from_bits(w[idx]),
                    im: f64::from_bits(w[idx + plane]),
                    k: w[idx + 2 * plane] as i8,
                    bad: f & 1 != 0,
                    amb: f & 2 != 0,
                };
            }
        }
    }
    Ok(result)
}

unsafe fn input<'a, T>(p: *const T, n: usize) -> Result<&'a [T], String> {
    if p.is_null()
        || !p.is_aligned()
        || n == 0
        || n > isize::MAX as usize / std::mem::size_of::<T>()
    {
        return Err("invalid input buffer".into());
    }
    Ok(slice::from_raw_parts(p, n))
}
unsafe fn write_text(s: &[u8], out: *mut u8, cap: usize) -> isize {
    if !out.is_null() && cap >= s.len() {
        ptr::copy_nonoverlapping(s.as_ptr(), out, s.len());
    }
    s.len() as isize
}
/// # Safety
/// A non-null output points to cap writable bytes. Returns required UTF-8 length.
#[no_mangle]
pub unsafe extern "C" fn eml_gpu_info_json(out: *mut u8, cap: usize) -> isize {
    write_text(info_json().as_bytes(), out, cap)
}
/// # Safety
/// Same two-call output convention as eml_gpu_info_json.
#[no_mangle]
pub unsafe extern "C" fn eml_gpu_cuda_source(out: *mut u8, cap: usize) -> isize {
    write_text(CUDA_KERNELS_SRC.as_bytes(), out, cap)
}
fn status(f: impl FnOnce() -> Result<(), String>) -> i32 {
    match f() {
        Ok(()) => 0,
        Err(e) => {
            eprintln!("eml GPU: {e}");
            -1
        }
    }
}
/// # Safety
/// vals contains rows*points elements. out holds rows disjoint, writable u64s.
#[no_mangle]
pub unsafe extern "C" fn eml_gpu_value_keys(
    vals: *const Complex,
    rows: usize,
    points: usize,
    bits: u32,
    tiny: f64,
    backend: u8,
    out: *mut u64,
) -> i32 {
    status(|| {
        if out.is_null() {
            return Err("null output".into());
        }
        let v = input(vals, rows.checked_mul(points).ok_or("size overflow")?)?;
        let keys = keys(v, points, bits, tiny, Backend::select(backend)?)?;
        ptr::copy_nonoverlapping(keys.as_ptr(), out, rows);
        Ok(())
    })
}
unsafe fn read_forest(
    blobs: *const u8,
    offsets: *const u32,
    trees: usize,
) -> Result<WavefrontDag, String> {
    let off = input(offsets, trees.checked_add(1).ok_or("offset overflow")?)?;
    if off[0] != 0 || off.windows(2).any(|w| w[1] <= w[0]) {
        return Err("invalid offsets".into());
    }
    let data = input(blobs, off[trees] as usize)?;
    let roots: Vec<_> = off
        .windows(2)
        .map(|w| &data[w[0] as usize..w[1] as usize])
        .collect();
    Ok(WavefrontDag::new(&roots)?)
}

/// # Safety
/// Offsets contains trees+1 entries into blobs. Output holds three u32s.
#[no_mangle]
pub unsafe extern "C" fn eml_gpu_wavefront_stats(
    blobs: *const u8,
    offsets: *const u32,
    trees: usize,
    out: *mut u32,
) -> i32 {
    status(|| {
        if out.is_null() {
            return Err("null stats".into());
        }
        let (g, d, w, _) = read_forest(blobs, offsets, trees)?.stats();
        ptr::copy_nonoverlapping([g as u32, d as u32, w as u32].as_ptr(), out, 3);
        Ok(())
    })
}
/// # Safety
/// Trees occupy blobs[offsets[i]..offsets[i+1]], offsets has trees+1 entries.
/// x,y and optional z contain points probes. Each disjoint output contains
/// trees*points elements except stats, which contains four u32s.
#[no_mangle]
pub unsafe extern "C" fn eml_gpu_eval_dag_batch(
    blobs: *const u8,
    offsets: *const u32,
    trees: usize,
    x: *const Complex,
    y: *const Complex,
    z: *const Complex,
    points: usize,
    backend: u8,
    out: *mut Complex,
    k: *mut i8,
    f: *mut u8,
    stats: *mut u32,
) -> i32 {
    status(|| {
        if out.is_null()
            || k.is_null()
            || f.is_null()
            || stats.is_null()
            || trees == 0
            || trees
                .checked_mul(points)
                .is_none_or(|n| n > isize::MAX as usize / 16)
        {
            return Err("invalid DAG outputs".into());
        }
        let dag = read_forest(blobs, offsets, trees)?;
        let backend = Backend::select(backend)?;
        let vals = eval_dag_batch(
            &dag,
            input(x, points)?,
            input(y, points)?,
            if z.is_null() {
                None
            } else {
                Some(input(z, points)?)
            },
            backend,
        )?;
        for (i, v) in vals.into_iter().enumerate() {
            *out.add(i) = Complex(v.re, v.im);
            *k.add(i) = v.k;
            *f.add(i) = flags(v);
        }
        let (g, l, w, _) = dag.stats();
        ptr::copy_nonoverlapping(
            [g as u32, l as u32, w as u32, backend as u32].as_ptr(),
            stats,
            4,
        );
        Ok(())
    })
}
/// # Safety
/// left/right contain m*p/n*p complex values. Disjoint output buffers hold
/// m*n*p complex values, m*n keys and m*n validity bytes respectively.
#[no_mangle]
pub unsafe extern "C" fn eml_gpu_join_frontier(
    left: *const Complex,
    m: usize,
    right: *const Complex,
    n: usize,
    p: usize,
    bits: u32,
    tiny: f64,
    backend: u8,
    vals: *mut Complex,
    keys: *mut u64,
    valid: *mut u8,
) -> i32 {
    status(|| {
        if vals.is_null() || keys.is_null() || valid.is_null() {
            return Err("null output".into());
        }
        let out = join_frontier(
            input(left, m.checked_mul(p).ok_or("size overflow")?)?,
            input(right, n.checked_mul(p).ok_or("size overflow")?)?,
            p,
            bits,
            tiny,
            Backend::select(backend)?,
        )?;
        ptr::copy_nonoverlapping(out.vals.as_ptr(), vals, out.vals.len());
        ptr::copy_nonoverlapping(out.keys.as_ptr(), keys, out.keys.len());
        ptr::copy_nonoverlapping(out.valid.as_ptr(), valid, out.valid.len());
        Ok(())
    })
}

use crate::dagn::WavefrontPlanN;
/// Records step zero, multiples of stride, and the final step exactly once.
pub struct ForStep<'a> {
    pub states: &'a [Complex],
    pub params: &'a [Complex],
    pub batch: usize,
    pub n_state: usize,
    pub steps: usize,
    pub stride: usize,
}
impl ForStep<'_> {
    fn records(&self) -> usize {
        1 + self.steps.div_ceil(self.stride)
    }
    fn record(&self, t: usize) -> bool {
        t.is_multiple_of(self.stride) || t == self.steps
    }
    fn variable(&self, b: usize, i: usize, vars: usize) -> Complex {
        if i < self.n_state {
            self.states[b * self.n_state + i]
        } else {
            self.params[b * (vars - self.n_state) + i - self.n_state]
        }
    }
}
/// Input and output snapshots are batch-major. During evolution each register
/// is point-contiguous. CopyRegs gathers all outputs into distinct scratch
/// registers before a second dispatch commits them to the evolving inputs.
pub fn run_dagn(
    plan: &WavefrontPlanN,
    run: &ForStep<'_>,
    rollout: bool,
    backend: Backend,
) -> Result<Vec<Complex>, String> {
    let compact = (!rollout).then(|| plan.forward_slots());
    let plan = compact.as_ref().unwrap_or(plan);
    let (vars, b, m) = (plan.num_vars as usize, run.batch, plan.output_regs.len());
    if b == 0
        || m == 0
        || run.n_state > vars
        || run.stride == 0
        || run.steps == usize::MAX
        || b.checked_mul(run.n_state) != Some(run.states.len())
        || b.checked_mul(vars - run.n_state) != Some(run.params.len())
        || (rollout && run.n_state != m)
    {
        return Err("invalid trajectory dimensions".into());
    }
    let samples = if rollout { run.records() } else { 1 };
    let cells = b.checked_mul(m).ok_or("batch overflow")?;
    let count = cells.checked_mul(samples).ok_or("trajectory overflow")?;
    if count > isize::MAX as usize / 16 {
        return Err("trajectory exceeds address space".into());
    }
    let mut snapshots = vec![Complex::default(); count];
    if backend == Backend::CpuSoa {
        // Each scoped worker owns a batch tile and its register-major scratch.
        let chunk = b.div_ceil(threads(b));
        std::thread::scope(|scope| {
            let jobs: Vec<_> = (0..b)
                .step_by(chunk)
                .map(|start| {
                    scope.spawn(move || {
                        let p = chunk.min(b - start);
                        let mut regs = CpuSoaBackend::new((plan.registers + m) * p);
                        for j in 0..p {
                            regs.set(j, leaf(Complex(1., 0.)));
                            for v in 0..vars {
                                regs.set((1 + v) * p + j, leaf(run.variable(start + j, v, vars)));
                            }
                        }
                        let mut local = Vec::with_capacity(samples * p * m);
                        if rollout {
                            local.extend_from_slice(&run.states[start * m..(start + p) * m]);
                        }
                        for t in 1..=if rollout { run.steps } else { 1 } {
                            for level in &plan.levels {
                                for &(dst, l, r) in level {
                                    for j in 0..p {
                                        regs.set(
                                            dst as usize * p + j,
                                            exact_eval::eml_exact_step(
                                                regs.get(l as usize * p + j),
                                                regs.get(r as usize * p + j),
                                            ),
                                        );
                                    }
                                }
                            }
                            for j in 0..p {
                                for (i, &root) in plan.output_regs.iter().enumerate() {
                                    let v = regs.get(root as usize * p + j);
                                    regs.set((plan.registers + i) * p + j, v);
                                    if !rollout || run.record(t) {
                                        local.push(Complex(v.re, v.im));
                                    }
                                }
                            }
                            if rollout {
                                for i in 0..m {
                                    for j in 0..p {
                                        regs.set(
                                            (i + 1) * p + j,
                                            regs.get((plan.registers + i) * p + j),
                                        );
                                    }
                                }
                            }
                        }
                        (start, p, local)
                    })
                })
                .collect();
            for job in jobs {
                let (start, p, data) = job.join().unwrap();
                for (i, block) in data.chunks_exact(p * m).enumerate() {
                    snapshots[i * cells + start * m..i * cells + (start + p) * m]
                        .copy_from_slice(block);
                }
            }
        });
        return Ok(snapshots);
    }
    // Tile independent trajectories if necessary; every time step for one
    // tile is submitted together and remains resident until its final snapshot.
    let per_point = (plan.registers + m)
        .checked_mul(4)
        .and_then(|n| n.checked_add(2 * m * samples))
        .ok_or("GPU buffer overflow")?;
    let max_batch = (8 * 1024 * 1024 / per_point).clamp(1, 65535 * 64);
    for start in (0..b).step_by(max_batch) {
        let p = max_batch.min(b - start);
        let plane = (plan.registers + m) * p;
        let gates: usize = plan.levels.iter().map(Vec::len).sum();
        let words = (per_point as u128) * (p as u128) + 3 * (gates as u128) + 2 * (m as u128);
        if words > u32::MAX as u128 {
            return Err("GPU storage exceeds register index range".into());
        }
        let mut w = vec![0; 4 * plane];
        for reg in 0..=vars {
            for j in 0..p {
                let v = leaf(if reg == 0 {
                    Complex(1., 0.)
                } else {
                    run.variable(start + j, reg - 1, vars)
                });
                let i = reg * p + j;
                w[i] = v.re.to_bits();
                w[i + plane] = v.im.to_bits();
                w[i + 2 * plane] = v.k as u64;
                w[i + 3 * plane] = flags(v).into();
            }
        }
        let mut wave = vec![];
        for level in &plan.levels {
            for ops in level.chunks(65535) {
                wave.push(Dispatch {
                    kind: Kernel::Wave,
                    x: p.div_ceil(64) as u32,
                    y: ops.len() as u32,
                    p: Params {
                        points: p as u32,
                        ops: w.len() as u32,
                        plane: plane as u32,
                        op_count: ops.len() as u32,
                        ..Default::default()
                    },
                });
                for &(dst, l, r) in ops {
                    w.extend([u64::from(dst), u64::from(l), u64::from(r)]);
                }
            }
        }
        let roots = w.len();
        w.extend(plan.output_regs.iter().copied().map(u64::from));
        let scratch = w.len();
        w.extend((plan.registers..plan.registers + m).map(|v| v as u64));
        let output = w.len();
        let mut upload: Vec<_> = (0..4)
            .map(|i| i * plane..i * plane + (1 + vars) * p)
            .collect();
        upload.push(4 * plane..output);
        let initial = usize::from(rollout);
        if rollout {
            snapshots[start * m..(start + p) * m]
                .copy_from_slice(&run.states[start * m..(start + p) * m]);
        }
        let end = output + 2 * p * m * (samples - initial);
        w.resize(end, 0);
        let copy = |ops: usize, dst: usize, snap: Option<usize>| {
            Dispatch::linear(
                Kernel::CopyRegs,
                Params {
                    rows: m as u32,
                    points: p as u32,
                    ops: ops as u32,
                    right: dst as u32,
                    plane: plane as u32,
                    valid: snap.is_some() as u32,
                    output: snap.unwrap_or(0) as u32,
                    ..Default::default()
                },
                (m * p) as u32,
            )
        };
        let mut jobs = vec![];
        let mut cursor = output;
        for t in 1..=if rollout { run.steps } else { 1 } {
            jobs.extend_from_slice(&wave);
            let snap = if !rollout || run.record(t) {
                let at = cursor;
                cursor += 2 * p * m;
                Some(at)
            } else {
                None
            };
            jobs.push(copy(roots, plan.registers, snap));
            if rollout && t < run.steps {
                jobs.push(copy(scratch, 1, None));
            }
        }
        if !jobs.is_empty() {
            backend.run(
                &mut w,
                &jobs,
                &Transfers {
                    upload,
                    download: std::iter::once(output..end).collect(),
                },
            )?;
        }
        for (i, block) in w[output..].chunks_exact(2 * p * m).enumerate() {
            for (dst, src) in snapshots
                [(initial + i) * cells + start * m..(initial + i) * cells + (start + p) * m]
                .iter_mut()
                .zip(block.as_chunks::<2>().0)
            {
                *dst = Complex(f64::from_bits(src[0]), f64::from_bits(src[1]));
            }
        }
    }
    Ok(snapshots)
}
/// Batch-major real outputs and the number of invalid gates per point.
pub fn run_real_f32(
    plan: &WavefrontPlanN,
    data: &[f32],
    batch: usize,
    backend: Backend,
) -> Result<(Vec<f32>, Vec<u32>), String> {
    let vars = plan.num_vars as usize;
    if batch == 0 || batch.checked_mul(vars) != Some(data.len()) {
        return Err("invalid real wavefront dimensions".into());
    }
    let plan = plan.forward_slots();
    let mut values = Vec::with_capacity(
        batch
            .checked_mul(plan.output_regs.len())
            .ok_or("output overflow")?,
    );
    let mut counts = vec![0; batch];
    if backend == Backend::CpuSoa {
        let mut regs = vec![0f32; plan.registers];
        for (j, count) in counts.iter_mut().enumerate() {
            regs[0] = 1.;
            regs[1..1 + vars].copy_from_slice(&data[j * vars..(j + 1) * vars]);
            for &(dst, l, r) in plan.levels.iter().flatten() {
                let (l, r) = (regs[l as usize], regs[r as usize]);
                let v = l.exp() - r.max(1e-38).ln();
                *count += u32::from(r <= 0. || !r.is_finite() || !l.is_finite() || !v.is_finite());
                regs[dst as usize] = v;
            }
            values.extend(plan.output_regs.iter().map(|&r| regs[r as usize]));
        }
        return Ok((values, counts));
    }
    let gates: usize = plan.levels.iter().map(Vec::len).sum();
    let tile = (16 * 1024 * 1024 / (plan.registers + 1)).clamp(1, 65535 * 64);
    for start in (0..batch).step_by(tile) {
        let n = tile.min(batch - start);
        // Even pitch aligns every register and transfer on a u64 boundary.
        let pitch = n.next_multiple_of(2);
        let valid = pitch * plan.registers;
        let metadata = valid + pitch;
        let end = metadata + 3 * gates;
        if end > u32::MAX as usize {
            return Err("real wavefront exceeds address range".into());
        }
        let mut storage = vec![0u64; end.div_ceil(2)];
        fn lanes(storage: &mut [u64]) -> &mut [u32] {
            // u64 alignment suffices for u32. Both types accept every bit pattern.
            unsafe {
                std::slice::from_raw_parts_mut(storage.as_mut_ptr().cast(), storage.len() * 2)
            }
        }
        let words = lanes(&mut storage);
        words[..n].fill(1f32.to_bits());
        for j in 0..n {
            for v in 0..vars {
                words[(v + 1) * pitch + j] = data[(start + j) * vars + v].to_bits();
            }
        }
        let mut jobs = Vec::new();
        let mut cursor = metadata;
        for level in &plan.levels {
            for chunk in level.chunks(65535) {
                jobs.push(Dispatch {
                    kind: Kernel::RealWave,
                    x: n.div_ceil(64) as u32,
                    y: chunk.len() as u32,
                    p: Params {
                        points: n as u32,
                        plane: pitch as u32,
                        valid: valid as u32,
                        ops: cursor as u32,
                        ..Default::default()
                    },
                });
                for &(dst, l, r) in chunk {
                    words[cursor..cursor + 3].copy_from_slice(&[dst, l, r]);
                    cursor += 3;
                }
            }
        }
        if !jobs.is_empty() {
            let mut download = Vec::with_capacity(1 + plan.output_regs.len());
            download.push(valid / 2..metadata / 2);
            download.extend(plan.output_regs.iter().map(|&r| {
                let at = r as usize * pitch / 2;
                at..at + pitch / 2
            }));
            let upload = vec![0..(vars + 1) * pitch / 2, valid / 2..storage.len()];
            backend.run(&mut storage, &jobs, &Transfers { upload, download })?;
        }
        let words = lanes(&mut storage);
        counts[start..start + n].copy_from_slice(&words[valid..valid + n]);
        for j in 0..n {
            values.extend(
                plan.output_regs
                    .iter()
                    .map(|&r| f32::from_bits(words[r as usize * pitch + j])),
            );
        }
    }
    Ok((values, counts))
}

/// # Safety
/// Forest, input, output and count buffers must be valid and disjoint.
/// Input and output hold batch*vars and batch*m floats; counts holds batch u32s.
#[no_mangle]
pub unsafe extern "C" fn eml_gpu_eval_real_f32(
    blobs: *const u8,
    off: *const u32,
    m: usize,
    vars: usize,
    data: *const f32,
    batch: usize,
    backend: u8,
    out: *mut f32,
    counts: *mut u32,
) -> i32 {
    status(|| {
        if out.is_null() || counts.is_null() {
            return Err("null output".into());
        }
        let plan = WavefrontPlanN::new(&crate::dagn::forest(blobs, off, m)?, u32size(vars)?)?;
        let x = input(data, batch.checked_mul(vars).ok_or("batch overflow")?)?;
        let (y, c) = run_real_f32(&plan, x, batch, Backend::select(backend)?)?;
        ptr::copy_nonoverlapping(y.as_ptr(), out, y.len());
        ptr::copy_nonoverlapping(c.as_ptr(), counts, c.len());
        Ok(())
    })
}
unsafe fn grid<'a>(p: *const Complex, b: usize, n: usize) -> Result<&'a [Complex], String> {
    if n == 0 {
        return Ok(&[]);
    }
    input(p, b.checked_mul(n).ok_or("grid size overflow")?)
}
/// # Safety
/// Input contains batch*vars complex values; output holds batch*m. Offsets
/// contains m+1 entries into blobs. Sizes and pointers must describe disjoint buffers.
#[no_mangle]
pub unsafe extern "C" fn eml_gpu_eval_dagn_batch(
    blobs: *const u8,
    off: *const u32,
    m: usize,
    vars: usize,
    data: *const Complex,
    batch: usize,
    backend: u8,
    out: *mut Complex,
) -> i32 {
    status(|| {
        if out.is_null() {
            return Err("null output".into());
        }
        let plan = WavefrontPlanN::new(&crate::dagn::forest(blobs, off, m)?, u32size(vars)?)?;
        let run = ForStep {
            states: grid(data, batch, vars)?,
            params: &[],
            batch,
            n_state: vars,
            steps: 1,
            stride: 1,
        };
        let vals = run_dagn(&plan, &run, false, Backend::select(backend)?)?;
        ptr::copy_nonoverlapping(vals.as_ptr(), out, vals.len());
        Ok(())
    })
}
/// # Safety
/// Offsets contains state+1 entries. Initial and params contain batch rows
/// of state and fixed values respectively. Output holds (1+ceil(steps/stride))
/// snapshots, each batch*state complex values. Buffers must be disjoint.
#[no_mangle]
pub unsafe extern "C" fn eml_gpu_rollout_dagn(
    blobs: *const u8,
    off: *const u32,
    state: usize,
    fixed: usize,
    initial: *const Complex,
    params: *const Complex,
    batch: usize,
    steps: usize,
    stride: usize,
    backend: u8,
    out: *mut Complex,
) -> i32 {
    status(|| {
        if out.is_null() {
            return Err("null output".into());
        }
        let vars = u32size(state.checked_add(fixed).ok_or("arity overflow")?)?;
        let plan = WavefrontPlanN::new(&crate::dagn::forest(blobs, off, state)?, vars)?;
        let run = ForStep {
            states: grid(initial, batch, state)?,
            params: grid(params, batch, fixed)?,
            batch,
            n_state: state,
            steps,
            stride,
        };
        let vals = run_dagn(&plan, &run, true, Backend::select(backend)?)?;
        ptr::copy_nonoverlapping(vals.as_ptr(), out, vals.len());
        Ok(())
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn levels_observe_data_dependencies_and_deduplicate_roots() {
        let dag =
            WavefrontDag::new(&[&[255, 255, 1, 0, 255, 2, 0], &[255, 2, 0], &[255, 2, 0]]).unwrap();
        assert_eq!(dag.stats(), (3, 2, 2, 1.5));
        let mut available = std::collections::HashSet::from([0, 1, 2, 3]);
        for level in &dag.levels {
            assert!(level
                .iter()
                .all(|&(_, l, r)| available.contains(&l) && available.contains(&r)));
            for &(dst, _, _) in level {
                assert!(available.insert(dst));
            }
        }
        assert_eq!(dag.roots[1], dag.roots[2]);
    }
    #[test]
    fn empty_and_marker_forests_rejected() {
        assert!(WavefrontDag::new(&[]).is_err());
        assert!(WavefrontDag::new(&[&[4]]).is_err());
        assert_eq!(wavefront_stats(&[&[0]]).unwrap(), (0, 0, 0, 0.));
    }
}
