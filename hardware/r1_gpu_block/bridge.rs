fn spirv(kind: usize) -> Result<Vec<u32>, String> {
    let src: &[u8] = match kind {
        0 => include_bytes!("BINARY_PATH/0.spv"),
        1 => include_bytes!("BINARY_PATH/1.spv"),
        2 => include_bytes!("BINARY_PATH/2.spv"),
        3 => include_bytes!("BINARY_PATH/3.spv"),
        _ => include_bytes!("BINARY_PATH/4.spv"),
    };
    Ok(src
        .chunks_exact(4)
        .map(|b| u32::from_le_bytes(b.try_into().unwrap()))
        .collect())
}
static GPU: OnceLock<Mutex<VulkanBackend>> = OnceLock::new();
#[no_mangle]
pub unsafe extern "C" fn init() -> *mut c_char {
    let msg = match VulkanBackend::new() {
        Ok(ctx) => {
            let name = ctx.name.clone();
            let _ = GPU.set(Mutex::new(ctx));
            name
        }
        Err(e) => format!("error: {e}"),
    };
    CString::new(msg).unwrap().into_raw()
}

// The caller provides an aligned FP32 array and twelve u32 fields per job.
#[no_mangle]
pub unsafe extern "C" fn execute(
    ptr: *mut u64,
    size: usize,
    table: *const u32,
    count: i32,
    offset: usize,
    len: usize,
) -> i32 {
    let mut gpu = GPU.get().unwrap().lock().unwrap();
    if offset > size || len > size - offset || size == 0 {
        return 2;
    }
    if count < 0 {
        if gpu.reserve(size * 8, true).is_err() {
            return 3;
        }
        if count == -1 {
            ptr::copy_nonoverlapping(ptr.add(offset), gpu.mapped.add(offset), len);
        } else {
            ptr::copy_nonoverlapping(gpu.mapped.add(offset), ptr.add(offset), len);
        }
        return 0;
    }
    let mut jobs = Vec::new();
    for a in slice::from_raw_parts(table, count as usize * 12).chunks_exact(12) {
        let p = Params {
            rows: a[3],
            points: a[4],
            right_rows: a[5],
            bits: a[6],
            right: a[7],
            output: a[8],
            keys: a[9],
            valid: a[10],
            plane: a[11],
            ..Default::default()
        };
        let kind = match a[0] {
            0 => Kernel::Keys,
            1 => Kernel::Join,
            2 => Kernel::Wave,
            3 => Kernel::CopyRegs,
            4 => Kernel::RealWave,
            _ => return 4,
        };
        jobs.push(Dispatch {
            kind,
            p,
            x: a[1],
            y: a[2],
        });
    }
    let io = Transfers {
        upload: vec![],
        download: vec![],
    };
    let current = gpu.buffer;
    if !gpu.prefer_local || current == 0 {
        return 5;
    }
    match gpu.run(slice::from_raw_parts_mut(ptr, size), &jobs, &io) {
        Ok(()) => {
            if gpu.buffer == current {
                0
            } else {
                6
            }
        }
        Err(e) => {
            eprintln!("{e}");
            1
        }
    }
}
