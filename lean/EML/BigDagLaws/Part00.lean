import EML.Laws.Basic

/-! Exp 39: Fast DAG-native Lean-4-proved laws (including raw EML sizes 21..77+, Part00).
Every theorem is definitionally equal to its expanded `Tree.eml` law and passed Pass-2 axiom audit. -/

set_option maxRecDepth 8000
set_option maxHeartbeats 100000
set_option linter.unusedVariables false
set_option linter.unusedTactic false
set_option linter.unreachableTactic false

namespace EML.BigDagLaws

open EML EML.Laws

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `77dd243f8ce77f0b` -/
theorem big_dag_law_5 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml t0 (Tree.eml t0 t0) t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mLog1 (Tree.var 0)) (Tree.eml t0 t0) t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml t0 (Tree.eml t0 t0) t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mLog1 (Tree.var 0)) (Tree.eml t0 t0) t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mGadgEml_u_ne_zero hl.1.1
  have hn3 := hl.1.1.2.2
  have hn4 := hl.1.1.1.1.2.2
  have hn5 := hl.1.2.1.1.2.1.2.2
  have hn6 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.1
  have hn7 := hl.1.2.1.1.2.1.1.2.2
  have hn8 := hl.1.2.1.1.2.1.1.1.1.2.2
  have hn9 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.2.1
  have hn10 := hl.1.2.1.1.2.1.2.1.2.2
  have hn11 := hl.1.2.1.1.2.1.2.1.1.1.2.2
  have hn12 := mGadgEml_u_ne_zero hl.2.1
  have hn13 := hl.2.1.2.2
  have hn14 := hl.2.1.1.1.2.2
  have hn15 := mGadgEml_u_ne_zero hr
  have hn16 := hr.2.2
  have hn17 := mLog1_u_ne_zero hr.1.1
  have hn18 := hr.1.2.1.1.2.1.2.2
  have hn19 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1.1
  have hn20 := hr.1.2.1.1.2.1.1.2.2
  have hn21 := hr.1.2.1.1.2.1.1.1.1.2.2
  have hn22 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1.2.1
  have hn23 := hr.1.2.1.1.2.1.2.1.2.2
  have hn24 := hr.1.2.1.1.2.1.2.1.1.1.2.2
  have hn25 := mGadgEml_u_ne_zero hr.2.1
  have hn26 := hr.2.1.2.2
  have hn27 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `3ed72d17311911dc` -/
