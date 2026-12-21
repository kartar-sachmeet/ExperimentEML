//! All FFI buffers are caller-owned, aligned and nonoverlapping for the stated lengths.
pub mod alpha_vm;
pub mod dag_macro;
pub mod eml_enum;
pub mod flip_graph;

pub(crate) fn workers(request: usize, tasks: usize) -> usize {
    request.clamp(1, 64).min(tasks.max(1))
}
pub mod bigint;
pub mod dag;
pub mod godel;
pub mod exact_eval;
pub mod cards;
pub mod commonalities;
pub mod gpu;
pub mod dagn;
pub mod continuous;
pub mod continuous_train;
