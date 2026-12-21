fn spirv(_: usize) -> Result<Vec<u32>, String> {
    Ok(include_bytes!("projection.spv")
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

// -1 uploads, 0..4 time resident data, 5..9 repeat with readback.
#[no_mangle]
pub unsafe extern "C" fn dispatch(i: i32, m: u32, n: u32, k: u32, ptr: *mut u64) -> i32 {
    let mut gpu = GPU.get().unwrap().lock().unwrap();
    let start = ((n + m) * k + n * k / 4) as usize;
    let end = start + (m * n / 2) as usize;
    let data = slice::from_raw_parts_mut(ptr, end);
    let params = |bits| Params {
        rows: m,
        points: n,
        right_rows: k,
        bits,
        ..Default::default()
    };
    let mut jobs = Vec::with_capacity(2);
    let mut io = Transfers {
        upload: vec![],
        download: vec![],
    };
    if i < 0 {
        // Reserve the same memory type used by subsequent kernels.
        if let Err(e) = gpu.reserve(end * 8, true) {
            eprintln!("{e}");
            return 1;
        }
        ptr::copy_nonoverlapping(data.as_ptr(), gpu.mapped, start);
        return 0;
    }
    let mode = i as u32 % 5;
    if mode != 0 && mode != 3 {
        jobs.push(Dispatch::linear(Kernel::RealWave, params(5), m * k));
    }
    jobs.push(Dispatch {
        kind: Kernel::RealWave,
        p: params(mode),
        x: n,
        y: (m / 4).max(1),
    });
    if i >= 5 {
        io.download.push(start..end);
    }
    match gpu.run(data, &jobs, &io) {
        Ok(()) => 0,
        Err(e) => {
            eprintln!("{e}");
            1
        }
    }
}

// Flat FP32 buffer for the SGD benchmark. Layout matches projection.comp.
// Separate transfers keep I/O and the CPU loss diagnostic outside the timer.
#[no_mangle]
pub unsafe extern "C" fn train(mode: i32, n: u32, ptr: *mut u64) -> i32 {
    let (m, k) = (16, 1536);
    if !matches!(n, 256 | 1536) {
        return 1;
    }
    let size = ((2 * n * k + 2 * m * k + n + 3 * m * n) / 2) as usize;
    let mut gpu = GPU.get().unwrap().lock().unwrap();
    let data = slice::from_raw_parts_mut(ptr, size);
    if mode == -1 {
        if gpu.reserve(size * 8, true).is_err() {
            return 1;
        }
        ptr::copy_nonoverlapping(data.as_ptr(), gpu.mapped, size);
        return 0;
    }
    if mode == -2 {
        ptr::copy_nonoverlapping(gpu.mapped, data.as_mut_ptr(), size);
        return 0;
    }
    let mut jobs = Vec::new();
    for (phase, items) in [64 * (m / 4) * n, m * k, n * k].into_iter().enumerate() {
        let p = Params {
            rows: m,
            points: n,
            right_rows: k,
            bits: 6 + phase as u32 + 3 * mode as u32,
            ..Default::default()
        };
        jobs.push(Dispatch::linear(Kernel::RealWave, p, items));
    }
    let io = Transfers {
        upload: vec![],
        download: vec![],
    };
    match gpu.run(data, &jobs, &io) {
        Ok(()) => 0,
        Err(e) => {
            eprintln!("{e}");
            1
        }
    }
}