theorem big_dag_law_6 (env : Env)
    (hl : (let t0 : Tree := (mSub (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (mGadgEml (Tree.var 1) (Tree.eml t0 t0) t0) t0)).Defined env)
    (hr : (let t0 : Tree := (mSub (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (mGadgEml t0 (Tree.eml t0 t0) t0) t0)).Defined env) :
    (let t0 : Tree := (mSub (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (mGadgEml (Tree.var 1) (Tree.eml t0 t0) t0) t0)).eval env = (let t0 : Tree := (mSub (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (mGadgEml t0 (Tree.eml t0 t0) t0) t0)).eval env := by
  let t0 : Tree := (mSub (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := hl.1.1.2.2
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn4 := hl.1.2.1.1.2.1.2.2
  have hn5 := hl.1.2.1.1.2.1.1.2.1.1.2.1.2.2
  have hn6 := mSub_u_ne_zero hl.1.2.1.1.2.1.1.2.1.1.2.1.1
  have hn7 := hl.1.2.1.1.2.1.1.2.1.1.2.1.1.2.2
  have hn8 := mSub_u_ne_zero hl.1.2.1.1.2.1.1.2.1.1.2.1.2.1
  have hn9 := hl.1.2.1.1.2.1.1.2.1.1.2.1.2.1.2.2
  have hn10 := mSub_u_ne_zero hl.1.2.1.1.2.1.2.1
  have hn11 := hl.1.2.1.1.2.1.2.1.2.2
  have hn12 := mSub_u_ne_zero hl.2.1
  have hn13 := hl.2.1.2.2
  have hn14 := mGadgEml_u_ne_zero hr
  have hn15 := hr.2.2
  have hn16 := hr.1.1.2.2
  have hn17 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn18 := hr.1.2.1.1.2.1.2.2
  have hn19 := mSub_u_ne_zero hr.1.2.1.1.2.1.1.1
  have hn20 := hr.1.2.1.1.2.1.1.1.2.2
  have hn21 := hr.1.2.1.1.2.1.1.2.1.1.2.1.2.2
  have hn22 := mSub_u_ne_zero hr.1.2.1.1.2.1.1.2.1.1.2.1.1
  have hn23 := hr.1.2.1.1.2.1.1.2.1.1.2.1.1.2.2
  have hn24 := mSub_u_ne_zero hr.1.2.1.1.2.1.1.2.1.1.2.1.2.1
  have hn25 := hr.1.2.1.1.2.1.1.2.1.1.2.1.2.1.2.2
  have hn26 := mSub_u_ne_zero hr.1.2.1.1.2.1.2.1
  have hn27 := hr.1.2.1.1.2.1.2.1.2.2
  have hn28 := mSub_u_ne_zero hr.2.1
  have hn29 := hr.2.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `e5d1b1d3488a7d81` -/
theorem big_dag_law_27 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml t0 t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mSub (Tree.var 0) (Tree.var 1)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml t0 t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mSub (Tree.var 0) (Tree.var 1)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mGadgEml_u_ne_zero hl.1.1
  have hn3 := hl.1.1.2.2
  have hn4 := hl.1.1.1.1.2.2
  have hn5 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn6 := hl.1.2.1.1.2.1.2.2
  have hn7 := hl.1.2.1.1.2.1.1.1.2.2
  have hn8 := mGadgEml_u_ne_zero hl.2.1
  have hn9 := hl.2.1.2.2
  have hn10 := hl.2.1.1.1.2.2
  have hn11 := mGadgEml_u_ne_zero hr
  have hn12 := hr.2.2
  have hn13 := mSub_u_ne_zero hr.1.1
  have hn14 := hr.1.1.2.2
  have hn15 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn16 := hr.1.2.1.1.2.1.2.2
  have hn17 := hr.1.2.1.1.2.1.1.1.2.2
  have hn18 := mGadgEml_u_ne_zero hr.2.1
  have hn19 := hr.2.1.2.2
  have hn20 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `9c8f06550c1c85b3` -/
theorem big_dag_law_28 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml t0 t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mSub (Tree.var 1) (Tree.var 0)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml t0 t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mSub (Tree.var 1) (Tree.var 0)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mGadgEml_u_ne_zero hl.1.1
  have hn3 := hl.1.1.2.2
  have hn4 := hl.1.1.1.1.2.2
  have hn5 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn6 := hl.1.2.1.1.2.1.2.2
  have hn7 := hl.1.2.1.1.2.1.1.1.2.2
  have hn8 := mGadgEml_u_ne_zero hl.2.1
  have hn9 := hl.2.1.2.2
  have hn10 := hl.2.1.1.1.2.2
  have hn11 := mGadgEml_u_ne_zero hr
  have hn12 := hr.2.2
  have hn13 := mSub_u_ne_zero hr.1.1
  have hn14 := hr.1.1.2.2
  have hn15 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn16 := hr.1.2.1.1.2.1.2.2
  have hn17 := hr.1.2.1.1.2.1.1.1.2.2
  have hn18 := mGadgEml_u_ne_zero hr.2.1
  have hn19 := hr.2.1.2.2
  have hn20 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `8d7f4d479e9e0627` -/
theorem big_dag_law_41 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml t0 t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml t0 t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mGadgEml_u_ne_zero hl.1.1
  have hn3 := hl.1.1.2.2
  have hn4 := hl.1.1.1.1.2.2
  have hn5 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn6 := hl.1.2.1.1.2.1.2.2
  have hn7 := hl.1.2.1.1.2.1.1.1.2.2
  have hn8 := mGadgEml_u_ne_zero hl.2.1
  have hn9 := hl.2.1.2.2
  have hn10 := hl.2.1.1.1.2.2
  have hn11 := mGadgEml_u_ne_zero hr
  have hn12 := hr.2.2
  have hn13 := hr.1.1.2.2
  have hn14 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn15 := hr.1.2.1.1.2.1.2.2
  have hn16 := hr.1.2.1.1.2.1.1.1.2.2
  have hn17 := mGadgEml_u_ne_zero hr.2.1
  have hn18 := hr.2.1.2.2
  have hn19 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `3b843e908a3e518a` -/
theorem big_dag_law_45 (env : Env)
    (hl : (let t0 : Tree := (mLog1 (Tree.var 0)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mSub (Tree.eml (Tree.var 1) t0) Tree.one)) t0); (Tree.eml (Tree.eml t0 (mSub t1 Tree.one)) t0)).Defined env)
    (hr : (let t0 : Tree := (mLog1 (Tree.var 0)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mSub (Tree.eml (Tree.var 1) t0) Tree.one)) t0); (mSub (mExp (Tree.eml t0 t1)) t0)).Defined env) :
    (let t0 : Tree := (mLog1 (Tree.var 0)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mSub (Tree.eml (Tree.var 1) t0) Tree.one)) t0); (Tree.eml (Tree.eml t0 (mSub t1 Tree.one)) t0)).eval env = (let t0 : Tree := (mLog1 (Tree.var 0)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mSub (Tree.eml (Tree.var 1) t0) Tree.one)) t0); (mSub (mExp (Tree.eml t0 t1)) t0)).eval env := by
  let t0 : Tree := (mLog1 (Tree.var 0))
  let t1 : Tree := (Tree.eml (Tree.eml t0 (mSub (Tree.eml (Tree.var 1) t0) Tree.one)) t0)
  have hn0 := hl.2.2
  have hn1 := hl.1.2.2
  have hn2 := mLog1_u_ne_zero hl.1.1
  have hn3 := mSub_u_ne_zero hl.1.2.1
  have hn4 := hl.1.2.1.2.2
  have hn5 := hl.1.2.1.1.2.1.1.2.1.2.2
  have hn6 := hl.1.2.1.1.2.1.1.2.1.1.2.2
  have hn7 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.1.1
  have hn8 := mSub_u_ne_zero hl.1.2.1.1.2.1.1.2.1.1.2.1
  have hn9 := hl.1.2.1.1.2.1.1.2.1.1.2.1.2.2
  have hn10 := hl.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.2.2
  have hn11 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.2.1
  have hn12 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.2.1
  have hn13 := mLog1_u_ne_zero hl.2.1
  have hn14 := mSub_u_ne_zero hr
  have hn15 := hr.2.2
  have hn16 := hr.1.2.1.1.2.1.1.2.2
  have hn17 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.1
  have hn18 := hr.1.2.1.1.2.1.1.2.1.2.2
  have hn19 := hr.1.2.1.1.2.1.1.2.1.1.2.2
  have hn20 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.1.1
  have hn21 := mSub_u_ne_zero hr.1.2.1.1.2.1.1.2.1.1.2.1
  have hn22 := hr.1.2.1.1.2.1.1.2.1.1.2.1.2.2
  have hn23 := hr.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.2.2
  have hn24 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.2.1
  have hn25 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.2.1
  have hn26 := mLog1_u_ne_zero hr.2.1
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `3194d77821eee2c5` -/
theorem big_dag_law_57 (env : Env)
    (hl : (let t0 : Tree := (mSub (Tree.var 0) (Tree.var 1)); (mGadgEml (mLog1 (Tree.var 1)) (mGadgEml t0 (Tree.var 0) (Tree.var 1)) t0)).Defined env)
    (hr : (let t0 : Tree := (mSub (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) t0 t0)).Defined env) :
    (let t0 : Tree := (mSub (Tree.var 0) (Tree.var 1)); (mGadgEml (mLog1 (Tree.var 1)) (mGadgEml t0 (Tree.var 0) (Tree.var 1)) t0)).eval env = (let t0 : Tree := (mSub (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) t0 t0)).eval env := by
  let t0 : Tree := (mSub (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mLog1_u_ne_zero hl.1.1
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn4 := hl.1.2.1.1.2.1.2.2
  have hn5 := mSub_u_ne_zero hl.1.2.1.1.2.1.1.1
  have hn6 := hl.1.2.1.1.2.1.1.1.2.2
  have hn7 := mSub_u_ne_zero hl.2.1
  have hn8 := hl.2.1.2.2
  have hn9 := mGadgEml_u_ne_zero hr
  have hn10 := hr.2.2
  have hn11 := hr.1.1.2.2
  have hn12 := mSub_u_ne_zero hr.1.2.1.1.2.1
  have hn13 := hr.1.2.1.1.2.1.2.2
  have hn14 := mSub_u_ne_zero hr.2.1
  have hn15 := hr.2.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `411f00c3c8a6da84` -/
theorem big_dag_law_61 (env : Env)
    (hl : (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp t0)))) t0); (Tree.eml (Tree.eml t0 (mSub t1 Tree.one)) t0)).Defined env)
    (hr : (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp t0)))) t0); (mSub (mExp (Tree.eml t0 t1)) t0)).Defined env) :
    (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp t0)))) t0); (Tree.eml (Tree.eml t0 (mSub t1 Tree.one)) t0)).eval env = (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp t0)))) t0); (mSub (mExp (Tree.eml t0 t1)) t0)).eval env := by
  let t0 : Tree := (mLog1 (Tree.var 1))
  let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp t0)))) t0)
  have hn0 := hl.2.2
  have hn1 := hl.1.2.2
  have hn2 := mLog1_u_ne_zero hl.1.1
  have hn3 := mSub_u_ne_zero hl.1.2.1
  have hn4 := hl.1.2.1.2.2
  have hn5 := hl.1.2.1.1.2.1.1.2.1.2.2
  have hn6 := hl.1.2.1.1.2.1.1.2.1.1.2.2
  have hn7 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.1.1
  have hn8 := hl.1.2.1.1.2.1.1.2.1.1.2.1.1.2.2
  have hn9 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.1
  have hn10 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.2.1
  have hn11 := mLog1_u_ne_zero hl.2.1
  have hn12 := mSub_u_ne_zero hr
  have hn13 := hr.2.2
  have hn14 := hr.1.2.1.1.2.1.1.2.2
  have hn15 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.1
  have hn16 := hr.1.2.1.1.2.1.1.2.1.2.2
  have hn17 := hr.1.2.1.1.2.1.1.2.1.1.2.2
  have hn18 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.1.1
  have hn19 := hr.1.2.1.1.2.1.1.2.1.1.2.1.1.2.2
  have hn20 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.1
  have hn21 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.2.1
  have hn22 := mLog1_u_ne_zero hr.2.1
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `2bc5bf939e32d787` -/
theorem big_dag_law_96 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 1)); (mGadgEml (mSub (Tree.var 0) (Tree.var 1)) t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 1)); (mGadgEml (mSub (Tree.var 0) (Tree.var 1)) t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mSub_u_ne_zero hl.1.1
  have hn3 := hl.1.1.2.2
  have hn4 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn5 := hl.1.2.1.1.2.1.2.2
  have hn6 := hl.1.2.1.1.2.1.1.1.2.2
  have hn7 := mGadgEml_u_ne_zero hl.2.1
  have hn8 := hl.2.1.2.2
  have hn9 := hl.2.1.1.1.2.2
  have hn10 := mGadgEml_u_ne_zero hr
  have hn11 := hr.2.2
  have hn12 := hr.1.1.2.2
  have hn13 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn14 := hr.1.2.1.1.2.1.2.2
  have hn15 := hr.1.2.1.1.2.1.1.1.2.2
  have hn16 := mGadgEml_u_ne_zero hr.2.1
  have hn17 := hr.2.1.2.2
  have hn18 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `88fb3df6499673a3` -/
theorem big_dag_law_100 (env : Env)
    (hl : (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp (mExp t0))))) t0); (mSub (mExp (Tree.eml t0 t1)) Tree.one)).Defined env)
    (hr : (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp (mExp t0))))) t0); (mExp (Tree.eml t0 (mSub t1 Tree.one)))).Defined env) :
    (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp (mExp t0))))) t0); (mSub (mExp (Tree.eml t0 t1)) Tree.one)).eval env = (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp (mExp t0))))) t0); (mExp (Tree.eml t0 (mSub t1 Tree.one)))).eval env := by
  let t0 : Tree := (mLog1 (Tree.var 1))
  let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp (mExp t0))))) t0)
  have hn0 := mSub_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := hl.1.2.1.1.2.1.1.2.2
  have hn3 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.1
  have hn4 := hl.1.2.1.1.2.1.1.2.1.2.2
  have hn5 := hl.1.2.1.1.2.1.1.2.1.1.2.2
  have hn6 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.1.1
  have hn7 := hl.1.2.1.1.2.1.1.2.1.1.2.1.1.2.2
  have hn8 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.1.1
  have hn9 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.2.1
  have hn10 := hr.1.2.2
  have hn11 := mLog1_u_ne_zero hr.1.1
  have hn12 := mSub_u_ne_zero hr.1.2.1
  have hn13 := hr.1.2.1.2.2
  have hn14 := hr.1.2.1.1.2.1.1.2.1.2.2
  have hn15 := hr.1.2.1.1.2.1.1.2.1.1.2.2
  have hn16 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.1.1
  have hn17 := hr.1.2.1.1.2.1.1.2.1.1.2.1.1.2.2
  have hn18 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.1.2.1.1.2.1.1.1
  have hn19 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.2.1
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `6da42a2d85ba2026` -/
theorem big_dag_law_101 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 1)); (mGadgEml (mExp (Tree.var 0)) t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 1)); (mGadgEml (mGadgEml (Tree.var 0) (Tree.var 1) (Tree.var 0)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 1)); (mGadgEml (mExp (Tree.var 0)) t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 1)); (mGadgEml (mGadgEml (Tree.var 0) (Tree.var 1) (Tree.var 0)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn3 := hl.1.2.1.1.2.1.2.2
  have hn4 := hl.1.2.1.1.2.1.1.1.2.2
  have hn5 := mGadgEml_u_ne_zero hl.2.1
  have hn6 := hl.2.1.2.2
  have hn7 := hl.2.1.1.1.2.2
  have hn8 := mGadgEml_u_ne_zero hr
  have hn9 := hr.2.2
  have hn10 := mGadgEml_u_ne_zero hr.1.1
  have hn11 := hr.1.1.2.2
  have hn12 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn13 := hr.1.2.1.1.2.1.2.2
  have hn14 := hr.1.2.1.1.2.1.1.1.2.2
  have hn15 := mGadgEml_u_ne_zero hr.2.1
  have hn16 := hr.2.1.2.2
  have hn17 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `f8f5024c5e9dc2bc` -/
theorem big_dag_law_104 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (mSub (Tree.var 1) (Tree.var 0)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (mSub (Tree.var 1) (Tree.var 0)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := hl.1.1.2.2
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn4 := hl.1.2.1.1.2.1.2.2
  have hn5 := hl.1.2.1.1.2.1.1.1.2.2
  have hn6 := mGadgEml_u_ne_zero hl.2.1
  have hn7 := hl.2.1.2.2
  have hn8 := hl.2.1.1.1.2.2
  have hn9 := mGadgEml_u_ne_zero hr
  have hn10 := hr.2.2
  have hn11 := mSub_u_ne_zero hr.1.1
  have hn12 := hr.1.1.2.2
  have hn13 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn14 := hr.1.2.1.1.2.1.2.2
  have hn15 := hr.1.2.1.1.2.1.1.1.2.2
  have hn16 := mGadgEml_u_ne_zero hr.2.1
  have hn17 := hr.2.1.2.2
  have hn18 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `00efe9e668230d9d` -/
theorem big_dag_law_108 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml (mExp (Tree.var 0)) t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml (mGadgEml (Tree.var 0) (Tree.var 1) (Tree.var 0)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml (mExp (Tree.var 0)) t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml (mGadgEml (Tree.var 0) (Tree.var 1) (Tree.var 0)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn3 := hl.1.2.1.1.2.1.2.2
  have hn4 := hl.1.2.1.1.2.1.1.1.2.2
  have hn5 := mGadgEml_u_ne_zero hl.2.1
  have hn6 := hl.2.1.2.2
  have hn7 := hl.2.1.1.1.2.2
  have hn8 := mGadgEml_u_ne_zero hr
  have hn9 := hr.2.2
  have hn10 := mGadgEml_u_ne_zero hr.1.1
  have hn11 := hr.1.1.2.2
  have hn12 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn13 := hr.1.2.1.1.2.1.2.2
  have hn14 := hr.1.2.1.1.2.1.1.1.2.2
  have hn15 := mGadgEml_u_ne_zero hr.2.1
  have hn16 := hr.2.1.2.2
  have hn17 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `2713055d734f9f9e` -/
theorem big_dag_law_109 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml (mSub (Tree.var 0) (Tree.var 1)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); (mGadgEml (mSub (Tree.var 0) (Tree.var 1)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := hl.1.1.2.2
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn4 := hl.1.2.1.1.2.1.2.2
  have hn5 := hl.1.2.1.1.2.1.1.1.2.2
  have hn6 := mGadgEml_u_ne_zero hl.2.1
  have hn7 := hl.2.1.2.2
  have hn8 := hl.2.1.1.1.2.2
  have hn9 := mGadgEml_u_ne_zero hr
  have hn10 := hr.2.2
  have hn11 := mSub_u_ne_zero hr.1.1
  have hn12 := hr.1.1.2.2
  have hn13 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn14 := hr.1.2.1.1.2.1.2.2
  have hn15 := hr.1.2.1.1.2.1.1.1.2.2
  have hn16 := mGadgEml_u_ne_zero hr.2.1
  have hn17 := hr.2.1.2.2
  have hn18 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `057577a4f7c1ba33` -/
theorem big_dag_law_111 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 0)); (mGadgEml (mSub (Tree.var 0) (Tree.var 1)) t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 0)); (mGadgEml (mSub (Tree.var 0) (Tree.var 1)) t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mSub_u_ne_zero hl.1.1
  have hn3 := hl.1.1.2.2
  have hn4 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn5 := hl.1.2.1.1.2.1.2.2
  have hn6 := hl.1.2.1.1.2.1.1.1.2.2
  have hn7 := mGadgEml_u_ne_zero hl.2.1
  have hn8 := hl.2.1.2.2
  have hn9 := hl.2.1.1.1.2.2
  have hn10 := mGadgEml_u_ne_zero hr
  have hn11 := hr.2.2
  have hn12 := hr.1.1.2.2
  have hn13 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn14 := hr.1.2.1.1.2.1.2.2
  have hn15 := hr.1.2.1.1.2.1.1.1.2.2
  have hn16 := mGadgEml_u_ne_zero hr.2.1
  have hn17 := hr.2.1.2.2
  have hn18 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `febd30881db2de01` -/
theorem big_dag_law_118 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml t0 (Tree.var 0)) t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 0)); (mGadgEml (mLog1 (Tree.var 0)) (Tree.eml t0 (Tree.var 0)) t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml t0 (Tree.var 0)) t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 0)); (mGadgEml (mLog1 (Tree.var 0)) (Tree.eml t0 (Tree.var 0)) t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := hl.1.1.2.2
  have hn3 := hl.1.2.1.1.2.1.2.2
  have hn4 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.1
  have hn5 := hl.1.2.1.1.2.1.1.2.2
  have hn6 := hl.1.2.1.1.2.1.1.1.1.2.2
  have hn7 := mGadgEml_u_ne_zero hl.2.1
  have hn8 := hl.2.1.2.2
  have hn9 := hl.2.1.1.1.2.2
  have hn10 := mGadgEml_u_ne_zero hr
  have hn11 := hr.2.2
  have hn12 := mLog1_u_ne_zero hr.1.1
  have hn13 := hr.1.2.1.1.2.1.2.2
  have hn14 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1.1
  have hn15 := hr.1.2.1.1.2.1.1.2.2
  have hn16 := hr.1.2.1.1.2.1.1.1.1.2.2
  have hn17 := mGadgEml_u_ne_zero hr.2.1
  have hn18 := hr.2.1.2.2
  have hn19 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `ac210e886a950b49` -/
theorem big_dag_law_125 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (mGadgEml (mLog1 (Tree.var 0)) (mExp (mGadgEml (Tree.var 0) (Tree.var 0) t0)) t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (Tree.eml (mGadgEml (Tree.var 0) (Tree.var 0) (mSub t0 Tree.one)) t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (mGadgEml (mLog1 (Tree.var 0)) (mExp (mGadgEml (Tree.var 0) (Tree.var 0) t0)) t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (Tree.eml (mGadgEml (Tree.var 0) (Tree.var 0) (mSub t0 Tree.one)) t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mLog1_u_ne_zero hl.1.1
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.1
  have hn4 := hl.1.2.1.1.2.1.1.2.2
  have hn5 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.1.2.1
  have hn6 := hl.1.2.1.1.2.1.1.2.1.2.2
  have hn7 := mGadgEml_u_ne_zero hl.2.1
  have hn8 := hl.2.1.2.2
  have hn9 := hr.2.2
  have hn10 := mGadgEml_u_ne_zero hr.1
  have hn11 := hr.1.2.2
  have hn12 := mSub_u_ne_zero hr.1.2.1
  have hn13 := hr.1.2.1.2.2
  have hn14 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1.1.2.1
  have hn15 := hr.1.2.1.1.2.1.1.2.1.2.2
  have hn16 := mGadgEml_u_ne_zero hr.2.1
  have hn17 := hr.2.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `642f6ab0544d2f09` -/
theorem big_dag_law_131 (env : Env)
    (hl : (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp (Tree.var 0))))) t0); (Tree.eml (Tree.eml t0 (mSub t1 Tree.one)) t0)).Defined env)
    (hr : (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp (Tree.var 0))))) t0); (mSub (mExp (Tree.eml t0 t1)) t0)).Defined env) :
    (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp (Tree.var 0))))) t0); (Tree.eml (Tree.eml t0 (mSub t1 Tree.one)) t0)).eval env = (let t0 : Tree := (mLog1 (Tree.var 1)); let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp (Tree.var 0))))) t0); (mSub (mExp (Tree.eml t0 t1)) t0)).eval env := by
  let t0 : Tree := (mLog1 (Tree.var 1))
  let t1 : Tree := (Tree.eml (Tree.eml t0 (mExp (Tree.eml Tree.one (mExp (Tree.var 0))))) t0)
  have hn0 := hl.2.2
  have hn1 := hl.1.2.2
  have hn2 := mLog1_u_ne_zero hl.1.1
  have hn3 := mSub_u_ne_zero hl.1.2.1
  have hn4 := hl.1.2.1.2.2
  have hn5 := hl.1.2.1.1.2.1.1.2.1.2.2
  have hn6 := hl.1.2.1.1.2.1.1.2.1.1.2.2
  have hn7 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.1.1
  have hn8 := hl.1.2.1.1.2.1.1.2.1.1.2.1.1.2.2
  have hn9 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1.2.1.2.1
  have hn10 := mLog1_u_ne_zero hl.2.1
  have hn11 := mSub_u_ne_zero hr
  have hn12 := hr.2.2
  have hn13 := hr.1.2.1.1.2.1.1.2.2
  have hn14 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.1
  have hn15 := hr.1.2.1.1.2.1.1.2.1.2.2
  have hn16 := hr.1.2.1.1.2.1.1.2.1.1.2.2
  have hn17 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.1.1
  have hn18 := hr.1.2.1.1.2.1.1.2.1.1.2.1.1.2.2
  have hn19 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1.2.1.2.1
  have hn20 := mLog1_u_ne_zero hr.2.1
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `eb6694931fb1c71f` -/
theorem big_dag_law_132 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (mGadgEml (mLog1 (Tree.var 0)) (mExp (mGadgEml (Tree.var 1) (Tree.var 0) t0)) t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (Tree.eml (mGadgEml (Tree.var 0) (Tree.var 0) (mSub t0 Tree.one)) t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (mGadgEml (mLog1 (Tree.var 0)) (mExp (mGadgEml (Tree.var 1) (Tree.var 0) t0)) t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (Tree.eml (mGadgEml (Tree.var 0) (Tree.var 0) (mSub t0 Tree.one)) t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mLog1_u_ne_zero hl.1.1
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.1
  have hn4 := hl.1.2.1.1.2.1.1.2.2
  have hn5 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.1.2.1
  have hn6 := hl.1.2.1.1.2.1.1.2.1.2.2
  have hn7 := mGadgEml_u_ne_zero hl.2.1
  have hn8 := hl.2.1.2.2
  have hn9 := hr.2.2
  have hn10 := mGadgEml_u_ne_zero hr.1
  have hn11 := hr.1.2.2
  have hn12 := mSub_u_ne_zero hr.1.2.1
  have hn13 := hr.1.2.1.2.2
  have hn14 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1.1.2.1
  have hn15 := hr.1.2.1.1.2.1.1.2.1.2.2
  have hn16 := mGadgEml_u_ne_zero hr.2.1
  have hn17 := hr.2.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `3156ee6a318518e0` -/
theorem big_dag_law_134 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.var 1) (Tree.var 0) (Tree.var 0)); (mGadgEml (mLog1 (Tree.var 1)) (mExp (mGadgEml (Tree.var 1) (Tree.var 0) t0)) t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.var 1) (Tree.var 0) (Tree.var 0)); (Tree.eml (mGadgEml (Tree.var 1) (Tree.var 0) (mSub t0 Tree.one)) t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.var 1) (Tree.var 0) (Tree.var 0)); (mGadgEml (mLog1 (Tree.var 1)) (mExp (mGadgEml (Tree.var 1) (Tree.var 0) t0)) t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.var 1) (Tree.var 0) (Tree.var 0)); (Tree.eml (mGadgEml (Tree.var 1) (Tree.var 0) (mSub t0 Tree.one)) t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.var 1) (Tree.var 0) (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mLog1_u_ne_zero hl.1.1
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.1
  have hn4 := hl.1.2.1.1.2.1.1.2.2
  have hn5 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.1.2.1
  have hn6 := hl.1.2.1.1.2.1.1.2.1.2.2
  have hn7 := mGadgEml_u_ne_zero hl.2.1
  have hn8 := hl.2.1.2.2
  have hn9 := hr.2.2
  have hn10 := mGadgEml_u_ne_zero hr.1
  have hn11 := hr.1.2.2
  have hn12 := mSub_u_ne_zero hr.1.2.1
  have hn13 := hr.1.2.1.2.2
  have hn14 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1.1.2.1
  have hn15 := hr.1.2.1.1.2.1.1.2.1.2.2
  have hn16 := mGadgEml_u_ne_zero hr.2.1
  have hn17 := hr.2.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `5836fa23c2dfdcb9` -/
theorem big_dag_law_140 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml t0 (Tree.var 0)) t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 1)); (mGadgEml (mGadg (Tree.var 0) (Tree.var 1)) (Tree.eml t0 (Tree.var 0)) t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.eml t0 (Tree.var 0)) t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 1)); (mGadgEml (mGadg (Tree.var 0) (Tree.var 1)) (Tree.eml t0 (Tree.var 0)) t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) (Tree.var 1) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := hl.1.1.2.2
  have hn3 := hl.1.2.1.1.2.1.2.2
  have hn4 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.1
  have hn5 := hl.1.2.1.1.2.1.1.2.2
  have hn6 := hl.1.2.1.1.2.1.1.1.1.2.2
  have hn7 := mGadgEml_u_ne_zero hl.2.1
  have hn8 := hl.2.1.2.2
  have hn9 := hl.2.1.1.1.2.2
  have hn10 := mGadgEml_u_ne_zero hr
  have hn11 := hr.2.2
  have hn12 := mGadg_u_ne_zero hr.1.1
  have hn13 := hr.1.2.1.1.2.1.2.2
  have hn14 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1.1
  have hn15 := hr.1.2.1.1.2.1.1.2.2
  have hn16 := hr.1.2.1.1.2.1.1.1.1.2.2
  have hn17 := mGadgEml_u_ne_zero hr.2.1
  have hn18 := hr.2.1.2.2
  have hn19 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `024cd1fb2e7d2655` -/
