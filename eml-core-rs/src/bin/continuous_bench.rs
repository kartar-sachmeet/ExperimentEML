//! Pure-Rust GPU & CPU benchmark + 64x64 Continuous RTX frame renderer for
//! multiplication-free continuous EML Transformer, JEPA, and 3D Ray-Radiance models.

use eml_core::{
    continuous::{
        build_continuous_jepa_dag, build_continuous_jepa_rollout_dag, build_continuous_rtx_dag,
        build_continuous_transformer_dag, continuous_commonalities_report,
    },
    gpu::{self, Backend},
};
use std::{
    env,
    f64::consts::{PI, TAU},
    fs::{self, File},
    io::Write,
    path::PathBuf,
    time::Instant,
};

fn max_abs_diff(a: &[f64], b: &[f64]) -> f64 {
    a.iter()
        .zip(b.iter())
        .map(|(x, y)| (x - y).abs())
        .fold(0.0_f64, f64::max)
}

fn workspace_root() -> PathBuf {
    if let Ok(dir) = env::var("EML_OUT_DIR") {
        return PathBuf::from(dir);
    }
    let manifest = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    manifest
        .parent()
        .map_or_else(|| manifest.clone(), |p| p.join("experiments"))
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let gpu_json = gpu::info_json();
    let auto_be = Backend::select(0)?;
    let be_name = match auto_be {
        Backend::CudaRtc => "cuda_nvrtc",
        Backend::VulkanCompute => "vulkan_compute",
        Backend::CpuSoa => "cpu_soa",
    };

    println!("=== Continuous Multiplication-Free EML Suite (eml-core-rs) ===");
    println!("GPU Backend: {be_name} | {gpu_json}");

    // ------------------------------------------------------------------------
    // 1. Continuous EML Transformer (4 continuous Gaussian-linear streams)
    // ------------------------------------------------------------------------
    let n_streams = 4usize;
    let tf_batch = 4096usize;
    let tf = build_continuous_transformer_dag(n_streams)?;
    let tf_vars = tf.num_vars as usize;
    let mut tf_in = Vec::with_capacity(tf_batch * tf_vars);
    for row in 0..tf_batch {
        let phase = (row as f64) / (tf_batch as f64);
        let tau_q = -1.5 + 3.0 * phase;
        let lam_q = 0.25 + 0.4 * (TAU * phase).sin();
        tf_in.push(tau_q);
        tf_in.push(lam_q);
        for m in 0..n_streams {
            let mf = m as f64;
            tf_in.push(-1.2 + 0.8 * mf); // mu_m
            tf_in.push(0.15 + 0.2 * mf); // lam_m
            tf_in.push(0.1 * (mf - 1.5)); // log_bias_m
            tf_in.push((mf + 1.0) * 0.45 * (PI * phase).cos()); // v_{m,0}
            tf_in.push(0.35 - 0.2 * mf); // v_{m,1}
        }
    }
    // Warmup GPU shader/PTX compilation cache
    let _ = tf.eval_batch(&tf_in[..64 * tf_vars], 64, auto_be)?;
    let t0 = Instant::now();
    let tf_gpu = tf.eval_batch(&tf_in, tf_batch, auto_be)?;
    let tf_gpu_ms = t0.elapsed().as_secs_f64() * 1000.0;

    let t1 = Instant::now();
    let tf_cpu = tf.eval_batch(&tf_in, tf_batch, Backend::CpuSoa)?;
    let tf_cpu_ms = t1.elapsed().as_secs_f64() * 1000.0;
    let tf_err = max_abs_diff(&tf_gpu, &tf_cpu);
    let tf_mops = (tf.dag_gates as f64) * (tf_batch as f64) / (tf_gpu_ms * 1000.0);

    println!(
        "[1] Continuous Transformer (streams={n_streams}, batch={tf_batch}): gates={} depth={} max_width={} | GPU={tf_gpu_ms:.2} ms ({tf_mops:.2} M-EML/s) CPU={tf_cpu_ms:.2} ms | max_err={tf_err:.3e}",
        tf.dag_gates, tf.wavefront_depth, tf.max_level_width
    );

    // ------------------------------------------------------------------------
    // 2. Continuous EML JEPA + 16-step GPU World-Model Rollout (dim=4)
    // ------------------------------------------------------------------------
    let latent_dim = 4usize;
    let jepa_batch = 4096usize;
    let jepa = build_continuous_jepa_dag(latent_dim)?;
    let jepa_vars = jepa.num_vars as usize;
    let mut jepa_in = Vec::with_capacity(jepa_batch * jepa_vars);
    for row in 0..jepa_batch {
        let p = (row as f64) / (jepa_batch as f64);
        for d in 0..latent_dim {
            jepa_in.push(0.6 * ((d as f64 + 1.0) * PI * p).sin()); // ctx_amp
        }
        for d in 0..latent_dim {
            jepa_in.push(0.2 + 0.15 * (d as f64)); // ctx_rate
        }
        for d in 0..latent_dim {
            jepa_in.push(0.4 * ((d as f64 + 1.0) * PI * p).cos()); // target_z
        }
        jepa_in.push(0.35); // laplace_s
        jepa_in.push(0.25 + 0.5 * p); // horizon_delta
        jepa_in.push(-0.2 + 0.4 * p); // action_u
    }
    let _ = jepa.eval_batch(&jepa_in[..64 * jepa_vars], 64, auto_be)?;
    let t0 = Instant::now();
    let jepa_gpu = jepa.eval_batch(&jepa_in, jepa_batch, auto_be)?;
    let jepa_gpu_ms = t0.elapsed().as_secs_f64() * 1000.0;

    let t1 = Instant::now();
    let jepa_cpu = jepa.eval_batch(&jepa_in, jepa_batch, Backend::CpuSoa)?;
    let jepa_cpu_ms = t1.elapsed().as_secs_f64() * 1000.0;
    let jepa_err = max_abs_diff(&jepa_gpu, &jepa_cpu);
    let jepa_mops = (jepa.dag_gates as f64) * (jepa_batch as f64) / (jepa_gpu_ms * 1000.0);

    let ro = build_continuous_jepa_rollout_dag(latent_dim)?;
    let ro_batch = 2048usize;
    let ro_steps = 16usize;
    let ro_stride = 4usize;
    let mut ro_states = Vec::with_capacity(ro_batch * latent_dim);
    let mut ro_params = Vec::with_capacity(ro_batch * 2);
    for row in 0..ro_batch {
        let p = (row as f64) / (ro_batch as f64);
        for d in 0..latent_dim {
            ro_states.push(-0.6 + 1.2 * p + 0.15 * (d as f64));
        }
        ro_params.push(0.2 + 0.3 * p);
        ro_params.push(-0.25 + 0.5 * p);
    }
    let _ = ro.rollout_batch(
        &ro_states[..32 * latent_dim],
        &ro_params[..32 * 2],
        32,
        4,
        2,
        auto_be,
    )?;
    let t0 = Instant::now();
    let ro_gpu = ro.rollout_batch(&ro_states, &ro_params, ro_batch, ro_steps, ro_stride, auto_be)?;
    let ro_gpu_ms = t0.elapsed().as_secs_f64() * 1000.0;
    let ro_cpu = ro.rollout_batch(
        &ro_states,
        &ro_params,
        ro_batch,
        ro_steps,
        ro_stride,
        Backend::CpuSoa,
    )?;
    let ro_err = max_abs_diff(&ro_gpu, &ro_cpu);
    let ro_mops =
        (ro.dag_gates as f64) * (ro_batch as f64) * (ro_steps as f64) / (ro_gpu_ms * 1000.0);

    println!(
        "[2] Continuous JEPA (dim={latent_dim}, batch={jepa_batch}): gates={} depth={} max_width={} | GPU={jepa_gpu_ms:.2} ms ({jepa_mops:.2} M-EML/s) CPU={jepa_cpu_ms:.2} ms | max_err={jepa_err:.3e}",
        jepa.dag_gates, jepa.wavefront_depth, jepa.max_level_width
    );
    println!(
        "    JEPA 16-step GPU Rollout (batch={ro_batch}): step_gates={} depth={} | GPU={ro_gpu_ms:.2} ms ({ro_mops:.2} M-EML/s) | max_err={ro_err:.3e}",
        ro.dag_gates, ro.wavefront_depth
    );

    // ------------------------------------------------------------------------
    // 3. Continuous EML RTX 3D Analytic Ray-Radiance Renderer (64x64 = 4,096 rays, 3 spheres)
    // ------------------------------------------------------------------------
    let n_spheres = 3usize;
    let (width, height) = (64usize, 64usize);
    let rtx_batch = width * height;
    let rtx = build_continuous_rtx_dag(n_spheres)?;
    let rtx_vars = rtx.num_vars as usize;

    // Normalized directional key light from top-right-front
    let (lx_raw, ly_raw, lz_raw) = (0.55_f64, 0.70_f64, -0.65_f64);
    let ln = (lx_raw * lx_raw + ly_raw * ly_raw + lz_raw * lz_raw).sqrt();
    let (lx, ly, lz) = (lx_raw / ln, ly_raw / ln, lz_raw / ln);

    // 3 continuous 3D Gaussian radiance spheres (front-to-back along +z):
    // [cx, cy, cz, log_sharpness, log_density, col_r, col_g, col_b]
    let spheres: [[f64; 8]; 3] = [
        [-0.48, -0.10, 0.0, 1.35, 0.65, 2.2, -1.4, -1.2], // Ruby continuous sphere
        [0.48, -0.12, 0.35, 1.30, 0.60, -1.4, 2.0, -0.8], // Emerald continuous sphere
        [0.02, 0.44, 0.75, 1.15, 0.70, -1.1, -0.2, 2.3],  // Sapphire continuous sphere
    ];

    let mut rtx_in = Vec::with_capacity(rtx_batch * rtx_vars);
    let fov = 0.58_f64;
    for py in 0..height {
        let v = (1.0 - 2.0 * ((py as f64 + 0.5) / (height as f64))) * fov;
        for px in 0..width {
            let u = (2.0 * ((px as f64 + 0.5) / (width as f64)) - 1.0) * fov;
            let dn = (u * u + v * v + 1.0).sqrt();
            // Camera origin (0, 0, -2.6), unit ray direction (u/dn, v/dn, 1/dn)
            rtx_in.extend_from_slice(&[0.0, 0.0, -2.6, u / dn, v / dn, 1.0 / dn, lx, ly, lz]);
            for s in &spheres {
                rtx_in.extend_from_slice(s);
            }
        }
    }

    let _ = rtx.eval_batch(&rtx_in[..64 * rtx_vars], 64, auto_be)?;
    let t0 = Instant::now();
    let rtx_gpu = rtx.eval_batch(&rtx_in, rtx_batch, auto_be)?;
    let rtx_gpu_ms = t0.elapsed().as_secs_f64() * 1000.0;

    let t1 = Instant::now();
    let rtx_cpu = rtx.eval_batch(&rtx_in, rtx_batch, Backend::CpuSoa)?;
    let rtx_cpu_ms = t1.elapsed().as_secs_f64() * 1000.0;
    let rtx_err = max_abs_diff(&rtx_gpu, &rtx_cpu);
    let rtx_mops = (rtx.dag_gates as f64) * (rtx_batch as f64) / (rtx_gpu_ms * 1000.0);

    println!(
        "[3] Continuous RTX 3D Ray-Radiance ({width}x{height}={rtx_batch} rays, spheres={n_spheres}): gates={} depth={} max_width={} | GPU={rtx_gpu_ms:.2} ms ({rtx_mops:.2} M-EML/s) CPU={rtx_cpu_ms:.2} ms | max_err={rtx_err:.3e}",
        rtx.dag_gates, rtx.wavefront_depth, rtx.max_level_width
    );

    let out_dir = workspace_root();
    fs::create_dir_all(&out_dir)?;

    // Save 64x64 PPM frame rendered exclusively by multiplication-free EML gates!
    let ppm_path = out_dir.join("continuous_emlrs_rtx_frame.ppm");
    {
        let mut f = File::create(&ppm_path)?;
        write!(f, "P6\n{width} {height}\n255\n")?;
        let mut pixels = Vec::with_capacity(rtx_batch * 3);
        for px in 0..rtx_batch {
            let r = rtx_gpu[4 * px].clamp(0.0, 1.0);
            let g = rtx_gpu[4 * px + 1].clamp(0.0, 1.0);
            let b = rtx_gpu[4 * px + 2].clamp(0.0, 1.0);
            let trans = rtx_gpu[4 * px + 3].clamp(0.0, 1.0);
            // Deep cosmic backdrop blended by continuous transmittance T(ray)
            let bg_r = 0.04;
            let bg_g = 0.05;
            let bg_b = 0.10;
            let cr = (r + trans * bg_r).clamp(0.0, 1.0).powf(1.0 / 2.2);
            let cg = (g + trans * bg_g).clamp(0.0, 1.0).powf(1.0 / 2.2);
            let cb = (b + trans * bg_b).clamp(0.0, 1.0).powf(1.0 / 2.2);
            pixels.push((cr * 255.0).round() as u8);
            pixels.push((cg * 255.0).round() as u8);
            pixels.push((cb * 255.0).round() as u8);
        }
        f.write_all(&pixels)?;
    }

    let comm_json = continuous_commonalities_report()?;
    println!("[4] Cross-Paradigm Commonality DAG Compression: {comm_json}");

    let summary_path = out_dir.join("continuous_emlrs_summary.json");
    let summary_json = format!(
        r#"{{
  "active_backend": "{be_name}",
  "gpu": {gpu_json},
  "zero_multiplications": true,
  "zero_complex_macro_i": true,
  "continuous_domain": true,
  "models": {{
    "continuous_eml_transformer": {{
      "streams": {n_streams},
      "batch": {tf_batch},
      "num_vars": {},
      "num_outputs": {},
      "dag_gates": {},
      "wavefront_depth": {},
      "max_level_width": {},
      "gpu_ms": {tf_gpu_ms:.4},
      "cpu_ms": {tf_cpu_ms:.4},
      "throughput_mega_eml_gates_per_sec": {tf_mops:.4},
      "gpu_cpu_max_abs_err": {tf_err:.6e},
      "godel_hex_prefix": "{}"
    }},
    "continuous_eml_jepa": {{
      "latent_dim": {latent_dim},
      "batch": {jepa_batch},
      "num_vars": {},
      "num_outputs": {},
      "dag_gates": {},
      "wavefront_depth": {},
      "max_level_width": {},
      "gpu_ms": {jepa_gpu_ms:.4},
      "cpu_ms": {jepa_cpu_ms:.4},
      "throughput_mega_eml_gates_per_sec": {jepa_mops:.4},
      "gpu_cpu_max_abs_err": {jepa_err:.6e},
      "rollout_16step": {{
        "batch": {ro_batch},
        "steps": {ro_steps},
        "step_dag_gates": {},
        "wavefront_depth": {},
        "gpu_ms": {ro_gpu_ms:.4},
        "throughput_mega_eml_gates_per_sec": {ro_mops:.4},
        "gpu_cpu_max_abs_err": {ro_err:.6e}
      }},
      "godel_hex_prefix": "{}"
    }},
    "continuous_eml_rtx": {{
      "spheres": {n_spheres},
      "resolution": [{width}, {height}],
      "rays": {rtx_batch},
      "num_vars": {},
      "num_outputs": {},
      "dag_gates": {},
      "wavefront_depth": {},
      "max_level_width": {},
      "gpu_ms": {rtx_gpu_ms:.4},
      "cpu_ms": {rtx_cpu_ms:.4},
      "throughput_mega_eml_gates_per_sec": {rtx_mops:.4},
      "gpu_cpu_max_abs_err": {rtx_err:.6e},
      "rendered_ppm": "{}",
      "godel_hex_prefix": "{}"
    }}
  }},
  "commonalities": {comm_json}
}}
"#,
        tf.num_vars,
        tf.num_outputs,
        tf.dag_gates,
        tf.wavefront_depth,
        tf.max_level_width,
        &tf.dag_godel_hex[..tf.dag_godel_hex.len().min(48)],
        jepa.num_vars,
        jepa.num_outputs,
        jepa.dag_gates,
        jepa.wavefront_depth,
        jepa.max_level_width,
        ro.dag_gates,
        ro.wavefront_depth,
        &jepa.dag_godel_hex[..jepa.dag_godel_hex.len().min(48)],
        rtx.num_vars,
        rtx.num_outputs,
        rtx.dag_gates,
        rtx.wavefront_depth,
        rtx.max_level_width,
        ppm_path.display(),
        &rtx.dag_godel_hex[..rtx.dag_godel_hex.len().min(48)],
    );
    fs::write(&summary_path, summary_json)?;
    println!("Saved rendered frame: {}", ppm_path.display());
    println!("Saved JSON summary:   {}", summary_path.display());
    Ok(())
}
