//! All FFI buffers are caller-owned, aligned and nonoverlapping for the stated lengths.
pub mod alpha_vm;
pub mod eml_enum;
pub mod flip_graph;

pub(crate) fn workers(request: usize, tasks: usize) -> usize {
    request.clamp(1, 64).min(tasks.max(1))
}