theorem big_dag_law_151 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mLog1 (Tree.var 1)) t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mLog1 (Tree.var 1)) t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mLog1_u_ne_zero hl.1.1
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn4 := hl.1.2.1.1.2.1.2.2
  have hn5 := hl.1.2.1.1.2.1.1.1.2.2
  have hn6 := mGadgEml_u_ne_zero hl.2.1
  have hn7 := hl.2.1.2.2
  have hn8 := hl.2.1.1.1.2.2
  have hn9 := mGadgEml_u_ne_zero hr
  have hn10 := hr.2.2
  have hn11 := hr.1.1.2.2
  have hn12 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn13 := hr.1.2.1.1.2.1.2.2
  have hn14 := hr.1.2.1.1.2.1.1.1.2.2
  have hn15 := mGadgEml_u_ne_zero hr.2.1
  have hn16 := hr.2.1.2.2
  have hn17 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `58d3dc4f225ae97c` -/
theorem big_dag_law_154 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mGadg (Tree.var 1) (Tree.var 0)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 0)) t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mGadg (Tree.var 1) (Tree.var 0)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := hl.1.1.2.2
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn4 := hl.1.2.1.1.2.1.2.2
  have hn5 := hl.1.2.1.1.2.1.1.1.2.2
  have hn6 := mGadgEml_u_ne_zero hl.2.1
  have hn7 := hl.2.1.2.2
  have hn8 := hl.2.1.1.1.2.2
  have hn9 := mGadgEml_u_ne_zero hr
  have hn10 := hr.2.2
  have hn11 := mGadg_u_ne_zero hr.1.1
  have hn12 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn13 := hr.1.2.1.1.2.1.2.2
  have hn14 := hr.1.2.1.1.2.1.1.1.2.2
  have hn15 := mGadgEml_u_ne_zero hr.2.1
  have hn16 := hr.2.1.2.2
  have hn17 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `7ad048bf3e92c18a` -/
theorem big_dag_law_159 (env : Env)
    (hl : (let t0 : Tree := (mLog1 (Tree.var 0)); (mGadgEml t0 (mGadg t0 (Tree.var 1)) t0)).Defined env)
    (hr : (let t0 : Tree := (mLog1 (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (mGadg t0 (Tree.var 1)) t0)).Defined env) :
    (let t0 : Tree := (mLog1 (Tree.var 0)); (mGadgEml t0 (mGadg t0 (Tree.var 1)) t0)).eval env = (let t0 : Tree := (mLog1 (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (mGadg t0 (Tree.var 1)) t0)).eval env := by
  let t0 : Tree := (mLog1 (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mLog1_u_ne_zero hl.1.1
  have hn3 := mGadg_u_ne_zero hl.1.2.1.1.2.1
  have hn4 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1
  have hn5 := mLog1_u_ne_zero hl.2.1
  have hn6 := mGadgEml_u_ne_zero hr
  have hn7 := hr.2.2
  have hn8 := hr.1.1.2.2
  have hn9 := mGadg_u_ne_zero hr.1.2.1.1.2.1
  have hn10 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1
  have hn11 := mLog1_u_ne_zero hr.2.1
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `b32ff318d773b5bd` -/
theorem big_dag_law_160 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (mGadgEml (Tree.var 1) (Tree.var 1) (Tree.var 0)) t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (mSub (Tree.var 0) (Tree.var 1)) (mGadgEml (Tree.var 1) (Tree.var 1) (Tree.var 0)) t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (mGadgEml (Tree.var 1) (Tree.var 1) (Tree.var 0)) t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (mSub (Tree.var 0) (Tree.var 1)) (mGadgEml (Tree.var 1) (Tree.var 1) (Tree.var 0)) t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := hl.1.1.2.2
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn4 := hl.1.2.1.1.2.1.2.2
  have hn5 := mGadgEml_u_ne_zero hl.2.1
  have hn6 := hl.2.1.2.2
  have hn7 := hl.2.1.1.1.2.2
  have hn8 := mGadgEml_u_ne_zero hr
  have hn9 := hr.2.2
  have hn10 := mSub_u_ne_zero hr.1.1
  have hn11 := hr.1.1.2.2
  have hn12 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn13 := hr.1.2.1.1.2.1.2.2
  have hn14 := mGadgEml_u_ne_zero hr.2.1
  have hn15 := hr.2.1.2.2
  have hn16 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `3a8144aa03898a9b` -/
theorem big_dag_law_165 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); let t1 : Tree := (Tree.eml (Tree.var 0) (Tree.var 1)); (mGadgEml t0 t0 (Tree.var 0))).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); let t1 : Tree := (Tree.eml (Tree.var 0) (Tree.var 1)); (mGadgEml (mExp (Tree.var 0)) t0 (Tree.var 0))).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); let t1 : Tree := (Tree.eml (Tree.var 0) (Tree.var 1)); (mGadgEml t0 t0 (Tree.var 0))).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0)); let t1 : Tree := (Tree.eml (Tree.var 0) (Tree.var 1)); (mGadgEml (mExp (Tree.var 0)) t0 (Tree.var 0))).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 0) (Tree.var 1)) (Tree.var 1) (Tree.var 0))
  let t1 : Tree := (Tree.eml (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mGadgEml_u_ne_zero hl.1.1
  have hn3 := hl.1.1.2.2
  have hn4 := hl.1.1.1.1.2.2
  have hn5 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn6 := hl.1.2.1.1.2.1.2.2
  have hn7 := hl.1.2.1.1.2.1.1.1.2.2
  have hn8 := mGadgEml_u_ne_zero hr
  have hn9 := hr.2.2
  have hn10 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn11 := hr.1.2.1.1.2.1.2.2
  have hn12 := hr.1.2.1.1.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `ff90ecf60a03c3f0` -/
theorem big_dag_law_166 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (mLog1 (Tree.var 1)) t0 t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) t0 t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (mLog1 (Tree.var 1)) t0 t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) t0 t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mLog1_u_ne_zero hl.1.1
  have hn3 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1
  have hn4 := hl.1.2.1.1.2.1.2.2
  have hn5 := hl.1.2.1.1.2.1.1.1.2.2
  have hn6 := mGadgEml_u_ne_zero hl.2.1
  have hn7 := hl.2.1.2.2
  have hn8 := hl.2.1.1.1.2.2
  have hn9 := mGadgEml_u_ne_zero hr
  have hn10 := hr.2.2
  have hn11 := hr.1.1.2.2
  have hn12 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1
  have hn13 := hr.1.2.1.1.2.1.2.2
  have hn14 := hr.1.2.1.1.2.1.1.1.2.2
  have hn15 := mGadgEml_u_ne_zero hr.2.1
  have hn16 := hr.2.1.2.2
  have hn17 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `e3ef42baf5456772` -/
theorem big_dag_law_178 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml t0 (Tree.var 0)) t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (mGadgEml t0 (Tree.eml t0 (Tree.var 0)) t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.eml t0 (Tree.var 0)) t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1)); (mGadgEml t0 (Tree.eml t0 (Tree.var 0)) t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.var 0) (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := hl.1.1.2.2
  have hn3 := hl.1.2.1.1.2.1.2.2
  have hn4 := mGadgEml_u_ne_zero hl.1.2.1.1.2.1.1
  have hn5 := hl.1.2.1.1.2.1.1.2.2
  have hn6 := mGadgEml_u_ne_zero hl.2.1
  have hn7 := hl.2.1.2.2
  have hn8 := mGadgEml_u_ne_zero hr
  have hn9 := hr.2.2
  have hn10 := mGadgEml_u_ne_zero hr.1.1
  have hn11 := hr.1.1.2.2
  have hn12 := hr.1.2.1.1.2.1.2.2
  have hn13 := mGadgEml_u_ne_zero hr.1.2.1.1.2.1.1
  have hn14 := hr.1.2.1.1.2.1.1.2.2
  have hn15 := mGadgEml_u_ne_zero hr.2.1
  have hn16 := hr.2.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: real (Im x = Im y = 0) · sha256: `0d996b226a35e9cc` -/
theorem big_dag_law_179 (env : Env)
    (hx_im : (env 0).im = 0) (hy_im : (env 1).im = 0)
    (hl : (let t0 : Tree := (mLog1 (Tree.var 0)); let t1 : Tree := (mExp (Tree.var 0)); (mGadgEml t1 (mGadg t0 t1) (mExp (Tree.var 1)))).Defined env)
    (hr : (let t0 : Tree := (mLog1 (Tree.var 0)); let t1 : Tree := (mExp (Tree.var 0)); (mGadgEml t0 (mGadg t0 t1) (mExp (Tree.var 1)))).Defined env) :
    (let t0 : Tree := (mLog1 (Tree.var 0)); let t1 : Tree := (mExp (Tree.var 0)); (mGadgEml t1 (mGadg t0 t1) (mExp (Tree.var 1)))).eval env = (let t0 : Tree := (mLog1 (Tree.var 0)); let t1 : Tree := (mExp (Tree.var 0)); (mGadgEml t0 (mGadg t0 t1) (mExp (Tree.var 1)))).eval env := by
  let t0 : Tree := (mLog1 (Tree.var 0))
  let t1 : Tree := (mExp (Tree.var 0))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := mGadg_u_ne_zero hl.1.2.1.1.2.1
  have hn3 := mLog1_u_ne_zero hl.1.2.1.1.2.1.1
  have hn4 := mGadgEml_u_ne_zero hr
  have hn5 := hr.2.2
  have hn6 := mLog1_u_ne_zero hr.1.1
  have hn7 := mGadg_u_ne_zero hr.1.2.1.1.2.1
  have hn8 := mLog1_u_ne_zero hr.1.2.1.1.2.1.1
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

/-- DAG-native O(1) proof · domain: global (Defined) · sha256: `35195d922deea68d` -/
theorem big_dag_law_190 (env : Env)
    (hl : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (mGadg (Tree.var 1) (Tree.var 0)) t0)).Defined env)
    (hr : (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mSub (Tree.var 1) (Tree.var 0)) (mGadg (Tree.var 1) (Tree.var 0)) t0)).Defined env) :
    (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (mGadg (Tree.var 1) (Tree.var 0)) t0)).eval env = (let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1)); (mGadgEml (mSub (Tree.var 1) (Tree.var 0)) (mGadg (Tree.var 1) (Tree.var 0)) t0)).eval env := by
  let t0 : Tree := (mGadgEml (Tree.eml (Tree.var 1) (Tree.var 0)) (Tree.var 0) (Tree.var 1))
  have hn0 := mGadgEml_u_ne_zero hl
  have hn1 := hl.2.2
  have hn2 := hl.1.1.2.2
  have hn3 := mGadg_u_ne_zero hl.1.2.1.1.2.1
  have hn4 := mGadgEml_u_ne_zero hl.2.1
  have hn5 := hl.2.1.2.2
  have hn6 := hl.2.1.1.1.2.2
  have hn7 := mGadgEml_u_ne_zero hr
  have hn8 := hr.2.2
  have hn9 := mSub_u_ne_zero hr.1.1
  have hn10 := hr.1.1.2.2
  have hn11 := mGadg_u_ne_zero hr.1.2.1.1.2.1
  have hn12 := mGadgEml_u_ne_zero hr.2.1
  have hn13 := hr.2.1.2.2
  have hn14 := hr.2.1.1.1.2.2
  simp only [mExp_eval, mSub_eval, mGadgEml_eval, exp_mLog1_eval, exp_mGadg_eval, Tree.eval, EML.eml, Complex.log_one, sub_zero, *]
  first
  | (ring1; done)
  | (simp only [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, div_ne_zero, ne_eq, not_false_eq_true, *]; first | (ring1; done) | (field_simp [Complex.exp_ne_zero, *]; ring1; done))
  | (have : True := trivial; simp [Complex.exp_sub, Complex.exp_log, Complex.exp_ne_zero, *]; try field_simp [Complex.exp_ne_zero, *]; ring1)

end EML.BigDagLaws
