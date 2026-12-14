#include <cxxrtl/cxxrtl.h>

#if defined(CXXRTL_INCLUDE_CAPI_IMPL) || \
    defined(CXXRTL_INCLUDE_VCD_CAPI_IMPL)
#include <cxxrtl/capi/cxxrtl_capi.cc>
#endif

#if defined(CXXRTL_INCLUDE_VCD_CAPI_IMPL)
#include <cxxrtl/capi/cxxrtl_capi_vcd.cc>
#endif

using namespace cxxrtl_yosys;

namespace cxxrtl_design {

// \top: 1
// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:29.1-382.10
struct p_eml__fused__signed4__lane : public module {
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:331.20-331.25
	wire<32> p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_acc__k;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:330.19-330.21
	wire<6> p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_ka;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:329.28-329.32
	wire<6> p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_k__in;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:328.37-328.37
	wire<32> p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:96.22-96.23
	wire<6> p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e_r;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:95.22-95.23
	wire<13> p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e_s;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:94.28-94.28
	wire<19> p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:96.22-96.23
	wire<6> p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e_r;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:95.22-95.23
	wire<13> p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e_s;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:94.28-94.28
	wire<19> p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:86.22-86.23
	wire<6> p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e_r;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:85.22-85.23
	wire<14> p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e_s;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:84.28-84.28
	wire<20> p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:86.22-86.23
	wire<6> p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e_r;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:85.22-85.23
	wire<14> p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e_s;
	// \nosync: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:84.28-84.28
	wire<20> p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e__24_result;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:314.32-314.39
	wire<19> p_ln__phi3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:314.23-314.30
	wire<19> p_ln__plo3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:313.23-313.31
	wire<23> p_ln__base3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:312.23-312.31
	wire<36> p_ln__word2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:311.23-311.30
	wire<12> p_ln__rem2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:310.32-310.39
	wire<6> p_ln__exp3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:310.23-310.30
	wire<6> p_ln__exp2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:309.41-309.48
	wire<34> p_ln__max3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:309.32-309.39
	wire<34> p_ln__max2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:309.23-309.30
	wire<34> p_ln__max1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:308.23-308.31
	wire<32> p_ln__norm1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:307.15-307.21
	wire<3> p_ln__bad;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:306.23-306.28
	wire<6> p_ln__p1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:305.37-305.42
	wire<1> p_ln__v3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:305.30-305.35
	wire<1> p_ln__v2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:305.23-305.28
	wire<1> p_ln__v1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:271.16-271.24
	wire<46> p_sum__full;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:235.31-235.37
	wire<20> p_phi__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:235.23-235.29
	wire<20> p_plo__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:234.23-234.30
	wire<24> p_base__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:233.18-233.29
	wire<1> p_saturate__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:233.9-233.16
	wire<1> p_tiny__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:232.16-232.24
	wire<34> p_round__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:231.15-231.23
	wire<6> p_shift__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:228.38-228.43
	wire<1> p_gz__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:228.31-228.36
	wire<1> p_gs__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:228.23-228.29
	wire<1> p_neg__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:227.23-227.27
	wire<2> p_m__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:226.23-226.27
	wire<1> p_v__s4;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:207.23-207.29
	wire<12> p_rem__s3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:206.23-206.27
	wire<10> p_k__s3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:205.38-205.43
	wire<1> p_gz__s3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:205.31-205.36
	wire<1> p_gs__s3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:205.23-205.29
	wire<1> p_neg__s3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:204.23-204.27
	wire<2> p_m__s3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:203.23-203.27
	wire<1> p_v__s3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:198.16-198.27
	wire<38> p_exp__word__s3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:179.23-179.27
	wire<22> p_f__s2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:178.23-178.27
	wire<10> p_k__s2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:177.38-177.43
	wire<1> p_gz__s2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:177.31-177.36
	wire<1> p_gs__s2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:177.23-177.29
	wire<1> p_neg__s2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:176.23-176.27
	wire<2> p_m__s2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:175.23-175.27
	wire<1> p_v__s2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:137.23-137.27
	wire<32> p_z__s1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:136.38-136.43
	wire<1> p_gz__s1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:136.31-136.36
	wire<1> p_gs__s1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:136.23-136.29
	wire<1> p_neg__s1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:135.23-135.27
	wire<2> p_m__s1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:134.23-134.27
	wire<1> p_v__s1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:129.15-129.25
	wire<4> p_clear__pipe;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:62.16-62.31
	/*output*/ wire<1> p_ln__domain__error;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:61.16-61.21
	/*input*/ value<1> p_stall;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:60.31-60.38
	/*output*/ wire<34> p_lse__out;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:59.31-59.39
	/*output*/ wire<1> p_ln__valid;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:58.31-58.40
	/*input*/ value<34> p_ln__max__in;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:57.31-57.40
	/*input*/ value<36> p_ln__acc__in;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:56.31-56.39
	/*input*/ value<1> p_ln__start;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:53.31-53.38
	/*output*/ value<36> p_sum__acc;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:52.31-52.36
	/*output*/ wire<34> p_max__u;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:49.31-49.40
	/*output*/ wire<32> p_term__grad;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:48.24-48.34
	/*output*/ wire<1> p_out__op__neg;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:47.24-47.32
	/*output*/ wire<2> p_out__mode;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:46.24-46.33
	/*output*/ wire<1> p_out__valid;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:43.31-43.39
	/*input*/ value<32> p_ln__abs__g;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:42.31-42.38
	/*input*/ value<34> p_ref__lse;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:41.31-41.35
	/*input*/ value<32> p_w__in;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:40.31-40.35
	/*input*/ value<32> p_x__in;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:39.24-39.33
	/*input*/ value<1> p_clear__acc;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:38.24-38.30
	/*input*/ value<1> p_g__zero;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:37.24-37.30
	/*input*/ value<1> p_g__sign;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:36.24-36.30
	/*input*/ value<1> p_op__neg;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:35.24-35.28
	/*input*/ value<2> p_mode;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:34.24-34.32
	/*input*/ value<1> p_in__valid;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:31.24-31.27
	/*input*/ value<1> p_rst;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:30.24-30.27
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:105.25-105.25
	/*outline*/ value<5> p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_4_2e__24_result;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:105.25-105.25
	/*outline*/ value<5> p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_3_2e__24_result;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:344.17-344.24
	/*outline*/ value<24> p_ln__frac;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:343.17-343.24
	/*outline*/ value<25> p_ln__isum;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:320.17-320.23
	/*outline*/ value<32> p_norm__w;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:319.17-319.27
	/*outline*/ value<36> p_normalized;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317.16-317.19
	/*outline*/ value<6> p_p__w;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:316.10-316.19
	/*outline*/ value<1> p_high__bits;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:274.24-274.34
	/*outline*/ value<32> p_signed__out;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:269.17-269.28
	/*outline*/ value<32> p_exp__shifted;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:266.17-266.26
	/*outline*/ value<33> p_magnitude;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:265.17-265.24
	/*outline*/ value<34> p_rounded;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:264.17-264.25
	/*outline*/ value<34> p_base__q32;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:263.10-263.18
	/*outline*/ value<1> p_backward;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:260.17-260.27
	/*outline*/ value<25> p_mant__q1__23;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259.17-259.27
	/*outline*/ value<26> p_interp__sum;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:229.24-229.32
	/*outline*/ value<11> p_shift__s3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:173.24-173.30
	/*outline*/ value<32> p_t__comb;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:172.17-172.20
	/*outline*/ value<32> p_le3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:171.17-171.20
	/*outline*/ value<32> p_le2;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:170.17-170.20
	/*outline*/ value<32> p_le1;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:169.17-169.20
	/*outline*/ value<32> p_le0;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:127.24-127.33
	/*outline*/ value<32> p_bounded__z;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122.24-122.30
	/*outline*/ value<36> p_z__comb;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:121.24-121.30
	/*outline*/ value<34> p_u__comb;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:72.16-72.22
	memory<36> memory_p_ln__rom { 1024u };
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:71.16-71.24
	memory<38> memory_p_exp2__rom { 1024u };
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:70.16-70.21
	memory<32> memory_p_loge3 { 256u };
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:69.16-69.21
	memory<32> memory_p_loge2 { 256u };
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:68.16-68.21
	memory<32> memory_p_loge1 { 256u };
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:67.16-67.21
	memory<32> memory_p_loge0 { 256u };

	p_eml__fused__signed4__lane(interior) {}
	p_eml__fused__signed4__lane() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_acc__k.commit(observer)) changed = true;
		if (p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_ka.commit(observer)) changed = true;
		if (p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_k__in.commit(observer)) changed = true;
		if (p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e__24_result.commit(observer)) changed = true;
		if (p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e_r.commit(observer)) changed = true;
		if (p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e_s.commit(observer)) changed = true;
		if (p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e__24_result.commit(observer)) changed = true;
		if (p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e_r.commit(observer)) changed = true;
		if (p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e_s.commit(observer)) changed = true;
		if (p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e__24_result.commit(observer)) changed = true;
		if (p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e_r.commit(observer)) changed = true;
		if (p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e_s.commit(observer)) changed = true;
		if (p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e__24_result.commit(observer)) changed = true;
		if (p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e_r.commit(observer)) changed = true;
		if (p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e_s.commit(observer)) changed = true;
		if (p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e__24_result.commit(observer)) changed = true;
		if (p_ln__phi3.commit(observer)) changed = true;
		if (p_ln__plo3.commit(observer)) changed = true;
		if (p_ln__base3.commit(observer)) changed = true;
		if (p_ln__word2.commit(observer)) changed = true;
		if (p_ln__rem2.commit(observer)) changed = true;
		if (p_ln__exp3.commit(observer)) changed = true;
		if (p_ln__exp2.commit(observer)) changed = true;
		if (p_ln__max3.commit(observer)) changed = true;
		if (p_ln__max2.commit(observer)) changed = true;
		if (p_ln__max1.commit(observer)) changed = true;
		if (p_ln__norm1.commit(observer)) changed = true;
		if (p_ln__bad.commit(observer)) changed = true;
		if (p_ln__p1.commit(observer)) changed = true;
		if (p_ln__v3.commit(observer)) changed = true;
		if (p_ln__v2.commit(observer)) changed = true;
		if (p_ln__v1.commit(observer)) changed = true;
		if (p_sum__full.commit(observer)) changed = true;
		if (p_phi__s4.commit(observer)) changed = true;
		if (p_plo__s4.commit(observer)) changed = true;
		if (p_base__s4.commit(observer)) changed = true;
		if (p_saturate__s4.commit(observer)) changed = true;
		if (p_tiny__s4.commit(observer)) changed = true;
		if (p_round__s4.commit(observer)) changed = true;
		if (p_shift__s4.commit(observer)) changed = true;
		if (p_gz__s4.commit(observer)) changed = true;
		if (p_gs__s4.commit(observer)) changed = true;
		if (p_neg__s4.commit(observer)) changed = true;
		if (p_m__s4.commit(observer)) changed = true;
		if (p_v__s4.commit(observer)) changed = true;
		if (p_rem__s3.commit(observer)) changed = true;
		if (p_k__s3.commit(observer)) changed = true;
		if (p_gz__s3.commit(observer)) changed = true;
		if (p_gs__s3.commit(observer)) changed = true;
		if (p_neg__s3.commit(observer)) changed = true;
		if (p_m__s3.commit(observer)) changed = true;
		if (p_v__s3.commit(observer)) changed = true;
		if (p_exp__word__s3.commit(observer)) changed = true;
		if (p_f__s2.commit(observer)) changed = true;
		if (p_k__s2.commit(observer)) changed = true;
		if (p_gz__s2.commit(observer)) changed = true;
		if (p_gs__s2.commit(observer)) changed = true;
		if (p_neg__s2.commit(observer)) changed = true;
		if (p_m__s2.commit(observer)) changed = true;
		if (p_v__s2.commit(observer)) changed = true;
		if (p_z__s1.commit(observer)) changed = true;
		if (p_gz__s1.commit(observer)) changed = true;
		if (p_gs__s1.commit(observer)) changed = true;
		if (p_neg__s1.commit(observer)) changed = true;
		if (p_m__s1.commit(observer)) changed = true;
		if (p_v__s1.commit(observer)) changed = true;
		if (p_clear__pipe.commit(observer)) changed = true;
		if (p_ln__domain__error.commit(observer)) changed = true;
		if (p_lse__out.commit(observer)) changed = true;
		if (p_ln__valid.commit(observer)) changed = true;
		if (p_max__u.commit(observer)) changed = true;
		if (p_term__grad.commit(observer)) changed = true;
		if (p_out__op__neg.commit(observer)) changed = true;
		if (p_out__mode.commit(observer)) changed = true;
		if (p_out__valid.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&p_eml__fused__signed4__lane::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_eml__fused__signed4__lane

void p_eml__fused__signed4__lane::reset() {
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:80.9-80.78
	static const value<36> mem_init_1[1024] {
		value<36>{0x00000ffeu,0x0u}, value<36>{0x01ffcffau,0x0u}, value<36>{0x03ff0ff6u,0x0u}, value<36>{0x05fdcff2u,0x0u},
		value<36>{0x07fc0feeu,0x0u}, value<36>{0x09f9cfeau,0x0u}, value<36>{0x0bf72fe6u,0x0u}, value<36>{0x0df3efe2u,0x0u},
		value<36>{0x0ff02fdeu,0x0u}, value<36>{0x11ebefdau,0x0u}, value<36>{0x13e74fd6u,0x0u}, value<36>{0x15e20fd3u,0x0u},
		value<36>{0x17dc4fcfu,0x0u}, value<36>{0x19d62fcbu,0x0u}, value<36>{0x1bcf8fc7u,0x0u}, value<36>{0x1dc86fc3u,0x0u},
		value<36>{0x1fc0cfbfu,0x0u}, value<36>{0x21b8afbbu,0x0u}, value<36>{0x23b00fb7u,0x0u}, value<36>{0x25a6efb3u,0x0u},
		value<36>{0x279d6fb0u,0x0u}, value<36>{0x29934facu,0x0u}, value<36>{0x2b88cfa8u,0x0u}, value<36>{0x2d7dcfa4u,0x0u},
		value<36>{0x2f724fa0u,0x0u}, value<36>{0x31664f9cu,0x0u}, value<36>{0x3359ef99u,0x0u}, value<36>{0x354cef95u,0x0u},
		value<36>{0x373f8f91u,0x0u}, value<36>{0x3931af8du,0x0u}, value<36>{0x3b236f8au,0x0u}, value<36>{0x3d148f86u,0x0u},
		value<36>{0x3f054f82u,0x0u}, value<36>{0x40f58f7eu,0x0u}, value<36>{0x42e54f7au,0x0u}, value<36>{0x44d4af77u,0x0u},
		value<36>{0x46c36f73u,0x0u}, value<36>{0x48b1cf6fu,0x0u}, value<36>{0x4a9fcf6cu,0x0u}, value<36>{0x4c8d2f68u,0x0u},
		value<36>{0x4e7a2f64u,0x0u}, value<36>{0x5066af60u,0x0u}, value<36>{0x5252cf5du,0x0u}, value<36>{0x543e6f59u,0x0u},
		value<36>{0x56298f55u,0x0u}, value<36>{0x58142f52u,0x0u}, value<36>{0x59fe6f4eu,0x0u}, value<36>{0x5be82f4au,0x0u},
		value<36>{0x5dd16f47u,0x0u}, value<36>{0x5fba4f43u,0x0u}, value<36>{0x61a2af3fu,0x0u}, value<36>{0x638aaf3cu,0x0u},
		value<36>{0x65722f38u,0x0u}, value<36>{0x67592f35u,0x0u}, value<36>{0x693faf31u,0x0u}, value<36>{0x6b25cf2du,0x0u},
		value<36>{0x6d0b8f2au,0x0u}, value<36>{0x6ef0cf26u,0x0u}, value<36>{0x70d58f23u,0x0u}, value<36>{0x72b9ef1fu,0x0u},
		value<36>{0x749dcf1cu,0x0u}, value<36>{0x76812f18u,0x0u}, value<36>{0x78642f14u,0x0u}, value<36>{0x7a46af11u,0x0u},
		value<36>{0x7c28cf0du,0x0u}, value<36>{0x7e0a8f0au,0x0u}, value<36>{0x7febaf06u,0x0u}, value<36>{0x81cc8f03u,0x0u},
		value<36>{0x83acceffu,0x0u}, value<36>{0x858caefcu,0x0u}, value<36>{0x876c2ef8u,0x0u}, value<36>{0x894b2ef5u,0x0u},
		value<36>{0x8b29cef1u,0x0u}, value<36>{0x8d07eeeeu,0x0u}, value<36>{0x8ee5aeeau,0x0u}, value<36>{0x90c2eee7u,0x0u},
		value<36>{0x929fcee3u,0x0u}, value<36>{0x947c2ee0u,0x0u}, value<36>{0x96582edcu,0x0u}, value<36>{0x9833aed9u,0x0u},
		value<36>{0x9a0eced5u,0x0u}, value<36>{0x9be98ed2u,0x0u}, value<36>{0x9dc3cecfu,0x0u}, value<36>{0x9f9d8ecbu,0x0u},
		value<36>{0xa176eec8u,0x0u}, value<36>{0xa34feec4u,0x0u}, value<36>{0xa5288ec1u,0x0u}, value<36>{0xa7008ebeu,0x0u},
		value<36>{0xa8d84ebau,0x0u}, value<36>{0xaaaf8eb7u,0x0u}, value<36>{0xac866eb3u,0x0u}, value<36>{0xae5cceb0u,0x0u},
		value<36>{0xb032ceadu,0x0u}, value<36>{0xb2086ea9u,0x0u}, value<36>{0xb3dd8ea6u,0x0u}, value<36>{0xb5b24ea3u,0x0u},
		value<36>{0xb786ae9fu,0x0u}, value<36>{0xb95a8e9cu,0x0u}, value<36>{0xbb2e0e99u,0x0u}, value<36>{0xbd012e95u,0x0u},
		value<36>{0xbed3ce92u,0x0u}, value<36>{0xc0a60e8fu,0x0u}, value<36>{0xc277ce8bu,0x0u}, value<36>{0xc4494e88u,0x0u},
		value<36>{0xc61a4e85u,0x0u}, value<36>{0xc7eace81u,0x0u}, value<36>{0xc9bb0e7eu,0x0u}, value<36>{0xcb8ace7bu,0x0u},
		value<36>{0xcd5a2e78u,0x0u}, value<36>{0xcf290e74u,0x0u}, value<36>{0xd0f7ae71u,0x0u}, value<36>{0xd2c5ce6eu,0x0u},
		value<36>{0xd4938e6bu,0x0u}, value<36>{0xd660ce67u,0x0u}, value<36>{0xd82dae64u,0x0u}, value<36>{0xd9fa2e61u,0x0u},
		value<36>{0xdbc64e5eu,0x0u}, value<36>{0xdd920e5au,0x0u}, value<36>{0xdf5d4e57u,0x0u}, value<36>{0xe1282e54u,0x0u},
		value<36>{0xe2f2ae51u,0x0u}, value<36>{0xe4bcce4eu,0x0u}, value<36>{0xe6868e4au,0x0u}, value<36>{0xe84fce47u,0x0u},
		value<36>{0xea18ae44u,0x0u}, value<36>{0xebe12e41u,0x0u}, value<36>{0xeda94e3eu,0x0u}, value<36>{0xef710e3au,0x0u},
		value<36>{0xf1384e37u,0x0u}, value<36>{0xf2ff2e34u,0x0u}, value<36>{0xf4c5ce31u,0x0u}, value<36>{0xf68bee2eu,0x0u},
		value<36>{0xf8518e2bu,0x0u}, value<36>{0xfa16ee28u,0x0u}, value<36>{0xfbdbee24u,0x0u}, value<36>{0xfda06e21u,0x0u},
		value<36>{0xff648e1eu,0x0u}, value<36>{0x01286e1bu,0x1u}, value<36>{0x02ebce18u,0x1u}, value<36>{0x04aece15u,0x1u},
		value<36>{0x06716e12u,0x1u}, value<36>{0x0833ae0fu,0x1u}, value<36>{0x09f56e0cu,0x1u}, value<36>{0x0bb6ee09u,0x1u},
		value<36>{0x0d77ee05u,0x1u}, value<36>{0x0f38ae02u,0x1u}, value<36>{0x10f8edffu,0x1u}, value<36>{0x12b8edfcu,0x1u},
		value<36>{0x14786df9u,0x1u}, value<36>{0x16378df6u,0x1u}, value<36>{0x17f64df3u,0x1u}, value<36>{0x19b4cdf0u,0x1u},
		value<36>{0x1b72cdedu,0x1u}, value<36>{0x1d306deau,0x1u}, value<36>{0x1eedade7u,0x1u}, value<36>{0x20aa8de4u,0x1u},
		value<36>{0x22670de1u,0x1u}, value<36>{0x24232ddeu,0x1u}, value<36>{0x25deeddbu,0x1u}, value<36>{0x279a4dd8u,0x1u},
		value<36>{0x29554dd5u,0x1u}, value<36>{0x2b0fedd2u,0x1u}, value<36>{0x2cca2dcfu,0x1u}, value<36>{0x2e840dccu,0x1u},
		value<36>{0x303d8dc9u,0x1u}, value<36>{0x31f6adc6u,0x1u}, value<36>{0x33af6dc3u,0x1u}, value<36>{0x3567cdc0u,0x1u},
		value<36>{0x371fcdbdu,0x1u}, value<36>{0x38d76dbau,0x1u}, value<36>{0x3a8ecdb7u,0x1u}, value<36>{0x3c45adb4u,0x1u},
		value<36>{0x3dfc4db1u,0x1u}, value<36>{0x3fb26dafu,0x1u}, value<36>{0x41684dacu,0x1u}, value<36>{0x431dada9u,0x1u},
		value<36>{0x44d2cda6u,0x1u}, value<36>{0x46878da3u,0x1u}, value<36>{0x483beda0u,0x1u}, value<36>{0x49efed9du,0x1u},
		value<36>{0x4ba38d9au,0x1u}, value<36>{0x4d56cd97u,0x1u}, value<36>{0x4f09ad94u,0x1u}, value<36>{0x50bc4d92u,0x1u},
		value<36>{0x526e6d8fu,0x1u}, value<36>{0x54204d8cu,0x1u}, value<36>{0x55d1cd89u,0x1u}, value<36>{0x5782ed86u,0x1u},
		value<36>{0x5933ad83u,0x1u}, value<36>{0x5ae40d80u,0x1u}, value<36>{0x5c940d7eu,0x1u}, value<36>{0x5e43cd7bu,0x1u},
		value<36>{0x5ff30d78u,0x1u}, value<36>{0x61a20d75u,0x1u}, value<36>{0x6350ad72u,0x1u}, value<36>{0x64feed6fu,0x1u},
		value<36>{0x66aced6du,0x1u}, value<36>{0x685a6d6au,0x1u}, value<36>{0x6a07ad67u,0x1u}, value<36>{0x6bb48d64u,0x1u},
		value<36>{0x6d610d61u,0x1u}, value<36>{0x6f0d2d5fu,0x1u}, value<36>{0x70b90d5cu,0x1u}, value<36>{0x72648d59u,0x1u},
		value<36>{0x740fad56u,0x1u}, value<36>{0x75ba6d53u,0x1u}, value<36>{0x7764cd51u,0x1u}, value<36>{0x790eed4eu,0x1u},
		value<36>{0x7ab8ad4bu,0x1u}, value<36>{0x7c620d48u,0x1u}, value<36>{0x7e0b0d46u,0x1u}, value<36>{0x7fb3cd43u,0x1u},
		value<36>{0x815c0d40u,0x1u}, value<36>{0x83042d3du,0x1u}, value<36>{0x84abcd3bu,0x1u}, value<36>{0x86532d38u,0x1u},
		value<36>{0x87fa0d35u,0x1u}, value<36>{0x89a0cd32u,0x1u}, value<36>{0x8b470d30u,0x1u}, value<36>{0x8ced0d2du,0x1u},
		value<36>{0x8e92ad2au,0x1u}, value<36>{0x9037ed28u,0x1u}, value<36>{0x91dccd25u,0x1u}, value<36>{0x93816d22u,0x1u},
		value<36>{0x9525ad1fu,0x1u}, value<36>{0x96c9ad1du,0x1u}, value<36>{0x986d4d1au,0x1u}, value<36>{0x9a108d17u,0x1u},
		value<36>{0x9bb36d15u,0x1u}, value<36>{0x9d560d12u,0x1u}, value<36>{0x9ef84d0fu,0x1u}, value<36>{0xa09a2d0du,0x1u},
		value<36>{0xa23bcd0au,0x1u}, value<36>{0xa3dd0d07u,0x1u}, value<36>{0xa57e0d05u,0x1u}, value<36>{0xa71ead02u,0x1u},
		value<36>{0xa8beecffu,0x1u}, value<36>{0xaa5eccfdu,0x1u}, value<36>{0xabfe6cfau,0x1u}, value<36>{0xad9dacf8u,0x1u},
		value<36>{0xaf3cacf5u,0x1u}, value<36>{0xb0db4cf2u,0x1u}, value<36>{0xb2798cf0u,0x1u}, value<36>{0xb4178cedu,0x1u},
		value<36>{0xb5b52cebu,0x1u}, value<36>{0xb7526ce8u,0x1u}, value<36>{0xb8ef6ce5u,0x1u}, value<36>{0xba8c2ce3u,0x1u},
		value<36>{0xbc286ce0u,0x1u}, value<36>{0xbdc48cdeu,0x1u}, value<36>{0xbf602cdbu,0x1u}, value<36>{0xc0fb8cd8u,0x1u},
		value<36>{0xc2968cd6u,0x1u}, value<36>{0xc4314cd3u,0x1u}, value<36>{0xc5cbacd1u,0x1u}, value<36>{0xc765ccceu,0x1u},
		value<36>{0xc8ff8cccu,0x1u}, value<36>{0xca990cc9u,0x1u}, value<36>{0xcc322cc6u,0x1u}, value<36>{0xcdcaecc4u,0x1u},
		value<36>{0xcf636cc1u,0x1u}, value<36>{0xd0fb8cbfu,0x1u}, value<36>{0xd2936cbcu,0x1u}, value<36>{0xd42aecbau,0x1u},
		value<36>{0xd5c22cb7u,0x1u}, value<36>{0xd7590cb5u,0x1u}, value<36>{0xd8efacb2u,0x1u}, value<36>{0xda85ecb0u,0x1u},
		value<36>{0xdc1bccadu,0x1u}, value<36>{0xddb18cabu,0x1u}, value<36>{0xdf46cca8u,0x1u}, value<36>{0xe0dbcca6u,0x1u},
		value<36>{0xe2708ca3u,0x1u}, value<36>{0xe404eca1u,0x1u}, value<36>{0xe5990c9eu,0x1u}, value<36>{0xe72ccc9cu,0x1u},
		value<36>{0xe8c02c99u,0x1u}, value<36>{0xea534c97u,0x1u}, value<36>{0xebe62c94u,0x1u}, value<36>{0xed78ac92u,0x1u},
		value<36>{0xef0aec8fu,0x1u}, value<36>{0xf09ccc8du,0x1u}, value<36>{0xf22e6c8au,0x1u}, value<36>{0xf3bfac88u,0x1u},
		value<36>{0xf550ac85u,0x1u}, value<36>{0xf6e16c83u,0x1u}, value<36>{0xf871cc81u,0x1u}, value<36>{0xfa01cc7eu,0x1u},
		value<36>{0xfb918c7cu,0x1u}, value<36>{0xfd210c79u,0x1u}, value<36>{0xfeb02c77u,0x1u}, value<36>{0x003f0c74u,0x2u},
		value<36>{0x01cd8c72u,0x2u}, value<36>{0x035bcc70u,0x2u}, value<36>{0x04e9cc6du,0x2u}, value<36>{0x06776c6bu,0x2u},
		value<36>{0x0804cc68u,0x2u}, value<36>{0x0991cc66u,0x2u}, value<36>{0x0b1e8c63u,0x2u}, value<36>{0x0caaec61u,0x2u},
		value<36>{0x0e372c5fu,0x2u}, value<36>{0x0fc2ec5cu,0x2u}, value<36>{0x114e8c5au,0x2u}, value<36>{0x12d9ac58u,0x2u},
		value<36>{0x1464ac55u,0x2u}, value<36>{0x15ef4c53u,0x2u}, value<36>{0x1779ac50u,0x2u}, value<36>{0x1903ac4eu,0x2u},
		value<36>{0x1a8d6c4cu,0x2u}, value<36>{0x1c16ec49u,0x2u}, value<36>{0x1da02c47u,0x2u}, value<36>{0x1f28ec45u,0x2u},
		value<36>{0x20b18c42u,0x2u}, value<36>{0x2239cc40u,0x2u}, value<36>{0x23c1cc3eu,0x2u}, value<36>{0x25498c3bu,0x2u},
		value<36>{0x26d0ec39u,0x2u}, value<36>{0x28580c37u,0x2u}, value<36>{0x29deec34u,0x2u}, value<36>{0x2b656c32u,0x2u},
		value<36>{0x2cebac30u,0x2u}, value<36>{0x2e718c2du,0x2u}, value<36>{0x2ff74c2bu,0x2u}, value<36>{0x317cac29u,0x2u},
		value<36>{0x3301ac26u,0x2u}, value<36>{0x34868c24u,0x2u}, value<36>{0x360b0c22u,0x2u}, value<36>{0x378f2c1fu,0x2u},
		value<36>{0x39132c1du,0x2u}, value<36>{0x3a96cc1bu,0x2u}, value<36>{0x3c1a2c19u,0x2u}, value<36>{0x3d9d2c16u,0x2u},
		value<36>{0x3f200c14u,0x2u}, value<36>{0x40a28c12u,0x2u}, value<36>{0x4224ac0fu,0x2u}, value<36>{0x43a6ac0du,0x2u},
		value<36>{0x45284c0bu,0x2u}, value<36>{0x46a9ac09u,0x2u}, value<36>{0x482acc06u,0x2u}, value<36>{0x49ab8c04u,0x2u},
		value<36>{0x4b2c0c02u,0x2u}, value<36>{0x4cac4c00u,0x2u}, value<36>{0x4e2c4bfdu,0x2u}, value<36>{0x4fabebfbu,0x2u},
		value<36>{0x512b4bf9u,0x2u}, value<36>{0x52aa6bf7u,0x2u}, value<36>{0x54294bf4u,0x2u}, value<36>{0x55a7cbf2u,0x2u},
		value<36>{0x57260bf0u,0x2u}, value<36>{0x58a40beeu,0x2u}, value<36>{0x5a21cbecu,0x2u}, value<36>{0x5b9f4be9u,0x2u},
		value<36>{0x5d1c6be7u,0x2u}, value<36>{0x5e994be5u,0x2u}, value<36>{0x6015ebe3u,0x2u}, value<36>{0x61922be0u,0x2u},
		value<36>{0x630e4bdeu,0x2u}, value<36>{0x648a0bdcu,0x2u}, value<36>{0x66058bdau,0x2u}, value<36>{0x6780cbd8u,0x2u},
		value<36>{0x68fbcbd5u,0x2u}, value<36>{0x6a766bd3u,0x2u}, value<36>{0x6bf0cbd1u,0x2u}, value<36>{0x6d6b0bcfu,0x2u},
		value<36>{0x6ee4ebcdu,0x2u}, value<36>{0x705e6bcbu,0x2u}, value<36>{0x71d7cbc8u,0x2u}, value<36>{0x7350cbc6u,0x2u},
		value<36>{0x74c98bc4u,0x2u}, value<36>{0x76422bc2u,0x2u}, value<36>{0x77ba4bc0u,0x2u}, value<36>{0x79324bbeu,0x2u},
		value<36>{0x7aaa0bbbu,0x2u}, value<36>{0x7c216bb9u,0x2u}, value<36>{0x7d98abb7u,0x2u}, value<36>{0x7f0f8bb5u,0x2u},
		value<36>{0x80862bb3u,0x2u}, value<36>{0x81fc8bb1u,0x2u}, value<36>{0x83728bafu,0x2u}, value<36>{0x84e86bacu,0x2u},
		value<36>{0x865debaau,0x2u}, value<36>{0x87d34ba8u,0x2u}, value<36>{0x89484ba6u,0x2u}, value<36>{0x8abd0ba4u,0x2u},
		value<36>{0x8c318ba2u,0x2u}, value<36>{0x8da5cba0u,0x2u}, value<36>{0x8f19ab9eu,0x2u}, value<36>{0x908d6b9cu,0x2u},
		value<36>{0x9200eb99u,0x2u}, value<36>{0x93740b97u,0x2u}, value<36>{0x94e6eb95u,0x2u}, value<36>{0x9659ab93u,0x2u},
		value<36>{0x97cc0b91u,0x2u}, value<36>{0x993e2b8fu,0x2u}, value<36>{0x9ab00b8du,0x2u}, value<36>{0x9c21ab8bu,0x2u},
		value<36>{0x9d92eb89u,0x2u}, value<36>{0x9f040b87u,0x2u}, value<36>{0xa074eb85u,0x2u}, value<36>{0xa1e56b82u,0x2u},
		value<36>{0xa355cb80u,0x2u}, value<36>{0xa4c5cb7eu,0x2u}, value<36>{0xa6358b7cu,0x2u}, value<36>{0xa7a52b7au,0x2u},
		value<36>{0xa9146b78u,0x2u}, value<36>{0xaa836b76u,0x2u}, value<36>{0xabf22b74u,0x2u}, value<36>{0xad60ab72u,0x2u},
		value<36>{0xaeceeb70u,0x2u}, value<36>{0xb03ceb6eu,0x2u}, value<36>{0xb1aaab6cu,0x2u}, value<36>{0xb3182b6au,0x2u},
		value<36>{0xb4856b68u,0x2u}, value<36>{0xb5f26b66u,0x2u}, value<36>{0xb75f0b64u,0x2u}, value<36>{0xb8cb8b62u,0x2u},
		value<36>{0xba37cb60u,0x2u}, value<36>{0xbba3cb5eu,0x2u}, value<36>{0xbd0f6b5cu,0x2u}, value<36>{0xbe7aeb5au,0x2u},
		value<36>{0xbfe62b58u,0x2u}, value<36>{0xc1510b56u,0x2u}, value<36>{0xc2bbcb54u,0x2u}, value<36>{0xc4262b52u,0x2u},
		value<36>{0xc5906b50u,0x2u}, value<36>{0xc6fa6b4eu,0x2u}, value<36>{0xc8640b4cu,0x2u}, value<36>{0xc9cd8b4au,0x2u},
		value<36>{0xcb36cb48u,0x2u}, value<36>{0xcc9fab46u,0x2u}, value<36>{0xce086b44u,0x2u}, value<36>{0xcf70eb42u,0x2u},
		value<36>{0xd0d90b40u,0x2u}, value<36>{0xd2410b3eu,0x2u}, value<36>{0xd3a8cb3cu,0x2u}, value<36>{0xd5102b3au,0x2u},
		value<36>{0xd6776b38u,0x2u}, value<36>{0xd7de6b36u,0x2u}, value<36>{0xd9452b34u,0x2u}, value<36>{0xdaabab32u,0x2u},
		value<36>{0xdc11eb30u,0x2u}, value<36>{0xdd77eb2eu,0x2u}, value<36>{0xdeddab2cu,0x2u}, value<36>{0xe0432b2au,0x2u},
		value<36>{0xe1a86b28u,0x2u}, value<36>{0xe30d6b26u,0x2u}, value<36>{0xe4722b24u,0x2u}, value<36>{0xe5d6cb22u,0x2u},
		value<36>{0xe73b0b20u,0x2u}, value<36>{0xe89f2b1eu,0x2u}, value<36>{0xea02eb1du,0x2u}, value<36>{0xeb668b1bu,0x2u},
		value<36>{0xecc9cb19u,0x2u}, value<36>{0xee2ceb17u,0x2u}, value<36>{0xef8fcb15u,0x2u}, value<36>{0xf0f26b13u,0x2u},
		value<36>{0xf254ab11u,0x2u}, value<36>{0xf3b6eb0fu,0x2u}, value<36>{0xf518cb0du,0x2u}, value<36>{0xf67a6b0bu,0x2u},
		value<36>{0xf7dbcb09u,0x2u}, value<36>{0xf93d0b07u,0x2u}, value<36>{0xfa9deb06u,0x2u}, value<36>{0xfbfeab04u,0x2u},
		value<36>{0xfd5f0b02u,0x2u}, value<36>{0xfebf4b00u,0x2u}, value<36>{0x001f4afeu,0x3u}, value<36>{0x017f0afcu,0x3u},
		value<36>{0x02de8afau,0x3u}, value<36>{0x043dcaf8u,0x3u}, value<36>{0x059ceaf6u,0x3u}, value<36>{0x06fbaaf5u,0x3u},
		value<36>{0x085a4af3u,0x3u}, value<36>{0x09b8aaf1u,0x3u}, value<36>{0x0b16caefu,0x3u}, value<36>{0x0c74aaedu,0x3u},
		value<36>{0x0dd24aebu,0x3u}, value<36>{0x0f2faae9u,0x3u}, value<36>{0x108ccae8u,0x3u}, value<36>{0x11e9cae6u,0x3u},
		value<36>{0x13468ae4u,0x3u}, value<36>{0x14a2eae2u,0x3u}, value<36>{0x15ff2ae0u,0x3u}, value<36>{0x175b4adeu,0x3u},
		value<36>{0x18b70adcu,0x3u}, value<36>{0x1a128adbu,0x3u}, value<36>{0x1b6dead9u,0x3u}, value<36>{0x1cc90ad7u,0x3u},
		value<36>{0x1e23ead5u,0x3u}, value<36>{0x1f7e8ad3u,0x3u}, value<36>{0x20d8ead1u,0x3u}, value<36>{0x22330ad0u,0x3u},
		value<36>{0x238d0aceu,0x3u}, value<36>{0x24e6caccu,0x3u}, value<36>{0x26404acau,0x3u}, value<36>{0x27998ac8u,0x3u},
		value<36>{0x28f28ac7u,0x3u}, value<36>{0x2a4b6ac5u,0x3u}, value<36>{0x2ba3eac3u,0x3u}, value<36>{0x2cfc4ac1u,0x3u},
		value<36>{0x2e546abfu,0x3u}, value<36>{0x2fac6abdu,0x3u}, value<36>{0x31040abcu,0x3u}, value<36>{0x325b8abau,0x3u},
		value<36>{0x33b2cab8u,0x3u}, value<36>{0x3509cab6u,0x3u}, value<36>{0x36608ab4u,0x3u}, value<36>{0x37b70ab3u,0x3u},
		value<36>{0x390d6ab1u,0x3u}, value<36>{0x3a638aafu,0x3u}, value<36>{0x3bb96aadu,0x3u}, value<36>{0x3d0f0aacu,0x3u},
		value<36>{0x3e648aaau,0x3u}, value<36>{0x3fb9caa8u,0x3u}, value<36>{0x410ecaa6u,0x3u}, value<36>{0x42638aa4u,0x3u},
		value<36>{0x43b82aa3u,0x3u}, value<36>{0x450c6aa1u,0x3u}, value<36>{0x46608a9fu,0x3u}, value<36>{0x47b46a9du,0x3u},
		value<36>{0x49082a9cu,0x3u}, value<36>{0x4a5b8a9au,0x3u}, value<36>{0x4baeca98u,0x3u}, value<36>{0x4d01ca96u,0x3u},
		value<36>{0x4e54aa95u,0x3u}, value<36>{0x4fa72a93u,0x3u}, value<36>{0x50f98a91u,0x3u}, value<36>{0x524baa8fu,0x3u},
		value<36>{0x539daa8eu,0x3u}, value<36>{0x54ef4a8cu,0x3u}, value<36>{0x5640ca8au,0x3u}, value<36>{0x57920a88u,0x3u},
		value<36>{0x58e32a87u,0x3u}, value<36>{0x5a340a85u,0x3u}, value<36>{0x5b84aa83u,0x3u}, value<36>{0x5cd50a82u,0x3u},
		value<36>{0x5e252a80u,0x3u}, value<36>{0x5f752a7eu,0x3u}, value<36>{0x60c4ea7cu,0x3u}, value<36>{0x62148a7bu,0x3u},
		value<36>{0x6363ca79u,0x3u}, value<36>{0x64b2ea77u,0x3u}, value<36>{0x6601ca76u,0x3u}, value<36>{0x67508a74u,0x3u},
		value<36>{0x689f0a72u,0x3u}, value<36>{0x69ed4a70u,0x3u}, value<36>{0x6b3b4a6fu,0x3u}, value<36>{0x6c892a6du,0x3u},
		value<36>{0x6dd6ca6bu,0x3u}, value<36>{0x6f242a6au,0x3u}, value<36>{0x70716a68u,0x3u}, value<36>{0x71be4a66u,0x3u},
		value<36>{0x730b2a65u,0x3u}, value<36>{0x7457aa63u,0x3u}, value<36>{0x75a40a61u,0x3u}, value<36>{0x76f02a5fu,0x3u},
		value<36>{0x783c2a5eu,0x3u}, value<36>{0x7987ca5cu,0x3u}, value<36>{0x7ad36a5au,0x3u}, value<36>{0x7c1eaa59u,0x3u},
		value<36>{0x7d69ca57u,0x3u}, value<36>{0x7eb4aa55u,0x3u}, value<36>{0x7fff4a54u,0x3u}, value<36>{0x8149ca52u,0x3u},
		value<36>{0x82940a50u,0x3u}, value<36>{0x83de0a4fu,0x3u}, value<36>{0x8527ea4du,0x3u}, value<36>{0x86718a4bu,0x3u},
		value<36>{0x87bb0a4au,0x3u}, value<36>{0x89044a48u,0x3u}, value<36>{0x8a4d4a46u,0x3u}, value<36>{0x8b960a45u,0x3u},
		value<36>{0x8cdeaa43u,0x3u}, value<36>{0x8e270a42u,0x3u}, value<36>{0x8f6f4a40u,0x3u}, value<36>{0x90b74a3eu,0x3u},
		value<36>{0x91ff0a3du,0x3u}, value<36>{0x9346aa3bu,0x3u}, value<36>{0x948dea39u,0x3u}, value<36>{0x95d52a38u,0x3u},
		value<36>{0x971c2a36u,0x3u}, value<36>{0x9862ea34u,0x3u}, value<36>{0x99a96a33u,0x3u}, value<36>{0x9aefca31u,0x3u},
		value<36>{0x9c35ea30u,0x3u}, value<36>{0x9d7bea2eu,0x3u}, value<36>{0x9ec1aa2cu,0x3u}, value<36>{0xa0072a2bu,0x3u},
		value<36>{0xa14c8a29u,0x3u}, value<36>{0xa291aa28u,0x3u}, value<36>{0xa3d68a26u,0x3u}, value<36>{0xa51b4a24u,0x3u},
		value<36>{0xa65fea23u,0x3u}, value<36>{0xa7a42a21u,0x3u}, value<36>{0xa8e84a1fu,0x3u}, value<36>{0xaa2c4a1eu,0x3u},
		value<36>{0xab700a1cu,0x3u}, value<36>{0xacb38a1bu,0x3u}, value<36>{0xadf6ea19u,0x3u}, value<36>{0xaf3a0a17u,0x3u},
		value<36>{0xb07cea16u,0x3u}, value<36>{0xb1bfaa14u,0x3u}, value<36>{0xb3022a13u,0x3u}, value<36>{0xb4448a11u,0x3u},
		value<36>{0xb586aa10u,0x3u}, value<36>{0xb6c8aa0eu,0x3u}, value<36>{0xb80a6a0cu,0x3u}, value<36>{0xb94bea0bu,0x3u},
		value<36>{0xba8d4a09u,0x3u}, value<36>{0xbbce6a08u,0x3u}, value<36>{0xbd0f6a06u,0x3u}, value<36>{0xbe502a05u,0x3u},
		value<36>{0xbf90ca03u,0x3u}, value<36>{0xc0d12a01u,0x3u}, value<36>{0xc2114a00u,0x3u}, value<36>{0xc35149feu,0x3u},
		value<36>{0xc49109fdu,0x3u}, value<36>{0xc5d0a9fbu,0x3u}, value<36>{0xc71009fau,0x3u}, value<36>{0xc84f49f8u,0x3u},
		value<36>{0xc98e49f7u,0x3u}, value<36>{0xcacd09f5u,0x3u}, value<36>{0xcc0ba9f3u,0x3u}, value<36>{0xcd4a29f2u,0x3u},
		value<36>{0xce8849f0u,0x3u}, value<36>{0xcfc669efu,0x3u}, value<36>{0xd10449edu,0x3u}, value<36>{0xd241e9ecu,0x3u},
		value<36>{0xd37f49eau,0x3u}, value<36>{0xd4bca9e9u,0x3u}, value<36>{0xd5f9a9e7u,0x3u}, value<36>{0xd73689e6u,0x3u},
		value<36>{0xd87349e4u,0x3u}, value<36>{0xd9afc9e3u,0x3u}, value<36>{0xdaec09e1u,0x3u}, value<36>{0xdc2829dfu,0x3u},
		value<36>{0xdd6429deu,0x3u}, value<36>{0xde9fe9dcu,0x3u}, value<36>{0xdfdb69dbu,0x3u}, value<36>{0xe116c9d9u,0x3u},
		value<36>{0xe251e9d8u,0x3u}, value<36>{0xe38ce9d6u,0x3u}, value<36>{0xe4c7c9d5u,0x3u}, value<36>{0xe60269d3u,0x3u},
		value<36>{0xe73cc9d2u,0x3u}, value<36>{0xe87709d0u,0x3u}, value<36>{0xe9b109cfu,0x3u}, value<36>{0xeaeae9cdu,0x3u},
		value<36>{0xec2489ccu,0x3u}, value<36>{0xed5e09cau,0x3u}, value<36>{0xee9749c9u,0x3u}, value<36>{0xefd069c7u,0x3u},
		value<36>{0xf10949c6u,0x3u}, value<36>{0xf24209c4u,0x3u}, value<36>{0xf37a89c3u,0x3u}, value<36>{0xf4b2e9c1u,0x3u},
		value<36>{0xf5eb29c0u,0x3u}, value<36>{0xf72329beu,0x3u}, value<36>{0xf85ae9bdu,0x3u}, value<36>{0xf99289bbu,0x3u},
		value<36>{0xfac9e9bau,0x3u}, value<36>{0xfc0129b8u,0x3u}, value<36>{0xfd3849b7u,0x3u}, value<36>{0xfe6f29b6u,0x3u},
		value<36>{0xffa5c9b4u,0x3u}, value<36>{0x00dc49b3u,0x4u}, value<36>{0x0212a9b1u,0x4u}, value<36>{0x0348c9b0u,0x4u},
		value<36>{0x047ea9aeu,0x4u}, value<36>{0x05b489adu,0x4u}, value<36>{0x06ea09abu,0x4u}, value<36>{0x081f89aau,0x4u},
		value<36>{0x0954a9a8u,0x4u}, value<36>{0x0a89c9a7u,0x4u}, value<36>{0x0bbea9a5u,0x4u}, value<36>{0x0cf349a4u,0x4u},
		value<36>{0x0e27c9a3u,0x4u}, value<36>{0x0f5c09a1u,0x4u}, value<36>{0x109049a0u,0x4u}, value<36>{0x11c4299eu,0x4u},
		value<36>{0x12f7e99du,0x4u}, value<36>{0x142b899bu,0x4u}, value<36>{0x155ee99au,0x4u}, value<36>{0x16922998u,0x4u},
		value<36>{0x17c54997u,0x4u}, value<36>{0x18f82996u,0x4u}, value<36>{0x1a2ac994u,0x4u}, value<36>{0x1b5d4993u,0x4u},
		value<36>{0x1c8fa991u,0x4u}, value<36>{0x1dc1c990u,0x4u}, value<36>{0x1ef3c98eu,0x4u}, value<36>{0x2025898du,0x4u},
		value<36>{0x2157298cu,0x4u}, value<36>{0x2288a98au,0x4u}, value<36>{0x23b9e989u,0x4u}, value<36>{0x24eae987u,0x4u},
		value<36>{0x261be986u,0x4u}, value<36>{0x274ca984u,0x4u}, value<36>{0x287d2983u,0x4u}, value<36>{0x29ad8982u,0x4u},
		value<36>{0x2addc980u,0x4u}, value<36>{0x2c0dc97fu,0x4u}, value<36>{0x2d3da97du,0x4u}, value<36>{0x2e6d497cu,0x4u},
		value<36>{0x2f9cc97bu,0x4u}, value<36>{0x30cc0979u,0x4u}, value<36>{0x31fb4978u,0x4u}, value<36>{0x332a2976u,0x4u},
		value<36>{0x34590975u,0x4u}, value<36>{0x3587a974u,0x4u}, value<36>{0x36b60972u,0x4u}, value<36>{0x37e44971u,0x4u},
		value<36>{0x3912696fu,0x4u}, value<36>{0x3a40696eu,0x4u}, value<36>{0x3b6e096du,0x4u}, value<36>{0x3c9ba96bu,0x4u},
		value<36>{0x3dc9096au,0x4u}, value<36>{0x3ef64968u,0x4u}, value<36>{0x40236967u,0x4u}, value<36>{0x41504966u,0x4u},
		value<36>{0x427ce964u,0x4u}, value<36>{0x43a98963u,0x4u}, value<36>{0x44d5e962u,0x4u}, value<36>{0x46020960u,0x4u},
		value<36>{0x472e095fu,0x4u}, value<36>{0x4859e95du,0x4u}, value<36>{0x4985a95cu,0x4u}, value<36>{0x4ab1295bu,0x4u},
		value<36>{0x4bdc6959u,0x4u}, value<36>{0x4d07a958u,0x4u}, value<36>{0x4e32a957u,0x4u}, value<36>{0x4f5d6955u,0x4u},
		value<36>{0x50880954u,0x4u}, value<36>{0x51b28953u,0x4u}, value<36>{0x52dce951u,0x4u}, value<36>{0x54070950u,0x4u},
		value<36>{0x5531094eu,0x4u}, value<36>{0x565ac94du,0x4u}, value<36>{0x5784694cu,0x4u}, value<36>{0x58ade94au,0x4u},
		value<36>{0x59d72949u,0x4u}, value<36>{0x5b004948u,0x4u}, value<36>{0x5c294946u,0x4u}, value<36>{0x5d522945u,0x4u},
		value<36>{0x5e7ac944u,0x4u}, value<36>{0x5fa32942u,0x4u}, value<36>{0x60cb8941u,0x4u}, value<36>{0x61f3a940u,0x4u},
		value<36>{0x631b893eu,0x4u}, value<36>{0x6443693du,0x4u}, value<36>{0x656b093cu,0x4u}, value<36>{0x6692693au,0x4u},
		value<36>{0x67b9a939u,0x4u}, value<36>{0x68e0c938u,0x4u}, value<36>{0x6a07c936u,0x4u}, value<36>{0x6b2e8935u,0x4u},
		value<36>{0x6c554934u,0x4u}, value<36>{0x6d7ba932u,0x4u}, value<36>{0x6ea20931u,0x4u}, value<36>{0x6fc82930u,0x4u},
		value<36>{0x70ee092eu,0x4u}, value<36>{0x7213e92du,0x4u}, value<36>{0x7339892cu,0x4u}, value<36>{0x745f092au,0x4u},
		value<36>{0x75844929u,0x4u}, value<36>{0x76a96928u,0x4u}, value<36>{0x77ce6927u,0x4u}, value<36>{0x78f34925u,0x4u},
		value<36>{0x7a17e924u,0x4u}, value<36>{0x7b3c6923u,0x4u}, value<36>{0x7c60a921u,0x4u}, value<36>{0x7d84e920u,0x4u},
		value<36>{0x7ea8e91fu,0x4u}, value<36>{0x7fcca91du,0x4u}, value<36>{0x80f0691cu,0x4u}, value<36>{0x8213e91bu,0x4u},
		value<36>{0x8337491au,0x4u}, value<36>{0x845a6918u,0x4u}, value<36>{0x857d6917u,0x4u}, value<36>{0x86a04916u,0x4u},
		value<36>{0x87c30914u,0x4u}, value<36>{0x88e58913u,0x4u}, value<36>{0x8a07e912u,0x4u}, value<36>{0x8b2a2911u,0x4u},
		value<36>{0x8c4c490fu,0x4u}, value<36>{0x8d6e290eu,0x4u}, value<36>{0x8e8fe90du,0x4u}, value<36>{0x8fb1890bu,0x4u},
		value<36>{0x90d2e90au,0x4u}, value<36>{0x91f42909u,0x4u}, value<36>{0x93154908u,0x4u}, value<36>{0x94362906u,0x4u},
		value<36>{0x95570905u,0x4u}, value<36>{0x9677a904u,0x4u}, value<36>{0x97980902u,0x4u}, value<36>{0x98b86901u,0x4u},
		value<36>{0x99d88900u,0x4u}, value<36>{0x9af888ffu,0x4u}, value<36>{0x9c1868fdu,0x4u}, value<36>{0x9d3808fcu,0x4u},
		value<36>{0x9e5788fbu,0x4u}, value<36>{0x9f76e8fau,0x4u}, value<36>{0xa09628f8u,0x4u}, value<36>{0xa1b528f7u,0x4u},
		value<36>{0xa2d408f6u,0x4u}, value<36>{0xa3f2c8f5u,0x4u}, value<36>{0xa51168f3u,0x4u}, value<36>{0xa62fc8f2u,0x4u},
		value<36>{0xa74e08f1u,0x4u}, value<36>{0xa86c28f0u,0x4u}, value<36>{0xa98a28eeu,0x4u}, value<36>{0xaaa7e8edu,0x4u},
		value<36>{0xabc588ecu,0x4u}, value<36>{0xace308ebu,0x4u}, value<36>{0xae0048e9u,0x4u}, value<36>{0xaf1d88e8u,0x4u},
		value<36>{0xb03a88e7u,0x4u}, value<36>{0xb15768e6u,0x4u}, value<36>{0xb27408e4u,0x4u}, value<36>{0xb390a8e3u,0x4u},
		value<36>{0xb4ad08e2u,0x4u}, value<36>{0xb5c948e1u,0x4u}, value<36>{0xb6e568dfu,0x4u}, value<36>{0xb80148deu,0x4u},
		value<36>{0xb91d28ddu,0x4u}, value<36>{0xba38c8dcu,0x4u}, value<36>{0xbb5428dbu,0x4u}, value<36>{0xbc6f88d9u,0x4u},
		value<36>{0xbd8aa8d8u,0x4u}, value<36>{0xbea5a8d7u,0x4u}, value<36>{0xbfc088d6u,0x4u}, value<36>{0xc0db48d4u,0x4u},
		value<36>{0xc1f5c8d3u,0x4u}, value<36>{0xc31048d2u,0x4u}, value<36>{0xc42a88d1u,0x4u}, value<36>{0xc544a8d0u,0x4u},
		value<36>{0xc65e88ceu,0x4u}, value<36>{0xc77868cdu,0x4u}, value<36>{0xc89208ccu,0x4u}, value<36>{0xc9ab88cbu,0x4u},
		value<36>{0xcac4e8cau,0x4u}, value<36>{0xcbde08c8u,0x4u}, value<36>{0xccf708c7u,0x4u}, value<36>{0xce1008c6u,0x4u},
		value<36>{0xcf28c8c5u,0x4u}, value<36>{0xd04148c4u,0x4u}, value<36>{0xd159c8c2u,0x4u}, value<36>{0xd27208c1u,0x4u},
		value<36>{0xd38a28c0u,0x4u}, value<36>{0xd4a228bfu,0x4u}, value<36>{0xd5ba08beu,0x4u}, value<36>{0xd6d1c8bcu,0x4u},
		value<36>{0xd7e948bbu,0x4u}, value<36>{0xd900a8bau,0x4u}, value<36>{0xda17e8b9u,0x4u}, value<36>{0xdb2f08b8u,0x4u},
		value<36>{0xdc45e8b6u,0x4u}, value<36>{0xdd5cc8b5u,0x4u}, value<36>{0xde7368b4u,0x4u}, value<36>{0xdf89e8b3u,0x4u},
		value<36>{0xe0a048b2u,0x4u}, value<36>{0xe1b688b1u,0x4u}, value<36>{0xe2cc88afu,0x4u}, value<36>{0xe3e288aeu,0x4u},
		value<36>{0xe4f848adu,0x4u}, value<36>{0xe60de8acu,0x4u}, value<36>{0xe72348abu,0x4u}, value<36>{0xe838a8a9u,0x4u},
		value<36>{0xe94de8a8u,0x4u}, value<36>{0xea62e8a7u,0x4u}, value<36>{0xeb77c8a6u,0x4u}, value<36>{0xec8c88a5u,0x4u},
		value<36>{0xeda128a4u,0x4u}, value<36>{0xeeb588a2u,0x4u}, value<36>{0xefc9e8a1u,0x4u}, value<36>{0xf0de08a0u,0x4u},
		value<36>{0xf1f2089fu,0x4u}, value<36>{0xf305e89eu,0x4u}, value<36>{0xf419a89du,0x4u}, value<36>{0xf52d289bu,0x4u},
		value<36>{0xf640a89au,0x4u}, value<36>{0xf753e899u,0x4u}, value<36>{0xf8670898u,0x4u}, value<36>{0xf97a0897u,0x4u},
		value<36>{0xfa8ce896u,0x4u}, value<36>{0xfb9fa895u,0x4u}, value<36>{0xfcb22893u,0x4u}, value<36>{0xfdc4a892u,0x4u},
		value<36>{0xfed6e891u,0x4u}, value<36>{0xffe90890u,0x4u}, value<36>{0x00fb088fu,0x5u}, value<36>{0x020ce88eu,0x5u},
		value<36>{0x031ea88du,0x5u}, value<36>{0x0430288bu,0x5u}, value<36>{0x0541a88au,0x5u}, value<36>{0x0652e889u,0x5u},
		value<36>{0x07640888u,0x5u}, value<36>{0x08750887u,0x5u}, value<36>{0x0985e886u,0x5u}, value<36>{0x0a968885u,0x5u},
		value<36>{0x0ba72883u,0x5u}, value<36>{0x0cb78882u,0x5u}, value<36>{0x0dc7e881u,0x5u}, value<36>{0x0ed80880u,0x5u},
		value<36>{0x0fe8087fu,0x5u}, value<36>{0x10f7e87eu,0x5u}, value<36>{0x1207a87du,0x5u}, value<36>{0x1317287cu,0x5u},
		value<36>{0x1426a87au,0x5u}, value<36>{0x1535e879u,0x5u}, value<36>{0x16450878u,0x5u}, value<36>{0x17542877u,0x5u},
		value<36>{0x18630876u,0x5u}, value<36>{0x1971c875u,0x5u}, value<36>{0x1a804874u,0x5u}, value<36>{0x1b8ec873u,0x5u},
		value<36>{0x1c9d2871u,0x5u}, value<36>{0x1dab4870u,0x5u}, value<36>{0x1eb9486fu,0x5u}, value<36>{0x1fc7486eu,0x5u},
		value<36>{0x20d5086du,0x5u}, value<36>{0x21e2a86cu,0x5u}, value<36>{0x22f0286bu,0x5u}, value<36>{0x23fd686au,0x5u},
		value<36>{0x250aa869u,0x5u}, value<36>{0x2617c867u,0x5u}, value<36>{0x2724a866u,0x5u}, value<36>{0x28318865u,0x5u},
		value<36>{0x293e2864u,0x5u}, value<36>{0x2a4aa863u,0x5u}, value<36>{0x2b570862u,0x5u}, value<36>{0x2c634861u,0x5u},
		value<36>{0x2d6f6860u,0x5u}, value<36>{0x2e7b685fu,0x5u}, value<36>{0x2f87285eu,0x5u}, value<36>{0x3092e85cu,0x5u},
		value<36>{0x319e685bu,0x5u}, value<36>{0x32a9e85au,0x5u}, value<36>{0x33b52859u,0x5u}, value<36>{0x34c04858u,0x5u},
		value<36>{0x35cb6857u,0x5u}, value<36>{0x36d64856u,0x5u}, value<36>{0x37e10855u,0x5u}, value<36>{0x38eb8854u,0x5u},
		value<36>{0x39f60853u,0x5u}, value<36>{0x3b006852u,0x5u}, value<36>{0x3c0aa851u,0x5u}, value<36>{0x3d14a84fu,0x5u},
		value<36>{0x3e1ea84eu,0x5u}, value<36>{0x3f28684du,0x5u}, value<36>{0x4032084cu,0x5u}, value<36>{0x413ba84bu,0x5u},
		value<36>{0x4245084au,0x5u}, value<36>{0x434e4849u,0x5u}, value<36>{0x44576848u,0x5u}, value<36>{0x45606847u,0x5u},
		value<36>{0x46694846u,0x5u}, value<36>{0x4771e845u,0x5u}, value<36>{0x487a8844u,0x5u}, value<36>{0x49830843u,0x5u},
		value<36>{0x4a8b4842u,0x5u}, value<36>{0x4b938840u,0x5u}, value<36>{0x4c9b883fu,0x5u}, value<36>{0x4da3883eu,0x5u},
		value<36>{0x4eab483du,0x5u}, value<36>{0x4fb2e83cu,0x5u}, value<36>{0x50ba883bu,0x5u}, value<36>{0x51c1e83au,0x5u},
		value<36>{0x52c92839u,0x5u}, value<36>{0x53d04838u,0x5u}, value<36>{0x54d74837u,0x5u}, value<36>{0x55de2836u,0x5u},
		value<36>{0x56e4e835u,0x5u}, value<36>{0x57eb8834u,0x5u}, value<36>{0x58f1e833u,0x5u}, value<36>{0x59f84832u,0x5u},
		value<36>{0x5afe8831u,0x5u}, value<36>{0x5c048830u,0x5u}, value<36>{0x5d0a882fu,0x5u}, value<36>{0x5e10482du,0x5u},
		value<36>{0x5f16082cu,0x5u}, value<36>{0x601b882bu,0x5u}, value<36>{0x6121082au,0x5u}, value<36>{0x62264829u,0x5u},
		value<36>{0x632b6828u,0x5u}, value<36>{0x64308827u,0x5u}, value<36>{0x65356826u,0x5u}, value<36>{0x663a2825u,0x5u},
		value<36>{0x673ec824u,0x5u}, value<36>{0x68434823u,0x5u}, value<36>{0x6947c822u,0x5u}, value<36>{0x6a4c0821u,0x5u},
		value<36>{0x6b502820u,0x5u}, value<36>{0x6c54281fu,0x5u}, value<36>{0x6d58081eu,0x5u}, value<36>{0x6e5bc81du,0x5u},
		value<36>{0x6f5f481cu,0x5u}, value<36>{0x7062c81bu,0x5u}, value<36>{0x7166281au,0x5u}, value<36>{0x72696819u,0x5u},
		value<36>{0x736c8818u,0x5u}, value<36>{0x746f8817u,0x5u}, value<36>{0x75724816u,0x5u}, value<36>{0x76750815u,0x5u},
		value<36>{0x7777a814u,0x5u}, value<36>{0x787a0813u,0x5u}, value<36>{0x797c6812u,0x5u}, value<36>{0x7a7ea811u,0x5u},
		value<36>{0x7b80a810u,0x5u}, value<36>{0x7c82a80fu,0x5u}, value<36>{0x7d84880eu,0x5u}, value<36>{0x7e86280du,0x5u},
		value<36>{0x7f87c80cu,0x5u}, value<36>{0x8089280bu,0x5u}, value<36>{0x818a880au,0x5u}, value<36>{0x828ba809u,0x5u},
		value<36>{0x838cc808u,0x5u}, value<36>{0x848da807u,0x5u}, value<36>{0x858e8806u,0x5u}, value<36>{0x868f4805u,0x5u},
		value<36>{0x878fc804u,0x5u}, value<36>{0x88904803u,0x5u}, value<36>{0x89908802u,0x5u}, value<36>{0x8a90c801u,0x5u},
	};
	std::copy(std::begin(mem_init_1), std::end(mem_init_1), &memory_p_ln__rom.data[0]);
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:79.9-79.79
	static const value<38> mem_init_2[1024] {
		value<38>{0x00001630u,0x20u}, value<38>{0x058c1634u,0x20u}, value<38>{0x0b191638u,0x20u}, value<38>{0x10a7163cu,0x20u},
		value<38>{0x16361640u,0x20u}, value<38>{0x1bc5d643u,0x20u}, value<38>{0x2156d647u,0x20u}, value<38>{0x26e8964bu,0x20u},
		value<38>{0x2c7b564fu,0x20u}, value<38>{0x320f1653u,0x20u}, value<38>{0x37a3d657u,0x20u}, value<38>{0x3d39965bu,0x20u},
		value<38>{0x42d0165fu,0x20u}, value<38>{0x4867d662u,0x20u}, value<38>{0x4e005666u,0x20u}, value<38>{0x539a166au,0x20u},
		value<38>{0x5934966eu,0x20u}, value<38>{0x5ed01672u,0x20u}, value<38>{0x646c9676u,0x20u}, value<38>{0x6a09d67au,0x20u},
		value<38>{0x6fa8567eu,0x20u}, value<38>{0x7547d682u,0x20u}, value<38>{0x7ae81685u,0x20u}, value<38>{0x80899689u,0x20u},
		value<38>{0x862bd68du,0x20u}, value<38>{0x8bcf1691u,0x20u}, value<38>{0x91735695u,0x20u}, value<38>{0x97189699u,0x20u},
		value<38>{0x9cbed69du,0x20u}, value<38>{0xa26616a1u,0x20u}, value<38>{0xa80e56a5u,0x20u}, value<38>{0xadb796a9u,0x20u},
		value<38>{0xb36196adu,0x20u}, value<38>{0xb90cd6b0u,0x20u}, value<38>{0xbeb8d6b4u,0x20u}, value<38>{0xc46616b8u,0x20u},
		value<38>{0xca1416bcu,0x20u}, value<38>{0xcfc316c0u,0x20u}, value<38>{0xd57356c4u,0x20u}, value<38>{0xdb2456c8u,0x20u},
		value<38>{0xe0d656ccu,0x20u}, value<38>{0xe68956d0u,0x20u}, value<38>{0xec3d56d4u,0x20u}, value<38>{0xf1f256d8u,0x20u},
		value<38>{0xf7a856dcu,0x20u}, value<38>{0xfd5f56e0u,0x20u}, value<38>{0x031756e4u,0x21u}, value<38>{0x08d056e8u,0x21u},
		value<38>{0x0e8a56ecu,0x21u}, value<38>{0x144516f0u,0x21u}, value<38>{0x1a0116f4u,0x21u}, value<38>{0x1fbe16f8u,0x21u},
		value<38>{0x257bd6fcu,0x21u}, value<38>{0x2b3ad700u,0x21u}, value<38>{0x30fad704u,0x21u}, value<38>{0x36bb9708u,0x21u},
		value<38>{0x3c7d970cu,0x21u}, value<38>{0x42409710u,0x21u}, value<38>{0x48045714u,0x21u}, value<38>{0x4dc95718u,0x21u},
		value<38>{0x538f571cu,0x21u}, value<38>{0x59561720u,0x21u}, value<38>{0x5f1e1724u,0x21u}, value<38>{0x64e71728u,0x21u},
		value<38>{0x6ab0d72cu,0x21u}, value<38>{0x707bd730u,0x21u}, value<38>{0x7647d734u,0x21u}, value<38>{0x7c149738u,0x21u},
		value<38>{0x81e2973cu,0x21u}, value<38>{0x87b19740u,0x21u}, value<38>{0x8d815744u,0x21u}, value<38>{0x93525748u,0x21u},
		value<38>{0x9924574cu,0x21u}, value<38>{0x9ef75750u,0x21u}, value<38>{0xa4cb5754u,0x21u}, value<38>{0xaaa05758u,0x21u},
		value<38>{0xb076575cu,0x21u}, value<38>{0xb64d5760u,0x21u}, value<38>{0xbc255764u,0x21u}, value<38>{0xc1fe5768u,0x21u},
		value<38>{0xc7d8576cu,0x21u}, value<38>{0xcdb39770u,0x21u}, value<38>{0xd38f9774u,0x21u}, value<38>{0xd96c9778u,0x21u},
		value<38>{0xdf4ad77du,0x21u}, value<38>{0xe529d781u,0x21u}, value<38>{0xeb0a1785u,0x21u}, value<38>{0xf0eb5789u,0x21u},
		value<38>{0xf6cd578du,0x21u}, value<38>{0xfcb09791u,0x21u}, value<38>{0x0294d795u,0x22u}, value<38>{0x087a1799u,0x22u},
		value<38>{0x0e60579du,0x22u}, value<38>{0x144797a1u,0x22u}, value<38>{0x1a2fd7a5u,0x22u}, value<38>{0x201957a9u,0x22u},
		value<38>{0x260397aeu,0x22u}, value<38>{0x2bef17b2u,0x22u}, value<38>{0x31db57b6u,0x22u}, value<38>{0x37c8d7bau,0x22u},
		value<38>{0x3db757beu,0x22u}, value<38>{0x43a6d7c2u,0x22u}, value<38>{0x499757c6u,0x22u}, value<38>{0x4f88d7cau,0x22u},
		value<38>{0x557b97ceu,0x22u}, value<38>{0x5b6f17d3u,0x22u}, value<38>{0x6163d7d7u,0x22u}, value<38>{0x675997dbu,0x22u},
		value<38>{0x6d5017dfu,0x22u}, value<38>{0x7347d7e3u,0x22u}, value<38>{0x7940d7e7u,0x22u}, value<38>{0x7f3a97ebu,0x22u},
		value<38>{0x853557f0u,0x22u}, value<38>{0x8b3157f4u,0x22u}, value<38>{0x912e17f8u,0x22u}, value<38>{0x972c17fcu,0x22u},
		value<38>{0x9d2b1800u,0x22u}, value<38>{0xa32b5804u,0x22u}, value<38>{0xa92c5808u,0x22u}, value<38>{0xaf2e580du,0x22u},
		value<38>{0xb5319811u,0x22u}, value<38>{0xbb35d815u,0x22u}, value<38>{0xc13b1819u,0x22u}, value<38>{0xc741581du,0x22u},
		value<38>{0xcd489822u,0x22u}, value<38>{0xd3511826u,0x22u}, value<38>{0xd95a982au,0x22u}, value<38>{0xdf65182eu,0x22u},
		value<38>{0xe5709832u,0x22u}, value<38>{0xeb7d1836u,0x22u}, value<38>{0xf18a983bu,0x22u}, value<38>{0xf799583fu,0x22u},
		value<38>{0xfda91843u,0x22u}, value<38>{0x03b9d847u,0x23u}, value<38>{0x09cb984bu,0x23u}, value<38>{0x0fde9850u,0x23u},
		value<38>{0x15f29854u,0x23u}, value<38>{0x1c075858u,0x23u}, value<38>{0x221d985cu,0x23u}, value<38>{0x28349861u,0x23u},
		value<38>{0x2e4c9865u,0x23u}, value<38>{0x3465d869u,0x23u}, value<38>{0x3a80186du,0x23u}, value<38>{0x409b9871u,0x23u},
		value<38>{0x46b7d876u,0x23u}, value<38>{0x4cd5587au,0x23u}, value<38>{0x52f3d87eu,0x23u}, value<38>{0x59135882u,0x23u},
		value<38>{0x5f33d887u,0x23u}, value<38>{0x6555988bu,0x23u}, value<38>{0x6b78588fu,0x23u}, value<38>{0x719c1893u,0x23u},
		value<38>{0x77c11898u,0x23u}, value<38>{0x7de7189cu,0x23u}, value<38>{0x840e18a0u,0x23u}, value<38>{0x8a3618a5u,0x23u},
		value<38>{0x905f18a9u,0x23u}, value<38>{0x968958adu,0x23u}, value<38>{0x9cb498b1u,0x23u}, value<38>{0xa2e118b6u,0x23u},
		value<38>{0xa90e58bau,0x23u}, value<38>{0xaf3cd8beu,0x23u}, value<38>{0xb56c58c2u,0x23u}, value<38>{0xbb9d18c7u,0x23u},
		value<38>{0xc1ced8cbu,0x23u}, value<38>{0xc80198cfu,0x23u}, value<38>{0xce3558d4u,0x23u}, value<38>{0xd46a58d8u,0x23u},
		value<38>{0xdaa058dcu,0x23u}, value<38>{0xe0d758e1u,0x23u}, value<38>{0xe70f98e5u,0x23u}, value<38>{0xed48d8e9u,0x23u},
		value<38>{0xf38318eeu,0x23u}, value<38>{0xf9be58f2u,0x23u}, value<38>{0xfffad8f6u,0x23u}, value<38>{0x063858fbu,0x24u},
		value<38>{0x0c7718ffu,0x24u}, value<38>{0x12b6d903u,0x24u}, value<38>{0x18f79908u,0x24u}, value<38>{0x1f39990cu,0x24u},
		value<38>{0x257c5910u,0x24u}, value<38>{0x2bc09915u,0x24u}, value<38>{0x32059919u,0x24u}, value<38>{0x384bd91du,0x24u},
		value<38>{0x3e931922u,0x24u}, value<38>{0x44db9926u,0x24u}, value<38>{0x4b25192au,0x24u}, value<38>{0x516f992fu,0x24u},
		value<38>{0x57bb5933u,0x24u}, value<38>{0x5e081937u,0x24u}, value<38>{0x6455d93cu,0x24u}, value<38>{0x6aa4d940u,0x24u},
		value<38>{0x70f4d945u,0x24u}, value<38>{0x77461949u,0x24u}, value<38>{0x7d98594du,0x24u}, value<38>{0x83eb9952u,0x24u},
		value<38>{0x8a401956u,0x24u}, value<38>{0x9095995au,0x24u}, value<38>{0x96ec195fu,0x24u}, value<38>{0x9d43d963u,0x24u},
		value<38>{0xa39c9968u,0x24u}, value<38>{0xa9f6996cu,0x24u}, value<38>{0xb0519970u,0x24u}, value<38>{0xb6ad9975u,0x24u},
		value<38>{0xbd0ad979u,0x24u}, value<38>{0xc369597eu,0x24u}, value<38>{0xc9c89982u,0x24u}, value<38>{0xd0291987u,0x24u},
		value<38>{0xd68ad98bu,0x24u}, value<38>{0xdced998fu,0x24u}, value<38>{0xe3515994u,0x24u}, value<38>{0xe9b65998u,0x24u},
		value<38>{0xf01c599du,0x24u}, value<38>{0xf68399a1u,0x24u}, value<38>{0xfcebd9a6u,0x24u}, value<38>{0x035559aau,0x25u},
		value<38>{0x09bfd9aeu,0x25u}, value<38>{0x102b59b3u,0x25u}, value<38>{0x169819b7u,0x25u}, value<38>{0x1d0619bcu,0x25u},
		value<38>{0x2374d9c0u,0x25u}, value<38>{0x29e519c5u,0x25u}, value<38>{0x305619c9u,0x25u}, value<38>{0x36c899ceu,0x25u},
		value<38>{0x3d3bd9d2u,0x25u}, value<38>{0x43b099d7u,0x25u}, value<38>{0x4a2619dbu,0x25u}, value<38>{0x509cd9e0u,0x25u},
		value<38>{0x5714d9e4u,0x25u}, value<38>{0x5d8dd9e9u,0x25u}, value<38>{0x640819edu,0x25u}, value<38>{0x6a8359f2u,0x25u},
		value<38>{0x70ff99f6u,0x25u}, value<38>{0x777d19fbu,0x25u}, value<38>{0x7dfbd9ffu,0x25u}, value<38>{0x847b9a04u,0x25u},
		value<38>{0x8afc9a08u,0x25u}, value<38>{0x917e9a0du,0x25u}, value<38>{0x98019a11u,0x25u}, value<38>{0x9e85da16u,0x25u},
		value<38>{0xa50b5a1au,0x25u}, value<38>{0xab91da1fu,0x25u}, value<38>{0xb2199a23u,0x25u}, value<38>{0xb8a25a28u,0x25u},
		value<38>{0xbf2c5a2cu,0x25u}, value<38>{0xc5b75a31u,0x25u}, value<38>{0xcc439a35u,0x25u}, value<38>{0xd2d0da3au,0x25u},
		value<38>{0xd95f5a3eu,0x25u}, value<38>{0xdfeeda43u,0x25u}, value<38>{0xe67f9a48u,0x25u}, value<38>{0xed119a4cu,0x25u},
		value<38>{0xf3a49a51u,0x25u}, value<38>{0xfa38da55u,0x25u}, value<38>{0x00ce1a5au,0x26u}, value<38>{0x07649a5eu,0x26u},
		value<38>{0x0dfc1a63u,0x26u}, value<38>{0x1494da67u,0x26u}, value<38>{0x1b2e9a6cu,0x26u}, value<38>{0x21c9da71u,0x26u},
		value<38>{0x2865da75u,0x26u}, value<38>{0x2f031a7au,0x26u}, value<38>{0x35a19a7eu,0x26u}, value<38>{0x3c415a83u,0x26u},
		value<38>{0x42e21a88u,0x26u}, value<38>{0x4983da8cu,0x26u}, value<38>{0x5026da91u,0x26u}, value<38>{0x56cb1a95u,0x26u},
		value<38>{0x5d709a9au,0x26u}, value<38>{0x64171a9fu,0x26u}, value<38>{0x6abe9aa3u,0x26u}, value<38>{0x71675aa8u,0x26u},
		value<38>{0x78115aacu,0x26u}, value<38>{0x7ebc9ab1u,0x26u}, value<38>{0x8568dab6u,0x26u}, value<38>{0x8c165abau,0x26u},
		value<38>{0x92c4dabfu,0x26u}, value<38>{0x99749ac4u,0x26u}, value<38>{0xa0259ac8u,0x26u}, value<38>{0xa6d79acdu,0x26u},
		value<38>{0xad8adad2u,0x26u}, value<38>{0xb43f1ad6u,0x26u}, value<38>{0xbaf49adbu,0x26u}, value<38>{0xc1ab5ae0u,0x26u},
		value<38>{0xc8635ae4u,0x26u}, value<38>{0xcf1c5ae9u,0x26u}, value<38>{0xd5d69aedu,0x26u}, value<38>{0xdc91daf2u,0x26u},
		value<38>{0xe34e5af7u,0x26u}, value<38>{0xea0c1afcu,0x26u}, value<38>{0xf0cb1b00u,0x26u}, value<38>{0xf78b1b05u,0x26u},
		value<38>{0xfe4c5b0au,0x26u}, value<38>{0x050e9b0eu,0x27u}, value<38>{0x0bd25b13u,0x27u}, value<38>{0x1296db18u,0x27u},
		value<38>{0x195cdb1cu,0x27u}, value<38>{0x2023db21u,0x27u}, value<38>{0x26ec1b26u,0x27u}, value<38>{0x2db59b2au,0x27u},
		value<38>{0x34805b2fu,0x27u}, value<38>{0x3b4c1b34u,0x27u}, value<38>{0x42191b39u,0x27u}, value<38>{0x48e71b3du,0x27u},
		value<38>{0x4fb65b42u,0x27u}, value<38>{0x5686db47u,0x27u}, value<38>{0x5d589b4bu,0x27u}, value<38>{0x642b9b50u,0x27u},
		value<38>{0x6aff9b55u,0x27u}, value<38>{0x71d4db5au,0x27u}, value<38>{0x78ab1b5eu,0x27u}, value<38>{0x7f82db63u,0x27u},
		value<38>{0x865b9b68u,0x27u}, value<38>{0x8d359b6du,0x27u}, value<38>{0x94109b71u,0x27u}, value<38>{0x9aed1b76u,0x27u},
		value<38>{0xa1ca9b7bu,0x27u}, value<38>{0xa8a95b80u,0x27u}, value<38>{0xaf891b84u,0x27u}, value<38>{0xb66a5b89u,0x27u},
		value<38>{0xbd4c9b8eu,0x27u}, value<38>{0xc4301b93u,0x27u}, value<38>{0xcb14db98u,0x27u}, value<38>{0xd1fa9b9cu,0x27u},
		value<38>{0xd8e1dba1u,0x27u}, value<38>{0xdfca1ba6u,0x27u}, value<38>{0xe6b39babu,0x27u}, value<38>{0xed9e1bafu,0x27u},
		value<38>{0xf48a1bb4u,0x27u}, value<38>{0xfb771bb9u,0x27u}, value<38>{0x02655bbeu,0x28u}, value<38>{0x0954dbc3u,0x28u},
		value<38>{0x10459bc8u,0x28u}, value<38>{0x17375bccu,0x28u}, value<38>{0x1e2a9bd1u,0x28u}, value<38>{0x251edbd6u,0x28u},
		value<38>{0x2c145bdbu,0x28u}, value<38>{0x330b1be0u,0x28u}, value<38>{0x3a02dbe4u,0x28u}, value<38>{0x40fc1be9u,0x28u},
		value<38>{0x47f65beeu,0x28u}, value<38>{0x4ef1dbf3u,0x28u}, value<38>{0x55ee9bf8u,0x28u}, value<38>{0x5cec9bfdu,0x28u},
		value<38>{0x63eb9c02u,0x28u}, value<38>{0x6aec1c06u,0x28u}, value<38>{0x71ed9c0bu,0x28u}, value<38>{0x78f09c10u,0x28u},
		value<38>{0x7ff49c15u,0x28u}, value<38>{0x86f9dc1au,0x28u}, value<38>{0x8e001c1fu,0x28u}, value<38>{0x9507dc24u,0x28u},
		value<38>{0x9c10dc28u,0x28u}, value<38>{0xa31adc2du,0x28u}, value<38>{0xaa261c32u,0x28u}, value<38>{0xb132dc37u,0x28u},
		value<38>{0xb8409c3cu,0x28u}, value<38>{0xbf4f9c41u,0x28u}, value<38>{0xc65fdc46u,0x28u}, value<38>{0xcd711c4bu,0x28u},
		value<38>{0xd483dc50u,0x28u}, value<38>{0xdb97dc54u,0x28u}, value<38>{0xe2acdc59u,0x28u}, value<38>{0xe9c35c5eu,0x28u},
		value<38>{0xf0dadc63u,0x28u}, value<38>{0xf7f39c68u,0x28u}, value<38>{0xff0d9c6du,0x28u}, value<38>{0x0628dc72u,0x29u},
		value<38>{0x0d455c77u,0x29u}, value<38>{0x14631c7cu,0x29u}, value<38>{0x1b821c81u,0x29u}, value<38>{0x22a25c86u,0x29u},
		value<38>{0x29c3dc8bu,0x29u}, value<38>{0x30e65c90u,0x29u}, value<38>{0x380a5c95u,0x29u}, value<38>{0x3f2f9c9au,0x29u},
		value<38>{0x4655dc9fu,0x29u}, value<38>{0x4d7d9ca3u,0x29u}, value<38>{0x54a65ca8u,0x29u}, value<38>{0x5bd09cadu,0x29u},
		value<38>{0x62fbdcb2u,0x29u}, value<38>{0x6a285cb7u,0x29u}, value<38>{0x71565cbcu,0x29u}, value<38>{0x78855cc1u,0x29u},
		value<38>{0x7fb59cc6u,0x29u}, value<38>{0x86e75ccbu,0x29u}, value<38>{0x8e1a1cd0u,0x29u}, value<38>{0x954e1cd5u,0x29u},
		value<38>{0x9c835cdau,0x29u}, value<38>{0xa3ba1cdfu,0x29u}, value<38>{0xaaf1dce4u,0x29u}, value<38>{0xb22adce9u,0x29u},
		value<38>{0xb9651ceeu,0x29u}, value<38>{0xc0a0dcf3u,0x29u}, value<38>{0xc7dd9cf8u,0x29u}, value<38>{0xcf1b9cfdu,0x29u},
		value<38>{0xd65b1d02u,0x29u}, value<38>{0xdd9b9d07u,0x29u}, value<38>{0xe4dd9d0cu,0x29u}, value<38>{0xec209d11u,0x29u},
		value<38>{0xf364dd17u,0x29u}, value<38>{0xfaaa9d1cu,0x29u}, value<38>{0x01f15d21u,0x2au}, value<38>{0x09399d26u,0x2au},
		value<38>{0x10831d2bu,0x2au}, value<38>{0x17cd9d30u,0x2au}, value<38>{0x1f199d35u,0x2au}, value<38>{0x2666dd3au,0x2au},
		value<38>{0x2db55d3fu,0x2au}, value<38>{0x35051d44u,0x2au}, value<38>{0x3c561d49u,0x2au}, value<38>{0x43a85d4eu,0x2au},
		value<38>{0x4afbdd53u,0x2au}, value<38>{0x52509d58u,0x2au}, value<38>{0x59a69d5du,0x2au}, value<38>{0x60fe1d62u,0x2au},
		value<38>{0x68569d68u,0x2au}, value<38>{0x6fb09d6du,0x2au}, value<38>{0x770bdd72u,0x2au}, value<38>{0x7e681d77u,0x2au},
		value<38>{0x85c5dd7cu,0x2au}, value<38>{0x8d24dd81u,0x2au}, value<38>{0x94851d86u,0x2au}, value<38>{0x9be6dd8bu,0x2au},
		value<38>{0xa3499d90u,0x2au}, value<38>{0xaaad9d96u,0x2au}, value<38>{0xb2131d9bu,0x2au}, value<38>{0xb979dda0u,0x2au},
		value<38>{0xc0e1dda5u,0x2au}, value<38>{0xc84b1daau,0x2au}, value<38>{0xcfb59dafu,0x2au}, value<38>{0xd7215db4u,0x2au},
		value<38>{0xde8e5dbau,0x2au}, value<38>{0xe5fcddbfu,0x2au}, value<38>{0xed6c9dc4u,0x2au}, value<38>{0xf4dd9dc9u,0x2au},
		value<38>{0xfc4fddceu,0x2au}, value<38>{0x03c35dd3u,0x2bu}, value<38>{0x0b381dd9u,0x2bu}, value<38>{0x12ae5ddeu,0x2bu},
		value<38>{0x1a259de3u,0x2bu}, value<38>{0x219e5de8u,0x2bu}, value<38>{0x29185dedu,0x2bu}, value<38>{0x30939df2u,0x2bu},
		value<38>{0x38105df8u,0x2bu}, value<38>{0x3f8e5dfdu,0x2bu}, value<38>{0x470d5e02u,0x2bu}, value<38>{0x4e8dde07u,0x2bu},
		value<38>{0x560fde0cu,0x2bu}, value<38>{0x5d92de12u,0x2bu}, value<38>{0x65175e17u,0x2bu}, value<38>{0x6c9cde1cu,0x2bu},
		value<38>{0x74241e21u,0x2bu}, value<38>{0x7bac5e26u,0x2bu}, value<38>{0x8335de2cu,0x2bu}, value<38>{0x8ac0de31u,0x2bu},
		value<38>{0x924d1e36u,0x2bu}, value<38>{0x99da9e3bu,0x2bu}, value<38>{0xa1699e41u,0x2bu}, value<38>{0xa8f99e46u,0x2bu},
		value<38>{0xb08b1e4bu,0x2bu}, value<38>{0xb81dde50u,0x2bu}, value<38>{0xbfb21e56u,0x2bu}, value<38>{0xc7475e5bu,0x2bu},
		value<38>{0xcede1e60u,0x2bu}, value<38>{0xd6765e65u,0x2bu}, value<38>{0xde0f9e6bu,0x2bu}, value<38>{0xe5aa5e70u,0x2bu},
		value<38>{0xed465e75u,0x2bu}, value<38>{0xf4e39e7bu,0x2bu}, value<38>{0xfc825e80u,0x2bu}, value<38>{0x04221e85u,0x2cu},
		value<38>{0x0bc35e8au,0x2cu}, value<38>{0x13661e90u,0x2cu}, value<38>{0x1b0a1e95u,0x2cu}, value<38>{0x22af5e9au,0x2cu},
		value<38>{0x2a55dea0u,0x2cu}, value<38>{0x31fd9ea5u,0x2cu}, value<38>{0x39a6deaau,0x2cu}, value<38>{0x41519eb0u,0x2cu},
		value<38>{0x48fd5eb5u,0x2cu}, value<38>{0x50aa9ebau,0x2cu}, value<38>{0x58591ec0u,0x2cu}, value<38>{0x60091ec5u,0x2cu},
		value<38>{0x67ba5ecau,0x2cu}, value<38>{0x6f6cded0u,0x2cu}, value<38>{0x77209ed5u,0x2cu}, value<38>{0x7ed5dedau,0x2cu},
		value<38>{0x868c5ee0u,0x2cu}, value<38>{0x8e445ee5u,0x2cu}, value<38>{0x95fd9eeau,0x2cu}, value<38>{0x9db81ef0u,0x2cu},
		value<38>{0xa5741ef5u,0x2cu}, value<38>{0xad315efau,0x2cu}, value<38>{0xb4efdf00u,0x2cu}, value<38>{0xbcafdf05u,0x2cu},
		value<38>{0xc4711f0au,0x2cu}, value<38>{0xcc339f10u,0x2cu}, value<38>{0xd3f79f15u,0x2cu}, value<38>{0xdbbcdf1bu,0x2cu},
		value<38>{0xe3839f20u,0x2cu}, value<38>{0xeb4b9f25u,0x2cu}, value<38>{0xf314df2bu,0x2cu}, value<38>{0xfadf9f30u,0x2cu},
		value<38>{0x02ab9f36u,0x2du}, value<38>{0x0a791f3bu,0x2du}, value<38>{0x1247df40u,0x2du}, value<38>{0x1a17df46u,0x2du},
		value<38>{0x21e95f4bu,0x2du}, value<38>{0x29bc1f51u,0x2du}, value<38>{0x31905f56u,0x2du}, value<38>{0x3965df5cu,0x2du},
		value<38>{0x413cdf61u,0x2du}, value<38>{0x49151f66u,0x2du}, value<38>{0x50ee9f6cu,0x2du}, value<38>{0x58c99f71u,0x2du},
		value<38>{0x60a5df77u,0x2du}, value<38>{0x68839f7cu,0x2du}, value<38>{0x70629f82u,0x2du}, value<38>{0x78431f87u,0x2du},
		value<38>{0x8024df8du,0x2du}, value<38>{0x88081f92u,0x2du}, value<38>{0x8fec9f98u,0x2du}, value<38>{0x97d29f9du,0x2du},
		value<38>{0x9fb9dfa3u,0x2du}, value<38>{0xa7a25fa8u,0x2du}, value<38>{0xaf8c5fadu,0x2du}, value<38>{0xb777dfb3u,0x2du},
		value<38>{0xbf649fb8u,0x2du}, value<38>{0xc7529fbeu,0x2du}, value<38>{0xcf421fc3u,0x2du}, value<38>{0xd732dfc9u,0x2du},
		value<38>{0xdf251fceu,0x2du}, value<38>{0xe718dfd4u,0x2du}, value<38>{0xef0ddfdau,0x2du}, value<38>{0xf7041fdfu,0x2du},
		value<38>{0xfefbdfe5u,0x2du}, value<38>{0x06f51feau,0x2eu}, value<38>{0x0eef9ff0u,0x2eu}, value<38>{0x16eb9ff5u,0x2eu},
		value<38>{0x1ee8dffbu,0x2eu}, value<38>{0x26e7a000u,0x2eu}, value<38>{0x2ee7a006u,0x2eu}, value<38>{0x36e9200bu,0x2eu},
		value<38>{0x3eebe011u,0x2eu}, value<38>{0x46f02016u,0x2eu}, value<38>{0x4ef5a01cu,0x2eu}, value<38>{0x56fca022u,0x2eu},
		value<38>{0x5f052027u,0x2eu}, value<38>{0x670ee02du,0x2eu}, value<38>{0x6f1a2032u,0x2eu}, value<38>{0x7726a038u,0x2eu},
		value<38>{0x7f34a03du,0x2eu}, value<38>{0x8743e043u,0x2eu}, value<38>{0x8f54a049u,0x2eu}, value<38>{0x9766e04eu,0x2eu},
		value<38>{0x9f7a6054u,0x2eu}, value<38>{0xa78f6059u,0x2eu}, value<38>{0xafa5e05fu,0x2eu}, value<38>{0xb7bda065u,0x2eu},
		value<38>{0xbfd6a06au,0x2eu}, value<38>{0xc7f16070u,0x2eu}, value<38>{0xd00d6076u,0x2eu}, value<38>{0xd82aa07bu,0x2eu},
		value<38>{0xe0496081u,0x2eu}, value<38>{0xe869a086u,0x2eu}, value<38>{0xf08b208cu,0x2eu}, value<38>{0xf8ae2092u,0x2eu},
		value<38>{0x00d2a097u,0x2fu}, value<38>{0x08f8609du,0x2fu}, value<38>{0x111fa0a3u,0x2fu}, value<38>{0x194860a8u,0x2fu},
		value<38>{0x217260aeu,0x2fu}, value<38>{0x299de0b4u,0x2fu}, value<38>{0x31cae0b9u,0x2fu}, value<38>{0x39f920bfu,0x2fu},
		value<38>{0x4228e0c5u,0x2fu}, value<38>{0x4a5a20cau,0x2fu}, value<38>{0x528ca0d0u,0x2fu}, value<38>{0x5ac0a0d6u,0x2fu},
		value<38>{0x62f620dbu,0x2fu}, value<38>{0x6b2ce0e1u,0x2fu}, value<38>{0x736520e7u,0x2fu}, value<38>{0x7b9ee0ecu,0x2fu},
		value<38>{0x83da20f2u,0x2fu}, value<38>{0x8c16a0f8u,0x2fu}, value<38>{0x9454a0feu,0x2fu}, value<38>{0x9c93e103u,0x2fu},
		value<38>{0xa4d4e109u,0x2fu}, value<38>{0xad17210fu,0x2fu}, value<38>{0xb55ae115u,0x2fu}, value<38>{0xbd9fe11au,0x2fu},
		value<38>{0xc5e66120u,0x2fu}, value<38>{0xce2e6126u,0x2fu}, value<38>{0xd677e12bu,0x2fu}, value<38>{0xdec2e131u,0x2fu},
		value<38>{0xe70f2137u,0x2fu}, value<38>{0xef5ce13du,0x2fu}, value<38>{0xf7ac2143u,0x2fu}, value<38>{0xfffca148u,0x2fu},
		value<38>{0x084ea14eu,0x30u}, value<38>{0x10a22154u,0x30u}, value<38>{0x18f7215au,0x30u}, value<38>{0x214da15fu,0x30u},
		value<38>{0x29a56165u,0x30u}, value<38>{0x31fea16bu,0x30u}, value<38>{0x3a596171u,0x30u}, value<38>{0x42b5a177u,0x30u},
		value<38>{0x4b13217cu,0x30u}, value<38>{0x53726182u,0x30u}, value<38>{0x5bd2e188u,0x30u}, value<38>{0x6434e18eu,0x30u},
		value<38>{0x6c986194u,0x30u}, value<38>{0x74fd2199u,0x30u}, value<38>{0x7d63a19fu,0x30u}, value<38>{0x85cb61a5u,0x30u},
		value<38>{0x8e34a1abu,0x30u}, value<38>{0x969f61b1u,0x30u}, value<38>{0x9f0b61b7u,0x30u}, value<38>{0xa77921bcu,0x30u},
		value<38>{0xafe821c2u,0x30u}, value<38>{0xb858e1c8u,0x30u}, value<38>{0xc0cae1ceu,0x30u}, value<38>{0xc93e61d4u,0x30u},
		value<38>{0xd1b321dau,0x30u}, value<38>{0xda29a1e0u,0x30u}, value<38>{0xe2a1a1e5u,0x30u}, value<38>{0xeb1ae1ebu,0x30u},
		value<38>{0xf395a1f1u,0x30u}, value<38>{0xfc1221f7u,0x30u}, value<38>{0x048fe1fdu,0x31u}, value<38>{0x0d0f2203u,0x31u},
		value<38>{0x158fa209u,0x31u}, value<38>{0x1e11e20fu,0x31u}, value<38>{0x2695a215u,0x31u}, value<38>{0x2f1aa21au,0x31u},
		value<38>{0x37a16220u,0x31u}, value<38>{0x40296226u,0x31u}, value<38>{0x48b2e22cu,0x31u}, value<38>{0x513e2232u,0x31u},
		value<38>{0x59caa238u,0x31u}, value<38>{0x6258a23eu,0x31u}, value<38>{0x6ae82244u,0x31u}, value<38>{0x7379224au,0x31u},
		value<38>{0x7c0b6250u,0x31u}, value<38>{0x849f6256u,0x31u}, value<38>{0x8d34e25cu,0x31u}, value<38>{0x95cbe262u,0x31u},
		value<38>{0x9e642268u,0x31u}, value<38>{0xa6fe226eu,0x31u}, value<38>{0xaf99a274u,0x31u}, value<38>{0xb836627au,0x31u},
		value<38>{0xc0d4e27fu,0x31u}, value<38>{0xc974a285u,0x31u}, value<38>{0xd216228bu,0x31u}, value<38>{0xdab8e291u,0x31u},
		value<38>{0xe35d2297u,0x31u}, value<38>{0xec03229du,0x31u}, value<38>{0xf4aa62a3u,0x31u}, value<38>{0xfd5362a9u,0x31u},
		value<38>{0x05fda2afu,0x32u}, value<38>{0x0ea9a2b5u,0x32u}, value<38>{0x1756e2bbu,0x32u}, value<38>{0x2005a2c1u,0x32u},
		value<38>{0x28b622c8u,0x32u}, value<38>{0x316822ceu,0x32u}, value<38>{0x3a1b62d4u,0x32u}, value<38>{0x42d062dau,0x32u},
		value<38>{0x4b86a2e0u,0x32u}, value<38>{0x543ea2e6u,0x32u}, value<38>{0x5cf822ecu,0x32u}, value<38>{0x65b2e2f2u,0x32u},
		value<38>{0x6e6f62f8u,0x32u}, value<38>{0x772d62feu,0x32u}, value<38>{0x7fece304u,0x32u}, value<38>{0x88ade30au,0x32u},
		value<38>{0x91706310u,0x32u}, value<38>{0x9a346316u,0x32u}, value<38>{0xa2f9e31cu,0x32u}, value<38>{0xabc12322u,0x32u},
		value<38>{0xb489a328u,0x32u}, value<38>{0xbd53a32fu,0x32u}, value<38>{0xc61f6335u,0x32u}, value<38>{0xceeca33bu,0x32u},
		value<38>{0xd7bb2341u,0x32u}, value<38>{0xe08b6347u,0x32u}, value<38>{0xe95d234du,0x32u}, value<38>{0xf2306353u,0x32u},
		value<38>{0xfb056359u,0x32u}, value<38>{0x03dba35fu,0x33u}, value<38>{0x0cb36366u,0x33u}, value<38>{0x158ce36cu,0x33u},
		value<38>{0x1e67e372u,0x33u}, value<38>{0x27446378u,0x33u}, value<38>{0x3022637eu,0x33u}, value<38>{0x3901e384u,0x33u},
		value<38>{0x41e2e38au,0x33u}, value<38>{0x4ac5a391u,0x33u}, value<38>{0x53a9a397u,0x33u}, value<38>{0x5c8f639du,0x33u},
		value<38>{0x6576a3a3u,0x33u}, value<38>{0x6e5f63a9u,0x33u}, value<38>{0x7749a3b0u,0x33u}, value<38>{0x8035a3b6u,0x33u},
		value<38>{0x892323bcu,0x33u}, value<38>{0x921223c2u,0x33u}, value<38>{0x9b02a3c8u,0x33u}, value<38>{0xa3f4a3ceu,0x33u},
		value<38>{0xace823d5u,0x33u}, value<38>{0xb5dd63dbu,0x33u}, value<38>{0xbed423e1u,0x33u}, value<38>{0xc7cc63e7u,0x33u},
		value<38>{0xd0c623eeu,0x33u}, value<38>{0xd9c1a3f4u,0x33u}, value<38>{0xe2bea3fau,0x33u}, value<38>{0xebbd2400u,0x33u},
		value<38>{0xf4bd2406u,0x33u}, value<38>{0xfdbee40du,0x33u}, value<38>{0x06c1e413u,0x34u}, value<38>{0x0fc6a419u,0x34u},
		value<38>{0x18cce41fu,0x34u}, value<38>{0x21d4e426u,0x34u}, value<38>{0x2ade642cu,0x34u}, value<38>{0x33e96432u,0x34u},
		value<38>{0x3cf5e439u,0x34u}, value<38>{0x4604243fu,0x34u}, value<38>{0x4f13a445u,0x34u}, value<38>{0x5825244bu,0x34u},
		value<38>{0x6137e452u,0x34u}, value<38>{0x6a4c6458u,0x34u}, value<38>{0x7362645eu,0x34u}, value<38>{0x7c79e465u,0x34u},
		value<38>{0x8593246bu,0x34u}, value<38>{0x8eade471u,0x34u}, value<38>{0x97ca2478u,0x34u}, value<38>{0xa0e7e47eu,0x34u},
		value<38>{0xaa076484u,0x34u}, value<38>{0xb328648bu,0x34u}, value<38>{0xbc4b2491u,0x34u}, value<38>{0xc56f6497u,0x34u},
		value<38>{0xce95249eu,0x34u}, value<38>{0xd7bc64a4u,0x34u}, value<38>{0xe0e564aau,0x34u}, value<38>{0xea1024b1u,0x34u},
		value<38>{0xf33c24b7u,0x34u}, value<38>{0xfc69e4bdu,0x34u}, value<38>{0x059924c4u,0x35u}, value<38>{0x0eca24cau,0x35u},
		value<38>{0x17fca4d0u,0x35u}, value<38>{0x2130e4d7u,0x35u}, value<38>{0x2a6664ddu,0x35u}, value<38>{0x339de4e4u,0x35u},
		value<38>{0x3cd6a4eau,0x35u}, value<38>{0x461124f0u,0x35u}, value<38>{0x4f4d64f7u,0x35u}, value<38>{0x588ae4fdu,0x35u},
		value<38>{0x61ca6504u,0x35u}, value<38>{0x6b0b250au,0x35u}, value<38>{0x744da510u,0x35u}, value<38>{0x7d91e517u,0x35u},
		value<38>{0x86d7a51du,0x35u}, value<38>{0x901ee524u,0x35u}, value<38>{0x9967e52au,0x35u}, value<38>{0xa2b26531u,0x35u},
		value<38>{0xabfe6537u,0x35u}, value<38>{0xb54c253eu,0x35u}, value<38>{0xbe9ba544u,0x35u}, value<38>{0xc7eca54au,0x35u},
		value<38>{0xd13f2551u,0x35u}, value<38>{0xda936557u,0x35u}, value<38>{0xe3e9655eu,0x35u}, value<38>{0xed40a564u,0x35u},
		value<38>{0xf699e56bu,0x35u}, value<38>{0xfff4a571u,0x35u}, value<38>{0x0950e578u,0x36u}, value<38>{0x12aee57eu,0x36u},
		value<38>{0x1c0e6585u,0x36u}, value<38>{0x256fa58bu,0x36u}, value<38>{0x2ed26592u,0x36u}, value<38>{0x3836e598u,0x36u},
		value<38>{0x419ce59fu,0x36u}, value<38>{0x4b04a5a5u,0x36u}, value<38>{0x546de5acu,0x36u}, value<38>{0x5dd8e5b2u,0x36u},
		value<38>{0x674565b9u,0x36u}, value<38>{0x70b3a5bfu,0x36u}, value<38>{0x7a23a5c6u,0x36u}, value<38>{0x839525cdu,0x36u},
		value<38>{0x8d0825d3u,0x36u}, value<38>{0x967ce5dau,0x36u}, value<38>{0x9ff365e0u,0x36u}, value<38>{0xa96b65e7u,0x36u},
		value<38>{0xb2e525edu,0x36u}, value<38>{0xbc6065f4u,0x36u}, value<38>{0xc5dd65fbu,0x36u}, value<38>{0xcf5c2601u,0x36u},
		value<38>{0xd8dc6608u,0x36u}, value<38>{0xe25e660eu,0x36u}, value<38>{0xebe1e615u,0x36u}, value<38>{0xf567261bu,0x36u},
		value<38>{0xfeede622u,0x36u}, value<38>{0x08766629u,0x37u}, value<38>{0x1200a62fu,0x37u}, value<38>{0x1b8c6636u,0x37u},
		value<38>{0x2519e63du,0x37u}, value<38>{0x2ea92643u,0x37u}, value<38>{0x3839e64au,0x37u}, value<38>{0x41cc6650u,0x37u},
		value<38>{0x4b606657u,0x37u}, value<38>{0x54f6265eu,0x37u}, value<38>{0x5e8da664u,0x37u}, value<38>{0x6826a66bu,0x37u},
		value<38>{0x71c16672u,0x37u}, value<38>{0x7b5de678u,0x37u}, value<38>{0x84fbe67fu,0x37u}, value<38>{0x8e9ba686u,0x37u},
		value<38>{0x983d268cu,0x37u}, value<38>{0xa1e02693u,0x37u}, value<38>{0xab85269au,0x37u}, value<38>{0xb52b66a0u,0x37u},
		value<38>{0xbed3a6a7u,0x37u}, value<38>{0xc87d66aeu,0x37u}, value<38>{0xd228e6b5u,0x37u}, value<38>{0xdbd5e6bbu,0x37u},
		value<38>{0xe584a6c2u,0x37u}, value<38>{0xef3526c9u,0x37u}, value<38>{0xf8e766cfu,0x37u}, value<38>{0x029b26d6u,0x38u},
		value<38>{0x0c50e6ddu,0x38u}, value<38>{0x1607e6e4u,0x38u}, value<38>{0x1fc0e6eau,0x38u}, value<38>{0x297b66f1u,0x38u},
		value<38>{0x3337e6f8u,0x38u}, value<38>{0x3cf5a6ffu,0x38u}, value<38>{0x46b56705u,0x38u}, value<38>{0x5076a70cu,0x38u},
		value<38>{0x5a39a713u,0x38u}, value<38>{0x63fe671au,0x38u}, value<38>{0x6dc4e720u,0x38u}, value<38>{0x778ce727u,0x38u},
		value<38>{0x8156e72eu,0x38u}, value<38>{0x8b226735u,0x38u}, value<38>{0x94ef673cu,0x38u}, value<38>{0x9ebe6742u,0x38u},
		value<38>{0xa88ee749u,0x38u}, value<38>{0xb2616750u,0x38u}, value<38>{0xbc356757u,0x38u}, value<38>{0xc60ae75eu,0x38u},
		value<38>{0xcfe26764u,0x38u}, value<38>{0xd9bb676bu,0x38u}, value<38>{0xe3966772u,0x38u}, value<38>{0xed72e779u,0x38u},
		value<38>{0xf7512780u,0x38u}, value<38>{0x01312787u,0x39u}, value<38>{0x0b12a78eu,0x39u}, value<38>{0x14f62794u,0x39u},
		value<38>{0x1edb279bu,0x39u}, value<38>{0x28c1e7a2u,0x39u}, value<38>{0x32aaa7a9u,0x39u}, value<38>{0x3c94a7b0u,0x39u},
		value<38>{0x4680a7b7u,0x39u}, value<38>{0x506e67beu,0x39u}, value<38>{0x5a5de7c4u,0x39u}, value<38>{0x644ee7cbu,0x39u},
		value<38>{0x6e41a7d2u,0x39u}, value<38>{0x783667d9u,0x39u}, value<38>{0x822ca7e0u,0x39u}, value<38>{0x8c24a7e7u,0x39u},
		value<38>{0x961e67eeu,0x39u}, value<38>{0xa019e7f5u,0x39u}, value<38>{0xaa1727fcu,0x39u}, value<38>{0xb4162803u,0x39u},
		value<38>{0xbe16a80au,0x39u}, value<38>{0xc8192811u,0x39u}, value<38>{0xd21d2818u,0x39u}, value<38>{0xdc23281eu,0x39u},
		value<38>{0xe62aa825u,0x39u}, value<38>{0xf034282cu,0x39u}, value<38>{0xfa3f2833u,0x39u}, value<38>{0x044c283au,0x3au},
		value<38>{0x0e5aa841u,0x3au}, value<38>{0x186ae848u,0x3au}, value<38>{0x227ce84fu,0x3au}, value<38>{0x2c90e856u,0x3au},
		value<38>{0x36a6685du,0x3au}, value<38>{0x40bda864u,0x3au}, value<38>{0x4ad6a86bu,0x3au}, value<38>{0x54f1a872u,0x3au},
		value<38>{0x5f0e2879u,0x3au}, value<38>{0x692c6880u,0x3au}, value<38>{0x734c6887u,0x3au}, value<38>{0x7d6e688eu,0x3au},
		value<38>{0x8791e895u,0x3au}, value<38>{0x91b7289cu,0x3au}, value<38>{0x9bde68a3u,0x3au}, value<38>{0xa60728aau,0x3au},
		value<38>{0xb031a8b2u,0x3au}, value<38>{0xba5e28b9u,0x3au}, value<38>{0xc48c68c0u,0x3au}, value<38>{0xcebc28c7u,0x3au},
		value<38>{0xd8ede8ceu,0x3au}, value<38>{0xe32168d5u,0x3au}, value<38>{0xed5668dcu,0x3au}, value<38>{0xf78d68e3u,0x3au},
		value<38>{0x01c628eau,0x3bu}, value<38>{0x0c00a8f1u,0x3bu}, value<38>{0x163ce8f8u,0x3bu}, value<38>{0x207b28ffu,0x3bu},
		value<38>{0x2abae906u,0x3bu}, value<38>{0x34fca90eu,0x3bu}, value<38>{0x3f3fe915u,0x3bu}, value<38>{0x4985291cu,0x3bu},
		value<38>{0x53cc2923u,0x3bu}, value<38>{0x5e14e92au,0x3bu}, value<38>{0x685f6931u,0x3bu}, value<38>{0x72aba938u,0x3bu},
		value<38>{0x7cf9a93fu,0x3bu}, value<38>{0x8749a947u,0x3bu}, value<38>{0x919b294eu,0x3bu}, value<38>{0x9beea955u,0x3bu},
		value<38>{0xa643e95cu,0x3bu}, value<38>{0xb09ae963u,0x3bu}, value<38>{0xbaf3e96au,0x3bu}, value<38>{0xc54e6972u,0x3bu},
		value<38>{0xcfaae979u,0x3bu}, value<38>{0xda092980u,0x3bu}, value<38>{0xe4692987u,0x3bu}, value<38>{0xeecae98eu,0x3bu},
		value<38>{0xf92e6996u,0x3bu}, value<38>{0x0393e99du,0x3cu}, value<38>{0x0dfb29a4u,0x3cu}, value<38>{0x186429abu,0x3cu},
		value<38>{0x22cee9b2u,0x3cu}, value<38>{0x2d3b69bau,0x3cu}, value<38>{0x37a9e9c1u,0x3cu}, value<38>{0x421a29c8u,0x3cu},
		value<38>{0x4c8c29cfu,0x3cu}, value<38>{0x570029d7u,0x3cu}, value<38>{0x6175a9deu,0x3cu}, value<38>{0x6bed29e5u,0x3cu},
		value<38>{0x766669ecu,0x3cu}, value<38>{0x80e1a9f4u,0x3cu}, value<38>{0x8b5ea9fbu,0x3cu}, value<38>{0x95dd6a02u,0x3cu},
		value<38>{0xa05dea0au,0x3cu}, value<38>{0xaae02a11u,0x3cu}, value<38>{0xb5646a18u,0x3cu}, value<38>{0xbfea6a1fu,0x3cu},
		value<38>{0xca726a27u,0x3cu}, value<38>{0xd4fbea2eu,0x3cu}, value<38>{0xdf876a35u,0x3cu}, value<38>{0xea14ea3du,0x3cu},
		value<38>{0xf4a3ea44u,0x3cu}, value<38>{0xff34ea4bu,0x3cu}, value<38>{0x09c7ea53u,0x3du}, value<38>{0x145c6a5au,0x3du},
		value<38>{0x1ef2ea61u,0x3du}, value<38>{0x298b6a69u,0x3du}, value<38>{0x34256a70u,0x3du}, value<38>{0x3ec16a77u,0x3du},
		value<38>{0x495f6a7fu,0x3du}, value<38>{0x53feea86u,0x3du}, value<38>{0x5ea06a8du,0x3du}, value<38>{0x6943ea95u,0x3du},
		value<38>{0x73e92a9cu,0x3du}, value<38>{0x7e902aa4u,0x3du}, value<38>{0x89392aabu,0x3du}, value<38>{0x93e3eab2u,0x3du},
		value<38>{0x9e906abau,0x3du}, value<38>{0xa93eeac1u,0x3du}, value<38>{0xb3ef2ac9u,0x3du}, value<38>{0xbea16ad0u,0x3du},
		value<38>{0xc9556ad7u,0x3du}, value<38>{0xd40b2adfu,0x3du}, value<38>{0xdec2eae6u,0x3du}, value<38>{0xe97c6aeeu,0x3du},
		value<38>{0xf437eaf5u,0x3du}, value<38>{0xfef52afdu,0x3du}, value<38>{0x09b46b04u,0x3eu}, value<38>{0x14756b0cu,0x3eu},
		value<38>{0x1f382b13u,0x3eu}, value<38>{0x29fceb1au,0x3eu}, value<38>{0x34c3ab22u,0x3eu}, value<38>{0x3f8c2b29u,0x3eu},
		value<38>{0x4a566b31u,0x3eu}, value<38>{0x5522ab38u,0x3eu}, value<38>{0x5ff0eb40u,0x3eu}, value<38>{0x6ac0ab47u,0x3eu},
		value<38>{0x7592ab4fu,0x3eu}, value<38>{0x80666b56u,0x3eu}, value<38>{0x8b3beb5eu,0x3eu}, value<38>{0x96136b65u,0x3eu},
		value<38>{0xa0ecab6du,0x3eu}, value<38>{0xabc7eb74u,0x3eu}, value<38>{0xb6a52b7cu,0x3eu}, value<38>{0xc1842b84u,0x3eu},
		value<38>{0xcc64eb8bu,0x3eu}, value<38>{0xd747ab93u,0x3eu}, value<38>{0xe22c6b9au,0x3eu}, value<38>{0xed12eba2u,0x3eu},
		value<38>{0xf7fb6ba9u,0x3eu}, value<38>{0x02e5abb1u,0x3fu}, value<38>{0x0dd1ebb8u,0x3fu}, value<38>{0x18c02bc0u,0x3fu},
		value<38>{0x23b02bc8u,0x3fu}, value<38>{0x2ea1ebcfu,0x3fu}, value<38>{0x3995abd7u,0x3fu}, value<38>{0x448b6bdeu,0x3fu},
		value<38>{0x4f832be6u,0x3fu}, value<38>{0x5a7cabeeu,0x3fu}, value<38>{0x6577ebf5u,0x3fu}, value<38>{0x70752bfdu,0x3fu},
		value<38>{0x7b746c04u,0x3fu}, value<38>{0x8675ac0cu,0x3fu}, value<38>{0x9178ac14u,0x3fu}, value<38>{0x9c7dac1bu,0x3fu},
		value<38>{0xa7846c23u,0x3fu}, value<38>{0xb28d2c2bu,0x3fu}, value<38>{0xbd97ec32u,0x3fu}, value<38>{0xc8a46c3au,0x3fu},
		value<38>{0xd3b2ec42u,0x3fu}, value<38>{0xdec36c49u,0x3fu}, value<38>{0xe9d5ac51u,0x3fu}, value<38>{0xf4e9ec59u,0x3fu},
	};
	std::copy(std::begin(mem_init_2), std::end(mem_init_2), &memory_p_exp2__rom.data[0]);
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:78.9-78.76
	static const value<32> mem_init_3[256] {
		value<32>{0x00000000u}, value<32>{0x01715476u}, value<32>{0x02e2a8edu}, value<32>{0x0453fd63u},
		value<32>{0x05c551d9u}, value<32>{0x0736a650u}, value<32>{0x08a7fac6u}, value<32>{0x0a194f3cu},
		value<32>{0x0b8aa3b3u}, value<32>{0x0cfbf829u}, value<32>{0x0e6d4c9fu}, value<32>{0x0fdea116u},
		value<32>{0x114ff58cu}, value<32>{0x12c14a02u}, value<32>{0x14329e79u}, value<32>{0x15a3f2efu},
		value<32>{0x17154765u}, value<32>{0x18869bdbu}, value<32>{0x19f7f052u}, value<32>{0x1b6944c8u},
		value<32>{0x1cda993eu}, value<32>{0x1e4bedb5u}, value<32>{0x1fbd422bu}, value<32>{0x212e96a1u},
		value<32>{0x229feb18u}, value<32>{0x24113f8eu}, value<32>{0x25829404u}, value<32>{0x26f3e87bu},
		value<32>{0x28653cf1u}, value<32>{0x29d69167u}, value<32>{0x2b47e5deu}, value<32>{0x2cb93a54u},
		value<32>{0x2e2a8ecau}, value<32>{0x2f9be341u}, value<32>{0x310d37b7u}, value<32>{0x327e8c2du},
		value<32>{0x33efe0a4u}, value<32>{0x3561351au}, value<32>{0x36d28990u}, value<32>{0x3843de07u},
		value<32>{0x39b5327du}, value<32>{0x3b2686f3u}, value<32>{0x3c97db6au}, value<32>{0x3e092fe0u},
		value<32>{0x3f7a8456u}, value<32>{0x40ebd8cdu}, value<32>{0x425d2d43u}, value<32>{0x43ce81b9u},
		value<32>{0x453fd630u}, value<32>{0x46b12aa6u}, value<32>{0x48227f1cu}, value<32>{0x4993d392u},
		value<32>{0x4b052809u}, value<32>{0x4c767c7fu}, value<32>{0x4de7d0f5u}, value<32>{0x4f59256cu},
		value<32>{0x50ca79e2u}, value<32>{0x523bce58u}, value<32>{0x53ad22cfu}, value<32>{0x551e7745u},
		value<32>{0x568fcbbbu}, value<32>{0x58012032u}, value<32>{0x597274a8u}, value<32>{0x5ae3c91eu},
		value<32>{0x5c551d95u}, value<32>{0x5dc6720bu}, value<32>{0x5f37c681u}, value<32>{0x60a91af8u},
		value<32>{0x621a6f6eu}, value<32>{0x638bc3e4u}, value<32>{0x64fd185bu}, value<32>{0x666e6cd1u},
		value<32>{0x67dfc147u}, value<32>{0x695115beu}, value<32>{0x6ac26a34u}, value<32>{0x6c33beaau},
		value<32>{0x6da51321u}, value<32>{0x6f166797u}, value<32>{0x7087bc0du}, value<32>{0x71f91084u},
		value<32>{0x736a64fau}, value<32>{0x74dbb970u}, value<32>{0x764d0de6u}, value<32>{0x77be625du},
		value<32>{0x792fb6d3u}, value<32>{0x7aa10b49u}, value<32>{0x7c125fc0u}, value<32>{0x7d83b436u},
		value<32>{0x7ef508acu}, value<32>{0x80665d23u}, value<32>{0x81d7b199u}, value<32>{0x8349060fu},
		value<32>{0x84ba5a86u}, value<32>{0x862baefcu}, value<32>{0x879d0372u}, value<32>{0x890e57e9u},
		value<32>{0x8a7fac5fu}, value<32>{0x8bf100d5u}, value<32>{0x8d62554cu}, value<32>{0x8ed3a9c2u},
		value<32>{0x9044fe38u}, value<32>{0x91b652afu}, value<32>{0x9327a725u}, value<32>{0x9498fb9bu},
		value<32>{0x960a5012u}, value<32>{0x977ba488u}, value<32>{0x98ecf8feu}, value<32>{0x9a5e4d75u},
		value<32>{0x9bcfa1ebu}, value<32>{0x9d40f661u}, value<32>{0x9eb24ad8u}, value<32>{0xa0239f4eu},
		value<32>{0xa194f3c4u}, value<32>{0xa306483bu}, value<32>{0xa4779cb1u}, value<32>{0xa5e8f127u},
		value<32>{0xa75a459du}, value<32>{0xa8cb9a14u}, value<32>{0xaa3cee8au}, value<32>{0xabae4300u},
		value<32>{0xad1f9777u}, value<32>{0xae90ebedu}, value<32>{0xb0024063u}, value<32>{0xb17394dau},
		value<32>{0xb2e4e950u}, value<32>{0xb4563dc6u}, value<32>{0xb5c7923du}, value<32>{0xb738e6b3u},
		value<32>{0x4755c4d7u}, value<32>{0x48c7194du}, value<32>{0x4a386dc3u}, value<32>{0x4ba9c23au},
		value<32>{0x4d1b16b0u}, value<32>{0x4e8c6b26u}, value<32>{0x4ffdbf9du}, value<32>{0x516f1413u},
		value<32>{0x52e06889u}, value<32>{0x5451bd00u}, value<32>{0x55c31176u}, value<32>{0x573465ecu},
		value<32>{0x58a5ba63u}, value<32>{0x5a170ed9u}, value<32>{0x5b88634fu}, value<32>{0x5cf9b7c5u},
		value<32>{0x5e6b0c3cu}, value<32>{0x5fdc60b2u}, value<32>{0x614db528u}, value<32>{0x62bf099fu},
		value<32>{0x64305e15u}, value<32>{0x65a1b28bu}, value<32>{0x67130702u}, value<32>{0x68845b78u},
		value<32>{0x69f5afeeu}, value<32>{0x6b670465u}, value<32>{0x6cd858dbu}, value<32>{0x6e49ad51u},
		value<32>{0x6fbb01c8u}, value<32>{0x712c563eu}, value<32>{0x729daab4u}, value<32>{0x740eff2bu},
		value<32>{0x758053a1u}, value<32>{0x76f1a817u}, value<32>{0x7862fc8eu}, value<32>{0x79d45104u},
		value<32>{0x7b45a57au}, value<32>{0x7cb6f9f1u}, value<32>{0x7e284e67u}, value<32>{0x7f99a2ddu},
		value<32>{0x810af754u}, value<32>{0x827c4bcau}, value<32>{0x83eda040u}, value<32>{0x855ef4b7u},
		value<32>{0x86d0492du}, value<32>{0x88419da3u}, value<32>{0x89b2f21au}, value<32>{0x8b244690u},
		value<32>{0x8c959b06u}, value<32>{0x8e06ef7cu}, value<32>{0x8f7843f3u}, value<32>{0x90e99869u},
		value<32>{0x925aecdfu}, value<32>{0x93cc4156u}, value<32>{0x953d95ccu}, value<32>{0x96aeea42u},
		value<32>{0x98203eb9u}, value<32>{0x9991932fu}, value<32>{0x9b02e7a5u}, value<32>{0x9c743c1cu},
		value<32>{0x9de59092u}, value<32>{0x9f56e508u}, value<32>{0xa0c8397fu}, value<32>{0xa2398df5u},
		value<32>{0xa3aae26bu}, value<32>{0xa51c36e2u}, value<32>{0xa68d8b58u}, value<32>{0xa7fedfceu},
		value<32>{0xa9703445u}, value<32>{0xaae188bbu}, value<32>{0xac52dd31u}, value<32>{0xadc431a8u},
		value<32>{0xaf35861eu}, value<32>{0xb0a6da94u}, value<32>{0xb2182f0bu}, value<32>{0xb3898381u},
		value<32>{0xb4fad7f7u}, value<32>{0xb66c2c6eu}, value<32>{0xb7dd80e4u}, value<32>{0xb94ed55au},
		value<32>{0xbac029d0u}, value<32>{0xbc317e47u}, value<32>{0xbda2d2bdu}, value<32>{0xbf142733u},
		value<32>{0xc0857baau}, value<32>{0xc1f6d020u}, value<32>{0xc3682496u}, value<32>{0xc4d9790du},
		value<32>{0xc64acd83u}, value<32>{0xc7bc21f9u}, value<32>{0xc92d7670u}, value<32>{0xca9ecae6u},
		value<32>{0xcc101f5cu}, value<32>{0xcd8173d3u}, value<32>{0xcef2c849u}, value<32>{0xd0641cbfu},
		value<32>{0xd1d57136u}, value<32>{0xd346c5acu}, value<32>{0xd4b81a22u}, value<32>{0xd6296e99u},
		value<32>{0xd79ac30fu}, value<32>{0xd90c1785u}, value<32>{0xda7d6bfcu}, value<32>{0xdbeec072u},
		value<32>{0xdd6014e8u}, value<32>{0xded1695fu}, value<32>{0xe042bdd5u}, value<32>{0xe1b4124bu},
		value<32>{0xe32566c2u}, value<32>{0xe496bb38u}, value<32>{0xe6080faeu}, value<32>{0xe7796425u},
		value<32>{0xe8eab89bu}, value<32>{0xea5c0d11u}, value<32>{0xebcd6187u}, value<32>{0xed3eb5feu},
		value<32>{0xeeb00a74u}, value<32>{0xf0215eeau}, value<32>{0xf192b361u}, value<32>{0xf30407d7u},
		value<32>{0xf4755c4du}, value<32>{0xf5e6b0c4u}, value<32>{0xf758053au}, value<32>{0xf8c959b0u},
		value<32>{0xfa3aae27u}, value<32>{0xfbac029du}, value<32>{0xfd1d5713u}, value<32>{0xfe8eab8au},
	};
	std::copy(std::begin(mem_init_3), std::end(mem_init_3), &memory_p_loge3.data[0]);
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:77.9-77.76
	static const value<32> mem_init_4[256] {
		value<32>{0x00000000u}, value<32>{0x00017154u}, value<32>{0x0002e2a9u}, value<32>{0x000453fdu},
		value<32>{0x0005c552u}, value<32>{0x000736a6u}, value<32>{0x0008a7fbu}, value<32>{0x000a194fu},
		value<32>{0x000b8aa4u}, value<32>{0x000cfbf8u}, value<32>{0x000e6d4du}, value<32>{0x000fdea1u},
		value<32>{0x00114ff6u}, value<32>{0x0012c14au}, value<32>{0x0014329eu}, value<32>{0x0015a3f3u},
		value<32>{0x00171547u}, value<32>{0x0018869cu}, value<32>{0x0019f7f0u}, value<32>{0x001b6945u},
		value<32>{0x001cda99u}, value<32>{0x001e4beeu}, value<32>{0x001fbd42u}, value<32>{0x00212e97u},
		value<32>{0x00229febu}, value<32>{0x00241140u}, value<32>{0x00258294u}, value<32>{0x0026f3e8u},
		value<32>{0x0028653du}, value<32>{0x0029d691u}, value<32>{0x002b47e6u}, value<32>{0x002cb93au},
		value<32>{0x002e2a8fu}, value<32>{0x002f9be3u}, value<32>{0x00310d38u}, value<32>{0x00327e8cu},
		value<32>{0x0033efe1u}, value<32>{0x00356135u}, value<32>{0x0036d28au}, value<32>{0x003843deu},
		value<32>{0x0039b532u}, value<32>{0x003b2687u}, value<32>{0x003c97dbu}, value<32>{0x003e0930u},
		value<32>{0x003f7a84u}, value<32>{0x0040ebd9u}, value<32>{0x00425d2du}, value<32>{0x0043ce82u},
		value<32>{0x00453fd6u}, value<32>{0x0046b12bu}, value<32>{0x0048227fu}, value<32>{0x004993d4u},
		value<32>{0x004b0528u}, value<32>{0x004c767cu}, value<32>{0x004de7d1u}, value<32>{0x004f5925u},
		value<32>{0x0050ca7au}, value<32>{0x00523bceu}, value<32>{0x0053ad23u}, value<32>{0x00551e77u},
		value<32>{0x00568fccu}, value<32>{0x00580120u}, value<32>{0x00597275u}, value<32>{0x005ae3c9u},
		value<32>{0x005c551eu}, value<32>{0x005dc672u}, value<32>{0x005f37c7u}, value<32>{0x0060a91bu},
		value<32>{0x00621a6fu}, value<32>{0x00638bc4u}, value<32>{0x0064fd18u}, value<32>{0x00666e6du},
		value<32>{0x0067dfc1u}, value<32>{0x00695116u}, value<32>{0x006ac26au}, value<32>{0x006c33bfu},
		value<32>{0x006da513u}, value<32>{0x006f1668u}, value<32>{0x007087bcu}, value<32>{0x0071f911u},
		value<32>{0x00736a65u}, value<32>{0x0074dbb9u}, value<32>{0x00764d0eu}, value<32>{0x0077be62u},
		value<32>{0x00792fb7u}, value<32>{0x007aa10bu}, value<32>{0x007c1260u}, value<32>{0x007d83b4u},
		value<32>{0x007ef509u}, value<32>{0x0080665du}, value<32>{0x0081d7b2u}, value<32>{0x00834906u},
		value<32>{0x0084ba5bu}, value<32>{0x00862bafu}, value<32>{0x00879d03u}, value<32>{0x00890e58u},
		value<32>{0x008a7facu}, value<32>{0x008bf101u}, value<32>{0x008d6255u}, value<32>{0x008ed3aau},
		value<32>{0x009044feu}, value<32>{0x0091b653u}, value<32>{0x009327a7u}, value<32>{0x009498fcu},
		value<32>{0x00960a50u}, value<32>{0x00977ba5u}, value<32>{0x0098ecf9u}, value<32>{0x009a5e4du},
		value<32>{0x009bcfa2u}, value<32>{0x009d40f6u}, value<32>{0x009eb24bu}, value<32>{0x00a0239fu},
		value<32>{0x00a194f4u}, value<32>{0x00a30648u}, value<32>{0x00a4779du}, value<32>{0x00a5e8f1u},
		value<32>{0x00a75a46u}, value<32>{0x00a8cb9au}, value<32>{0x00aa3cefu}, value<32>{0x00abae43u},
		value<32>{0x00ad1f97u}, value<32>{0x00ae90ecu}, value<32>{0x00b00240u}, value<32>{0x00b17395u},
		value<32>{0x00b2e4e9u}, value<32>{0x00b4563eu}, value<32>{0x00b5c792u}, value<32>{0x00b738e7u},
		value<32>{0x00b8aa3bu}, value<32>{0x00ba1b90u}, value<32>{0x00bb8ce4u}, value<32>{0x00bcfe39u},
		value<32>{0x00be6f8du}, value<32>{0x00bfe0e1u}, value<32>{0x00c15236u}, value<32>{0x00c2c38au},
		value<32>{0x00c434dfu}, value<32>{0x00c5a633u}, value<32>{0x00c71788u}, value<32>{0x00c888dcu},
		value<32>{0x00c9fa31u}, value<32>{0x00cb6b85u}, value<32>{0x00ccdcdau}, value<32>{0x00ce4e2eu},
		value<32>{0x00cfbf83u}, value<32>{0x00d130d7u}, value<32>{0x00d2a22bu}, value<32>{0x00d41380u},
		value<32>{0x00d584d4u}, value<32>{0x00d6f629u}, value<32>{0x00d8677du}, value<32>{0x00d9d8d2u},
		value<32>{0x00db4a26u}, value<32>{0x00dcbb7bu}, value<32>{0x00de2ccfu}, value<32>{0x00df9e24u},
		value<32>{0x00e10f78u}, value<32>{0x00e280cdu}, value<32>{0x00e3f221u}, value<32>{0x00e56375u},
		value<32>{0x00e6d4cau}, value<32>{0x00e8461eu}, value<32>{0x00e9b773u}, value<32>{0x00eb28c7u},
		value<32>{0x00ec9a1cu}, value<32>{0x00ee0b70u}, value<32>{0x00ef7cc5u}, value<32>{0x00f0ee19u},
		value<32>{0x00f25f6eu}, value<32>{0x00f3d0c2u}, value<32>{0x00f54217u}, value<32>{0x00f6b36bu},
		value<32>{0x00f824bfu}, value<32>{0x00f99614u}, value<32>{0x00fb0768u}, value<32>{0x00fc78bdu},
		value<32>{0x00fdea11u}, value<32>{0x00ff5b66u}, value<32>{0x0100ccbau}, value<32>{0x01023e0fu},
		value<32>{0x0103af63u}, value<32>{0x010520b8u}, value<32>{0x0106920cu}, value<32>{0x01080361u},
		value<32>{0x010974b5u}, value<32>{0x010ae60au}, value<32>{0x010c575eu}, value<32>{0x010dc8b2u},
		value<32>{0x010f3a07u}, value<32>{0x0110ab5bu}, value<32>{0x01121cb0u}, value<32>{0x01138e04u},
		value<32>{0x0114ff59u}, value<32>{0x011670adu}, value<32>{0x0117e202u}, value<32>{0x01195356u},
		value<32>{0x011ac4abu}, value<32>{0x011c35ffu}, value<32>{0x011da754u}, value<32>{0x011f18a8u},
		value<32>{0x012089fcu}, value<32>{0x0121fb51u}, value<32>{0x01236ca5u}, value<32>{0x0124ddfau},
		value<32>{0x01264f4eu}, value<32>{0x0127c0a3u}, value<32>{0x012931f7u}, value<32>{0x012aa34cu},
		value<32>{0x012c14a0u}, value<32>{0x012d85f5u}, value<32>{0x012ef749u}, value<32>{0x0130689eu},
		value<32>{0x0131d9f2u}, value<32>{0x01334b46u}, value<32>{0x0134bc9bu}, value<32>{0x01362defu},
		value<32>{0x01379f44u}, value<32>{0x01391098u}, value<32>{0x013a81edu}, value<32>{0x013bf341u},
		value<32>{0x013d6496u}, value<32>{0x013ed5eau}, value<32>{0x0140473fu}, value<32>{0x0141b893u},
		value<32>{0x014329e8u}, value<32>{0x01449b3cu}, value<32>{0x01460c90u}, value<32>{0x01477de5u},
		value<32>{0x0148ef39u}, value<32>{0x014a608eu}, value<32>{0x014bd1e2u}, value<32>{0x014d4337u},
		value<32>{0x014eb48bu}, value<32>{0x015025e0u}, value<32>{0x01519734u}, value<32>{0x01530889u},
		value<32>{0x015479ddu}, value<32>{0x0155eb32u}, value<32>{0x01575c86u}, value<32>{0x0158cddau},
		value<32>{0x015a3f2fu}, value<32>{0x015bb083u}, value<32>{0x015d21d8u}, value<32>{0x015e932cu},
		value<32>{0x01600481u}, value<32>{0x016175d5u}, value<32>{0x0162e72au}, value<32>{0x0164587eu},
		value<32>{0x0165c9d3u}, value<32>{0x01673b27u}, value<32>{0x0168ac7cu}, value<32>{0x016a1dd0u},
		value<32>{0x016b8f24u}, value<32>{0x016d0079u}, value<32>{0x016e71cdu}, value<32>{0x016fe322u},
	};
	std::copy(std::begin(mem_init_4), std::end(mem_init_4), &memory_p_loge2.data[0]);
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:76.9-76.76
	static const value<32> mem_init_5[256] {
		value<32>{0x00000000u}, value<32>{0x00000171u}, value<32>{0x000002e3u}, value<32>{0x00000454u},
		value<32>{0x000005c5u}, value<32>{0x00000737u}, value<32>{0x000008a8u}, value<32>{0x00000a19u},
		value<32>{0x00000b8bu}, value<32>{0x00000cfcu}, value<32>{0x00000e6du}, value<32>{0x00000fdfu},
		value<32>{0x00001150u}, value<32>{0x000012c1u}, value<32>{0x00001433u}, value<32>{0x000015a4u},
		value<32>{0x00001715u}, value<32>{0x00001887u}, value<32>{0x000019f8u}, value<32>{0x00001b69u},
		value<32>{0x00001cdbu}, value<32>{0x00001e4cu}, value<32>{0x00001fbdu}, value<32>{0x0000212fu},
		value<32>{0x000022a0u}, value<32>{0x00002411u}, value<32>{0x00002583u}, value<32>{0x000026f4u},
		value<32>{0x00002865u}, value<32>{0x000029d7u}, value<32>{0x00002b48u}, value<32>{0x00002cb9u},
		value<32>{0x00002e2bu}, value<32>{0x00002f9cu}, value<32>{0x0000310du}, value<32>{0x0000327fu},
		value<32>{0x000033f0u}, value<32>{0x00003561u}, value<32>{0x000036d3u}, value<32>{0x00003844u},
		value<32>{0x000039b5u}, value<32>{0x00003b27u}, value<32>{0x00003c98u}, value<32>{0x00003e09u},
		value<32>{0x00003f7bu}, value<32>{0x000040ecu}, value<32>{0x0000425du}, value<32>{0x000043cfu},
		value<32>{0x00004540u}, value<32>{0x000046b1u}, value<32>{0x00004822u}, value<32>{0x00004994u},
		value<32>{0x00004b05u}, value<32>{0x00004c76u}, value<32>{0x00004de8u}, value<32>{0x00004f59u},
		value<32>{0x000050cau}, value<32>{0x0000523cu}, value<32>{0x000053adu}, value<32>{0x0000551eu},
		value<32>{0x00005690u}, value<32>{0x00005801u}, value<32>{0x00005972u}, value<32>{0x00005ae4u},
		value<32>{0x00005c55u}, value<32>{0x00005dc6u}, value<32>{0x00005f38u}, value<32>{0x000060a9u},
		value<32>{0x0000621au}, value<32>{0x0000638cu}, value<32>{0x000064fdu}, value<32>{0x0000666eu},
		value<32>{0x000067e0u}, value<32>{0x00006951u}, value<32>{0x00006ac2u}, value<32>{0x00006c34u},
		value<32>{0x00006da5u}, value<32>{0x00006f16u}, value<32>{0x00007088u}, value<32>{0x000071f9u},
		value<32>{0x0000736au}, value<32>{0x000074dcu}, value<32>{0x0000764du}, value<32>{0x000077beu},
		value<32>{0x00007930u}, value<32>{0x00007aa1u}, value<32>{0x00007c12u}, value<32>{0x00007d84u},
		value<32>{0x00007ef5u}, value<32>{0x00008066u}, value<32>{0x000081d8u}, value<32>{0x00008349u},
		value<32>{0x000084bau}, value<32>{0x0000862cu}, value<32>{0x0000879du}, value<32>{0x0000890eu},
		value<32>{0x00008a80u}, value<32>{0x00008bf1u}, value<32>{0x00008d62u}, value<32>{0x00008ed4u},
		value<32>{0x00009045u}, value<32>{0x000091b6u}, value<32>{0x00009328u}, value<32>{0x00009499u},
		value<32>{0x0000960au}, value<32>{0x0000977cu}, value<32>{0x000098edu}, value<32>{0x00009a5eu},
		value<32>{0x00009bd0u}, value<32>{0x00009d41u}, value<32>{0x00009eb2u}, value<32>{0x0000a024u},
		value<32>{0x0000a195u}, value<32>{0x0000a306u}, value<32>{0x0000a478u}, value<32>{0x0000a5e9u},
		value<32>{0x0000a75au}, value<32>{0x0000a8ccu}, value<32>{0x0000aa3du}, value<32>{0x0000abaeu},
		value<32>{0x0000ad20u}, value<32>{0x0000ae91u}, value<32>{0x0000b002u}, value<32>{0x0000b174u},
		value<32>{0x0000b2e5u}, value<32>{0x0000b456u}, value<32>{0x0000b5c8u}, value<32>{0x0000b739u},
		value<32>{0x0000b8aau}, value<32>{0x0000ba1cu}, value<32>{0x0000bb8du}, value<32>{0x0000bcfeu},
		value<32>{0x0000be70u}, value<32>{0x0000bfe1u}, value<32>{0x0000c152u}, value<32>{0x0000c2c4u},
		value<32>{0x0000c435u}, value<32>{0x0000c5a6u}, value<32>{0x0000c718u}, value<32>{0x0000c889u},
		value<32>{0x0000c9fau}, value<32>{0x0000cb6cu}, value<32>{0x0000ccddu}, value<32>{0x0000ce4eu},
		value<32>{0x0000cfc0u}, value<32>{0x0000d131u}, value<32>{0x0000d2a2u}, value<32>{0x0000d413u},
		value<32>{0x0000d585u}, value<32>{0x0000d6f6u}, value<32>{0x0000d867u}, value<32>{0x0000d9d9u},
		value<32>{0x0000db4au}, value<32>{0x0000dcbbu}, value<32>{0x0000de2du}, value<32>{0x0000df9eu},
		value<32>{0x0000e10fu}, value<32>{0x0000e281u}, value<32>{0x0000e3f2u}, value<32>{0x0000e563u},
		value<32>{0x0000e6d5u}, value<32>{0x0000e846u}, value<32>{0x0000e9b7u}, value<32>{0x0000eb29u},
		value<32>{0x0000ec9au}, value<32>{0x0000ee0bu}, value<32>{0x0000ef7du}, value<32>{0x0000f0eeu},
		value<32>{0x0000f25fu}, value<32>{0x0000f3d1u}, value<32>{0x0000f542u}, value<32>{0x0000f6b3u},
		value<32>{0x0000f825u}, value<32>{0x0000f996u}, value<32>{0x0000fb07u}, value<32>{0x0000fc79u},
		value<32>{0x0000fdeau}, value<32>{0x0000ff5bu}, value<32>{0x000100cdu}, value<32>{0x0001023eu},
		value<32>{0x000103afu}, value<32>{0x00010521u}, value<32>{0x00010692u}, value<32>{0x00010803u},
		value<32>{0x00010975u}, value<32>{0x00010ae6u}, value<32>{0x00010c57u}, value<32>{0x00010dc9u},
		value<32>{0x00010f3au}, value<32>{0x000110abu}, value<32>{0x0001121du}, value<32>{0x0001138eu},
		value<32>{0x000114ffu}, value<32>{0x00011671u}, value<32>{0x000117e2u}, value<32>{0x00011953u},
		value<32>{0x00011ac5u}, value<32>{0x00011c36u}, value<32>{0x00011da7u}, value<32>{0x00011f19u},
		value<32>{0x0001208au}, value<32>{0x000121fbu}, value<32>{0x0001236du}, value<32>{0x000124deu},
		value<32>{0x0001264fu}, value<32>{0x000127c1u}, value<32>{0x00012932u}, value<32>{0x00012aa3u},
		value<32>{0x00012c15u}, value<32>{0x00012d86u}, value<32>{0x00012ef7u}, value<32>{0x00013069u},
		value<32>{0x000131dau}, value<32>{0x0001334bu}, value<32>{0x000134bdu}, value<32>{0x0001362eu},
		value<32>{0x0001379fu}, value<32>{0x00013911u}, value<32>{0x00013a82u}, value<32>{0x00013bf3u},
		value<32>{0x00013d65u}, value<32>{0x00013ed6u}, value<32>{0x00014047u}, value<32>{0x000141b9u},
		value<32>{0x0001432au}, value<32>{0x0001449bu}, value<32>{0x0001460du}, value<32>{0x0001477eu},
		value<32>{0x000148efu}, value<32>{0x00014a61u}, value<32>{0x00014bd2u}, value<32>{0x00014d43u},
		value<32>{0x00014eb5u}, value<32>{0x00015026u}, value<32>{0x00015197u}, value<32>{0x00015309u},
		value<32>{0x0001547au}, value<32>{0x000155ebu}, value<32>{0x0001575du}, value<32>{0x000158ceu},
		value<32>{0x00015a3fu}, value<32>{0x00015bb1u}, value<32>{0x00015d22u}, value<32>{0x00015e93u},
		value<32>{0x00016005u}, value<32>{0x00016176u}, value<32>{0x000162e7u}, value<32>{0x00016458u},
		value<32>{0x000165cau}, value<32>{0x0001673bu}, value<32>{0x000168acu}, value<32>{0x00016a1eu},
		value<32>{0x00016b8fu}, value<32>{0x00016d00u}, value<32>{0x00016e72u}, value<32>{0x00016fe3u},
	};
	std::copy(std::begin(mem_init_5), std::end(mem_init_5), &memory_p_loge1.data[0]);
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:75.9-75.76
	static const value<32> mem_init_6[256] {
		value<32>{0x00000000u}, value<32>{0x00000001u}, value<32>{0x00000003u}, value<32>{0x00000004u},
		value<32>{0x00000006u}, value<32>{0x00000007u}, value<32>{0x00000009u}, value<32>{0x0000000au},
		value<32>{0x0000000cu}, value<32>{0x0000000du}, value<32>{0x0000000eu}, value<32>{0x00000010u},
		value<32>{0x00000011u}, value<32>{0x00000013u}, value<32>{0x00000014u}, value<32>{0x00000016u},
		value<32>{0x00000017u}, value<32>{0x00000019u}, value<32>{0x0000001au}, value<32>{0x0000001bu},
		value<32>{0x0000001du}, value<32>{0x0000001eu}, value<32>{0x00000020u}, value<32>{0x00000021u},
		value<32>{0x00000023u}, value<32>{0x00000024u}, value<32>{0x00000026u}, value<32>{0x00000027u},
		value<32>{0x00000028u}, value<32>{0x0000002au}, value<32>{0x0000002bu}, value<32>{0x0000002du},
		value<32>{0x0000002eu}, value<32>{0x00000030u}, value<32>{0x00000031u}, value<32>{0x00000032u},
		value<32>{0x00000034u}, value<32>{0x00000035u}, value<32>{0x00000037u}, value<32>{0x00000038u},
		value<32>{0x0000003au}, value<32>{0x0000003bu}, value<32>{0x0000003du}, value<32>{0x0000003eu},
		value<32>{0x0000003fu}, value<32>{0x00000041u}, value<32>{0x00000042u}, value<32>{0x00000044u},
		value<32>{0x00000045u}, value<32>{0x00000047u}, value<32>{0x00000048u}, value<32>{0x0000004au},
		value<32>{0x0000004bu}, value<32>{0x0000004cu}, value<32>{0x0000004eu}, value<32>{0x0000004fu},
		value<32>{0x00000051u}, value<32>{0x00000052u}, value<32>{0x00000054u}, value<32>{0x00000055u},
		value<32>{0x00000057u}, value<32>{0x00000058u}, value<32>{0x00000059u}, value<32>{0x0000005bu},
		value<32>{0x0000005cu}, value<32>{0x0000005eu}, value<32>{0x0000005fu}, value<32>{0x00000061u},
		value<32>{0x00000062u}, value<32>{0x00000064u}, value<32>{0x00000065u}, value<32>{0x00000066u},
		value<32>{0x00000068u}, value<32>{0x00000069u}, value<32>{0x0000006bu}, value<32>{0x0000006cu},
		value<32>{0x0000006eu}, value<32>{0x0000006fu}, value<32>{0x00000071u}, value<32>{0x00000072u},
		value<32>{0x00000073u}, value<32>{0x00000075u}, value<32>{0x00000076u}, value<32>{0x00000078u},
		value<32>{0x00000079u}, value<32>{0x0000007bu}, value<32>{0x0000007cu}, value<32>{0x0000007eu},
		value<32>{0x0000007fu}, value<32>{0x00000080u}, value<32>{0x00000082u}, value<32>{0x00000083u},
		value<32>{0x00000085u}, value<32>{0x00000086u}, value<32>{0x00000088u}, value<32>{0x00000089u},
		value<32>{0x0000008au}, value<32>{0x0000008cu}, value<32>{0x0000008du}, value<32>{0x0000008fu},
		value<32>{0x00000090u}, value<32>{0x00000092u}, value<32>{0x00000093u}, value<32>{0x00000095u},
		value<32>{0x00000096u}, value<32>{0x00000097u}, value<32>{0x00000099u}, value<32>{0x0000009au},
		value<32>{0x0000009cu}, value<32>{0x0000009du}, value<32>{0x0000009fu}, value<32>{0x000000a0u},
		value<32>{0x000000a2u}, value<32>{0x000000a3u}, value<32>{0x000000a4u}, value<32>{0x000000a6u},
		value<32>{0x000000a7u}, value<32>{0x000000a9u}, value<32>{0x000000aau}, value<32>{0x000000acu},
		value<32>{0x000000adu}, value<32>{0x000000afu}, value<32>{0x000000b0u}, value<32>{0x000000b1u},
		value<32>{0x000000b3u}, value<32>{0x000000b4u}, value<32>{0x000000b6u}, value<32>{0x000000b7u},
		value<32>{0x000000b9u}, value<32>{0x000000bau}, value<32>{0x000000bcu}, value<32>{0x000000bdu},
		value<32>{0x000000beu}, value<32>{0x000000c0u}, value<32>{0x000000c1u}, value<32>{0x000000c3u},
		value<32>{0x000000c4u}, value<32>{0x000000c6u}, value<32>{0x000000c7u}, value<32>{0x000000c9u},
		value<32>{0x000000cau}, value<32>{0x000000cbu}, value<32>{0x000000cdu}, value<32>{0x000000ceu},
		value<32>{0x000000d0u}, value<32>{0x000000d1u}, value<32>{0x000000d3u}, value<32>{0x000000d4u},
		value<32>{0x000000d6u}, value<32>{0x000000d7u}, value<32>{0x000000d8u}, value<32>{0x000000dau},
		value<32>{0x000000dbu}, value<32>{0x000000ddu}, value<32>{0x000000deu}, value<32>{0x000000e0u},
		value<32>{0x000000e1u}, value<32>{0x000000e3u}, value<32>{0x000000e4u}, value<32>{0x000000e5u},
		value<32>{0x000000e7u}, value<32>{0x000000e8u}, value<32>{0x000000eau}, value<32>{0x000000ebu},
		value<32>{0x000000edu}, value<32>{0x000000eeu}, value<32>{0x000000efu}, value<32>{0x000000f1u},
		value<32>{0x000000f2u}, value<32>{0x000000f4u}, value<32>{0x000000f5u}, value<32>{0x000000f7u},
		value<32>{0x000000f8u}, value<32>{0x000000fau}, value<32>{0x000000fbu}, value<32>{0x000000fcu},
		value<32>{0x000000feu}, value<32>{0x000000ffu}, value<32>{0x00000101u}, value<32>{0x00000102u},
		value<32>{0x00000104u}, value<32>{0x00000105u}, value<32>{0x00000107u}, value<32>{0x00000108u},
		value<32>{0x00000109u}, value<32>{0x0000010bu}, value<32>{0x0000010cu}, value<32>{0x0000010eu},
		value<32>{0x0000010fu}, value<32>{0x00000111u}, value<32>{0x00000112u}, value<32>{0x00000114u},
		value<32>{0x00000115u}, value<32>{0x00000116u}, value<32>{0x00000118u}, value<32>{0x00000119u},
		value<32>{0x0000011bu}, value<32>{0x0000011cu}, value<32>{0x0000011eu}, value<32>{0x0000011fu},
		value<32>{0x00000121u}, value<32>{0x00000122u}, value<32>{0x00000123u}, value<32>{0x00000125u},
		value<32>{0x00000126u}, value<32>{0x00000128u}, value<32>{0x00000129u}, value<32>{0x0000012bu},
		value<32>{0x0000012cu}, value<32>{0x0000012eu}, value<32>{0x0000012fu}, value<32>{0x00000130u},
		value<32>{0x00000132u}, value<32>{0x00000133u}, value<32>{0x00000135u}, value<32>{0x00000136u},
		value<32>{0x00000138u}, value<32>{0x00000139u}, value<32>{0x0000013bu}, value<32>{0x0000013cu},
		value<32>{0x0000013du}, value<32>{0x0000013fu}, value<32>{0x00000140u}, value<32>{0x00000142u},
		value<32>{0x00000143u}, value<32>{0x00000145u}, value<32>{0x00000146u}, value<32>{0x00000147u},
		value<32>{0x00000149u}, value<32>{0x0000014au}, value<32>{0x0000014cu}, value<32>{0x0000014du},
		value<32>{0x0000014fu}, value<32>{0x00000150u}, value<32>{0x00000152u}, value<32>{0x00000153u},
		value<32>{0x00000154u}, value<32>{0x00000156u}, value<32>{0x00000157u}, value<32>{0x00000159u},
		value<32>{0x0000015au}, value<32>{0x0000015cu}, value<32>{0x0000015du}, value<32>{0x0000015fu},
		value<32>{0x00000160u}, value<32>{0x00000161u}, value<32>{0x00000163u}, value<32>{0x00000164u},
		value<32>{0x00000166u}, value<32>{0x00000167u}, value<32>{0x00000169u}, value<32>{0x0000016au},
		value<32>{0x0000016cu}, value<32>{0x0000016du}, value<32>{0x0000016eu}, value<32>{0x00000170u},
	};
	std::copy(std::begin(mem_init_6), std::end(mem_init_6), &memory_p_loge0.data[0]);
}

bool p_eml__fused__signed4__lane::eval(performer *performer) {
	bool converged = true;
	bool posedge_p_clk = this->posedge_p_clk();
	value<32> i_procmux_24_271__Y;
	value<32> i_procmux_24_268__Y;
	value<32> i_procmux_24_265__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.24-113.31
	value<1> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_257__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:318.40-318.45
	value<32> i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_255;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:112.24-112.31
	value<1> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_112_24_reduce__or_24_254__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:318.40-318.45
	value<32> i_2_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_252;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:111.24-111.32
	value<1> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_111_24_reduce__or_24_251__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:318.40-318.45
	value<32> i_1_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_249;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:110.24-110.33
	value<1> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_110_24_reduce__or_24_248__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.24-113.31
	value<1> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_240__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317.42-317.47
	value<32> i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_u_5b_31_3a_0_5d__24_238;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:334.21-338.53
	value<32> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_334_24_add_24_215__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:333.18-333.40
	value<6> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_333_24_ternary_24_206__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:324.33-324.39
	value<36> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_324_24_memrd_24_142_24__5c_ln__rom__DATA;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317.22-318.63
	value<6> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_ternary_24_137__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:200.36-200.44
	value<38> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_200_24_memrd_24_47_24__5c_exp2__rom__DATA;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:173.33-173.58
	value<32> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_173_24_add_24_42__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:172.23-172.28
	value<32> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_172_24_memrd_24_39_24__5c_loge3__DATA;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:171.23-171.28
	value<32> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_171_24_memrd_24_38_24__5c_loge2__DATA;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:170.23-170.28
	value<32> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_170_24_memrd_24_37_24__5c_loge1__DATA;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:169.23-169.28
	value<32> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_169_24_memrd_24_36_24__5c_loge0__DATA;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:121.33-121.71
	value<34> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_121_24_ternary_24_12__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:269.17-269.28
	value<32> p_exp__shifted;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:266.17-266.26
	value<33> p_magnitude;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:229.24-229.32
	value<11> p_shift__s3;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122.24-122.30
	value<36> p_z__comb;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:121.24-121.30
	value<34> p_u__comb;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:110.24-110.33
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:110$reduce_or$248
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_110_24_reduce__or_24_248__Y = reduce_or<1>(p_ln__acc__in.slice<31,16>().val());
	// \full_case: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:110.39-110.47|hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:110.35-110.61
	// cell $procmux$271
	i_procmux_24_271__Y = (i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_110_24_reduce__or_24_248__Y ? value<16>{0u}.concat(p_ln__acc__in.slice<31,16>()).val() : p_ln__acc__in.slice<31,0>().val());
	// connection
	i_1_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_249 = i_procmux_24_271__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:111.24-111.32
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:111$reduce_or$251
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_111_24_reduce__or_24_251__Y = reduce_or<1>(i_1_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_249.slice<15,8>().val());
	// \full_case: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:111.39-111.47|hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:111.35-111.60
	// cell $procmux$268
	i_procmux_24_268__Y = (i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_111_24_reduce__or_24_251__Y ? value<8>{0u}.concat(i_procmux_24_271__Y.slice<31,8>()).val() : i_1_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_249);
	// connection
	i_2_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_252 = i_procmux_24_268__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:112.24-112.31
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:112$reduce_or$254
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_112_24_reduce__or_24_254__Y = reduce_or<1>(i_2_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_252.slice<7,4>().val());
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:333$ternary$206 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:333$neg$205
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_333_24_ternary_24_206__Y = (p_ln__exp3.curr.slice<5>().val() ? neg_s<6>(p_ln__exp3.curr) : p_ln__exp3.curr);
	// connection
	i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_u_5b_31_3a_0_5d__24_238 = value<28>{0u}.concat(p_ln__acc__in.slice<35,32>()).val();
	// \full_case: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:112.39-112.47|hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:112.35-112.60
	// cell $procmux$265
	i_procmux_24_265__Y = (i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_112_24_reduce__or_24_254__Y ? value<4>{0u}.concat(i_procmux_24_268__Y.slice<31,4>()).val() : i_2_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_252);
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:121$ternary$12 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:121$sub$10 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:121$add$11
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_121_24_ternary_24_12__Y = (p_op__neg ? sub_ss<34>(p_w__in, p_x__in) : add_ss<34>(p_w__in, p_x__in));
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.24-113.31
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113$reduce_or$240
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_240__Y = reduce_or<1>(i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_u_5b_31_3a_0_5d__24_238.slice<3,2>().val());
	// connection
	i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_255 = i_procmux_24_265__Y;
	// connection
	p_u__comb = i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_121_24_ternary_24_12__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.24-113.31
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113$reduce_or$257
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_257__Y = reduce_or<1>(i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_255.slice<3,2>().val());
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:266$ternary$117 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:266$logic_or$113 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:267$ternary$115 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:267$ternary$114 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:265$shr$112 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:265$add$111 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:260$add$109 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$108 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$107
	p_magnitude = (logic_or<1>(p_gz__s4.curr, p_tiny__s4.curr) ? value<33>{0u,0u} : (p_saturate__s4.curr ? (p_gs__s4.curr ? value<33>{0x80000000u,0u} : value<33>{0x7fffffffu,0u}) : shr_uu<34>(add_uu<34>(add_uu<25>(value<1>{0u}.concat(p_base__s4.curr).val(), value<11>{0u}.concat(add_uu<26>(add_uu<26>(value<6>{0u}.concat(p_plo__s4.curr).val(), p_phi__s4.curr.concat(value<6>{0u}).val()), value<26>{0x800u}).slice<25,12>()).val()).concat(value<9>{0u}).val(), p_round__s4.curr), p_shift__s4.curr).slice<32,0>().val()));
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:334$add$215 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:338$ternary$214 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:334$add$213 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:337$ternary$212 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:334$add$211 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:336$ternary$210 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:334$add$209 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:335$ternary$208 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:334$ternary$207
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_334_24_add_24_215__Y = add_uu<32>(add_uu<32>(add_uu<32>(add_uu<32>((i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_333_24_ternary_24_206__Y.slice<0>().val() ? value<32>{0x2c5c86u} : value<32>{0u}), (i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_333_24_ternary_24_206__Y.slice<1>().val() ? value<32>{0x58b90cu} : value<32>{0u})), (i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_333_24_ternary_24_206__Y.slice<2>().val() ? value<32>{0xb17218u} : value<32>{0u})), (i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_333_24_ternary_24_206__Y.slice<3>().val() ? value<32>{0x162e430u} : value<32>{0u})), (i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_333_24_ternary_24_206__Y.slice<4>().val() ? value<32>{0x2c5c860u} : value<32>{0u}));
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122$ternary$17 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122$eq$13 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122$sub$15 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122$add$14 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:123$sub$16
	p_z__comb = (eq_uu<1>(p_mode, value<2>{0x2u}) ? sub_ss<36>(add_ss<36>(p_ln__abs__g, p_u__comb), p_ref__lse) : sub_ss<36>(p_u__comb, p_ref__lse));
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:170.23-170.28
	// memory \loge1 read port 0
	auto tmp_0 = memory_index(p_z__s1.curr.slice<15,8>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_0.valid && "out of bounds read");
	if(tmp_0.valid) {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_170_24_memrd_24_37_24__5c_loge1__DATA = memory_p_loge1[tmp_0.index];
	} else {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_170_24_memrd_24_37_24__5c_loge1__DATA = value<32> {};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:169.23-169.28
	// memory \loge0 read port 0
	auto tmp_1 = memory_index(p_z__s1.curr.slice<7,0>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_1.valid && "out of bounds read");
	if(tmp_1.valid) {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_169_24_memrd_24_36_24__5c_loge0__DATA = memory_p_loge0[tmp_1.index];
	} else {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_169_24_memrd_24_36_24__5c_loge0__DATA = value<32> {};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:172.23-172.28
	// memory \loge3 read port 0
	auto tmp_2 = memory_index(p_z__s1.curr.slice<31,24>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_2.valid && "out of bounds read");
	if(tmp_2.valid) {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_172_24_memrd_24_39_24__5c_loge3__DATA = memory_p_loge3[tmp_2.index];
	} else {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_172_24_memrd_24_39_24__5c_loge3__DATA = value<32> {};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:171.23-171.28
	// memory \loge2 read port 0
	auto tmp_3 = memory_index(p_z__s1.curr.slice<23,16>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_3.valid && "out of bounds read");
	if(tmp_3.valid) {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_171_24_memrd_24_38_24__5c_loge2__DATA = memory_p_loge2[tmp_3.index];
	} else {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_171_24_memrd_24_38_24__5c_loge2__DATA = value<32> {};
	}
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317$ternary$137 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:316$reduce_or$135 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317$add$136 $procmux$274 $procmux$262
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_ternary_24_137__Y = (reduce_or<1>(p_ln__acc__in.slice<35,32>().val()) ? add_uu<6>(value<6>{0x20u}, value<1>{0u}.concat(value<1>{0u}).concat(value<1>{0u}).concat(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_240__Y).concat((i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_240__Y ? value<30>{0u}.concat(p_ln__acc__in.slice<35,34>()).val() : i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_u_5b_31_3a_0_5d__24_238).slice<1>()).val()) : value<1>{0u}.concat(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_110_24_reduce__or_24_248__Y.concat(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_111_24_reduce__or_24_251__Y).concat(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_112_24_reduce__or_24_254__Y).concat(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_257__Y).concat((i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_257__Y ? value<2>{0u}.concat(i_procmux_24_265__Y.slice<31,2>()).val() : i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_255).slice<1>())).val());
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:229$sub$52 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:229$ternary$51 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:229$eq$50
	p_shift__s3 = sub_ss<11>((eq_uu<1>(p_m__s3.curr, value<2>{0x2u}) ? value<11>{0x8u} : value<11>{0u}), p_k__s3.curr.slice<9>().concat(p_k__s3.curr).val());
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:269$ternary$121 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:263$eq$110 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:269$extend$120 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:270$add$118
	p_exp__shifted = (eq_uu<1>(p_m__s4.curr, value<2>{0x2u}) ? pos_u<34>(p_magnitude.slice<31,0>().val()) : value<10>{0u}.concat(add_uu<34>(value<1>{0u}.concat(p_magnitude).val(), value<34>{0x200u,0u}).slice<33,10>()).val()).slice<31,0>().val();
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:173$add$42 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:173$add$41 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:173$add$40
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_173_24_add_24_42__Y = add_uu<32>(add_uu<32>(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_169_24_memrd_24_36_24__5c_loge0__DATA, i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_170_24_memrd_24_37_24__5c_loge1__DATA), add_uu<32>(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_171_24_memrd_24_38_24__5c_loge2__DATA, i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_172_24_memrd_24_39_24__5c_loge3__DATA));
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:200.36-200.44
	// memory \exp2_rom read port 0
	auto tmp_4 = memory_index(p_f__s2.curr.slice<21,12>().val(), 0, 1024);
	CXXRTL_ASSERT(tmp_4.valid && "out of bounds read");
	if(tmp_4.valid) {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_200_24_memrd_24_47_24__5c_exp2__rom__DATA = memory_p_exp2__rom[tmp_4.index];
	} else {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_200_24_memrd_24_47_24__5c_exp2__rom__DATA = value<38> {};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:324.33-324.39
	// memory \ln_rom read port 0
	auto tmp_5 = memory_index(p_ln__norm1.curr.slice<30,21>().val(), 0, 1024);
	CXXRTL_ASSERT(tmp_5.valid && "out of bounds read");
	if(tmp_5.valid) {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_324_24_memrd_24_142_24__5c_ln__rom__DATA = memory_p_ln__rom[tmp_5.index];
	} else {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_324_24_memrd_24_142_24__5c_ln__rom__DATA = value<36> {};
	}
	// cells $procdff$834 $procmux$758 $procmux$755
	if (posedge_p_clk) {
		p_clear__pipe.next = (p_rst ? value<4>{0u} : (p_stall ? p_clear__pipe.curr : p_clear__pipe.curr.slice<2,0>().concat(p_clear__acc).val()));
	}
	// cells $procdff$833 $procmux$716 $procmux$713 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:127$ternary$21 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:127$lt$18 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:128$ternary$20 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:128$gt$19
	if (posedge_p_clk) {
		p_z__s1.next = (p_rst ? value<32>{0u} : (p_stall ? p_z__s1.curr : (lt_ss<1>(p_z__comb, value<36>{0xf8000000u,0xfu}) ? value<32>{0xf8000000u} : (gt_ss<1>(p_z__comb, value<36>{0x2000000u,0u}) ? value<32>{0x2000000u} : p_z__comb.slice<31,0>().val()))));
	}
	// cells $procdff$832 $procmux$721 $procmux$718 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:153$logic_and$29 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:153$eq$28
	if (posedge_p_clk) {
		p_gz__s1.next = (p_rst ? value<1>{0u} : (p_stall ? p_gz__s1.curr : logic_and<1>(eq_uu<1>(p_mode, value<2>{0x2u}), p_g__zero)));
	}
	// cells $procdff$831 $procmux$726 $procmux$723
	if (posedge_p_clk) {
		p_gs__s1.next = (p_rst ? value<1>{0u} : (p_stall ? p_gs__s1.curr : p_g__sign));
	}
	// cells $procdff$830 $procmux$731 $procmux$728
	if (posedge_p_clk) {
		p_neg__s1.next = (p_rst ? value<1>{0u} : (p_stall ? p_neg__s1.curr : p_op__neg));
	}
	// cells $procdff$828 $procmux$741 $procmux$738 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:149$logic_and$27 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:149$ne$26
	if (posedge_p_clk) {
		p_v__s1.next = (p_rst ? value<1>{0u} : (p_stall ? p_v__s1.curr : logic_and<1>(p_in__valid, reduce_bool<1>(p_mode))));
	}
	// cells $procdff$827 $procmux$753 $procmux$750 $procmux$748 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:157$ternary$32 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:157$logic_and$31 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:157$eq$30 $procmux$745 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:158$logic_and$34 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:158$eq$33 $procmux$743 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:159$gt$35
	if (posedge_p_clk) {
		p_max__u.next = (p_rst ? value<34>{0u,0x2u} : (p_stall ? p_max__u.curr : (p_clear__acc ? (logic_and<1>(p_in__valid, logic_not<1>(p_mode)) ? p_u__comb : value<34>{0u,0x2u}) : (logic_and<1>(p_in__valid, logic_not<1>(p_mode)) ? (gt_ss<1>(p_u__comb, p_max__u.curr) ? i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_121_24_ternary_24_12__Y : p_max__u.curr) : p_max__u.curr))));
	}
	// cells $procdff$825 $procmux$686 $procmux$683
	if (posedge_p_clk) {
		p_k__s2.next = (p_rst ? p_k__s2.curr : (p_stall ? p_k__s2.curr : i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_173_24_add_24_42__Y.slice<31,22>().val()));
	}
	// cells $procdff$824 $procmux$691 $procmux$688
	if (posedge_p_clk) {
		p_gz__s2.next = (p_rst ? p_gz__s2.curr : (p_stall ? p_gz__s2.curr : p_gz__s1.curr));
	}
	// cells $procdff$822 $procmux$701 $procmux$698
	if (posedge_p_clk) {
		p_neg__s2.next = (p_rst ? p_neg__s2.curr : (p_stall ? p_neg__s2.curr : p_neg__s1.curr));
	}
	// cells $procdff$821 $procmux$706 $procmux$703
	if (posedge_p_clk) {
		p_m__s2.next = (p_rst ? p_m__s2.curr : (p_stall ? p_m__s2.curr : p_m__s1.curr));
	}
	// cells $procdff$820 $procmux$711 $procmux$708
	if (posedge_p_clk) {
		p_v__s2.next = (p_rst ? value<1>{0u} : (p_stall ? p_v__s2.curr : p_v__s1.curr));
	}
	// cells $procdff$819 $procmux$676
	if (posedge_p_clk) {
		p_exp__word__s3.next = (p_stall ? p_exp__word__s3.curr : i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_200_24_memrd_24_47_24__5c_exp2__rom__DATA);
	}
	// cells $procdff$818 $procmux$644 $procmux$641
	if (posedge_p_clk) {
		p_rem__s3.next = (p_rst ? p_rem__s3.curr : (p_stall ? p_rem__s3.curr : p_f__s2.curr.slice<11,0>().val()));
	}
	// cells $procdff$823 $procmux$696 $procmux$693
	if (posedge_p_clk) {
		p_gs__s2.next = (p_rst ? p_gs__s2.curr : (p_stall ? p_gs__s2.curr : p_gs__s1.curr));
	}
	// cells $procdff$826 $procmux$681 $procmux$678
	if (posedge_p_clk) {
		p_f__s2.next = (p_rst ? p_f__s2.curr : (p_stall ? p_f__s2.curr : i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_173_24_add_24_42__Y.slice<21,0>().val()));
	}
	// cells $procdff$829 $procmux$736 $procmux$733
	if (posedge_p_clk) {
		p_m__s1.next = (p_rst ? value<2>{0u} : (p_stall ? p_m__s1.curr : p_mode));
	}
	// cells $procdff$760 $procmux$481 $procmux$478
	if (posedge_p_clk) {
		p_ln__valid.next = (p_rst ? value<1>{0u} : (p_stall ? p_ln__valid.curr : p_ln__v3.curr));
	}
	// cells $procdff$761 $procmux$475 $procmux$472 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:379$add$219 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:344$add$145 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:343$add$144 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:343$add$143 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:379$add$218 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:339$ternary$217 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:339$neg$216
	if (posedge_p_clk) {
		p_lse__out.next = (p_rst ? value<34>{0u,0u} : (p_stall ? p_lse__out.curr : add_ss<34>(add_ss<34>(p_ln__max3.curr, (p_ln__exp3.curr.slice<5>().val() ? neg_s<32>(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_334_24_add_24_215__Y) : i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_334_24_add_24_215__Y)), value<10>{0u}.concat(add_uu<24>(value<1>{0u}.concat(p_ln__base3.curr).val(), value<11>{0u}.concat(add_uu<25>(add_uu<25>(value<6>{0u}.concat(p_ln__plo3.curr).val(), p_ln__phi3.curr.concat(value<6>{0u}).val()), value<25>{0x800u}).slice<24,12>()).val())).val())));
	}
	// cells $procdff$762 $procmux$469 $procmux$466
	if (posedge_p_clk) {
		p_ln__domain__error.next = (p_rst ? value<1>{0u} : (p_stall ? p_ln__domain__error.curr : p_ln__bad.curr.slice<2>().val()));
	}
	// cells $procdff$763 $procmux$463 $procmux$460 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:356$logic_and$179 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:356$ne$178
	if (posedge_p_clk) {
		p_ln__v1.next = (p_rst ? value<1>{0u} : (p_stall ? p_ln__v1.curr : logic_and<1>(p_ln__start, reduce_bool<1>(p_ln__acc__in))));
	}
	// cells $procdff$764 $procmux$457 $procmux$454
	if (posedge_p_clk) {
		p_ln__v2.next = (p_rst ? value<1>{0u} : (p_stall ? p_ln__v2.curr : p_ln__v1.curr));
	}
	// cells $procdff$765 $procmux$451 $procmux$448
	if (posedge_p_clk) {
		p_ln__v3.next = (p_rst ? value<1>{0u} : (p_stall ? p_ln__v3.curr : p_ln__v2.curr));
	}
	// cells $procdff$766 $procmux$445 $procmux$442
	if (posedge_p_clk) {
		p_ln__p1.next = (p_rst ? p_ln__p1.curr : (p_stall ? p_ln__p1.curr : i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_ternary_24_137__Y));
	}
	// cells $procdff$767 $procmux$439 $procmux$436 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:357$logic_and$181 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:357$eq$180
	if (posedge_p_clk) {
		p_ln__bad.next = (p_rst ? value<3>{0u} : (p_stall ? p_ln__bad.curr : p_ln__bad.curr.slice<1,0>().concat(logic_and<1>(p_ln__start, logic_not<1>(p_ln__acc__in))).val()));
	}
	// cells $procdff$768 $procmux$433 $procmux$430 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:319$shl$139 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:319$sub$138
	if (posedge_p_clk) {
		p_ln__norm1.next = (p_rst ? p_ln__norm1.curr : (p_stall ? p_ln__norm1.curr : shl_uu<36>(p_ln__acc__in, sub_uu<6>(value<6>{0x23u}, i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_ternary_24_137__Y)).slice<35,4>().val()));
	}
	// cells $procdff$769 $procmux$427 $procmux$424
	if (posedge_p_clk) {
		p_ln__max1.next = (p_rst ? p_ln__max1.curr : (p_stall ? p_ln__max1.curr : p_ln__max__in));
	}
	// cells $procdff$770 $procmux$421 $procmux$418
	if (posedge_p_clk) {
		p_ln__max2.next = (p_rst ? p_ln__max2.curr : (p_stall ? p_ln__max2.curr : p_ln__max1.curr));
	}
	// cells $procdff$771 $procmux$415 $procmux$412
	if (posedge_p_clk) {
		p_ln__max3.next = (p_rst ? p_ln__max3.curr : (p_stall ? p_ln__max3.curr : p_ln__max2.curr));
	}
	// cells $procdff$772 $procmux$409 $procmux$406 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:365$sub$182
	if (posedge_p_clk) {
		p_ln__exp2.next = (p_rst ? p_ln__exp2.curr : (p_stall ? p_ln__exp2.curr : sub_ss<7>(value<1>{0u}.concat(p_ln__p1.curr).val(), value<6>{0x16u}).slice<5,0>().val()));
	}
	// cells $procdff$773 $procmux$403 $procmux$400
	if (posedge_p_clk) {
		p_ln__exp3.next = (p_rst ? p_ln__exp3.curr : (p_stall ? p_ln__exp3.curr : p_ln__exp2.curr));
	}
	// cells $procdff$774 $procmux$397 $procmux$394
	if (posedge_p_clk) {
		p_ln__rem2.next = (p_rst ? p_ln__rem2.curr : (p_stall ? p_ln__rem2.curr : p_ln__norm1.curr.slice<20,9>().val()));
	}
	// cells $procdff$775 $procmux$391 $procmux$388
	if (posedge_p_clk) {
		p_ln__base3.next = (p_rst ? p_ln__base3.curr : (p_stall ? p_ln__base3.curr : p_ln__word2.curr.slice<35,13>().val()));
	}
	// cells $procdff$776 $procmux$385 $procmux$382 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:98$add$193 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:100$add$192 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:100$ternary$191 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:100$ternary$190 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:98$add$189 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:99$add$188 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:99$ternary$187 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:99$ternary$186 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:98$add$185 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:98$ternary$184 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:98$ternary$183
	if (posedge_p_clk) {
		p_ln__plo3.next = (p_rst ? p_ln__plo3.curr : (p_stall ? p_ln__plo3.curr : add_uu<19>(add_uu<19>(add_uu<19>((p_ln__rem2.curr.slice<0>().val() ? value<6>{0u}.concat(p_ln__word2.curr.slice<12,0>()).val() : value<19>{0u}), (p_ln__rem2.curr.slice<1>().val() ? value<5>{0u}.concat(p_ln__word2.curr.slice<12,0>()).concat(value<1>{0u}).val() : value<19>{0u})), add_uu<19>((p_ln__rem2.curr.slice<2>().val() ? value<4>{0u}.concat(p_ln__word2.curr.slice<12,0>()).concat(value<2>{0u}).val() : value<19>{0u}), (p_ln__rem2.curr.slice<3>().val() ? value<3>{0u}.concat(p_ln__word2.curr.slice<12,0>()).concat(value<3>{0u}).val() : value<19>{0u}))), add_uu<19>((p_ln__rem2.curr.slice<4>().val() ? value<2>{0u}.concat(p_ln__word2.curr.slice<12,0>()).concat(value<4>{0u}).val() : value<19>{0u}), (p_ln__rem2.curr.slice<5>().val() ? value<1>{0u}.concat(p_ln__word2.curr.slice<12,0>()).concat(value<5>{0u}).val() : value<19>{0u})))));
	}
	// cells $procdff$777 $procmux$379 $procmux$376 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:98$add$204 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:100$add$203 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:100$ternary$202 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:100$ternary$201 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:98$add$200 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:99$add$199 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:99$ternary$198 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:99$ternary$197 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:98$add$196 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:98$ternary$195 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:98$ternary$194
	if (posedge_p_clk) {
		p_ln__phi3.next = (p_rst ? p_ln__phi3.curr : (p_stall ? p_ln__phi3.curr : add_uu<19>(add_uu<19>(add_uu<19>((p_ln__rem2.curr.slice<6>().val() ? value<6>{0u}.concat(p_ln__word2.curr.slice<12,0>()).val() : value<19>{0u}), (p_ln__rem2.curr.slice<7>().val() ? value<5>{0u}.concat(p_ln__word2.curr.slice<12,0>()).concat(value<1>{0u}).val() : value<19>{0u})), add_uu<19>((p_ln__rem2.curr.slice<8>().val() ? value<4>{0u}.concat(p_ln__word2.curr.slice<12,0>()).concat(value<2>{0u}).val() : value<19>{0u}), (p_ln__rem2.curr.slice<9>().val() ? value<3>{0u}.concat(p_ln__word2.curr.slice<12,0>()).concat(value<3>{0u}).val() : value<19>{0u}))), add_uu<19>((p_ln__rem2.curr.slice<10>().val() ? value<2>{0u}.concat(p_ln__word2.curr.slice<12,0>()).concat(value<4>{0u}).val() : value<19>{0u}), (p_ln__rem2.curr.slice<11>().val() ? value<1>{0u}.concat(p_ln__word2.curr.slice<12,0>()).concat(value<5>{0u}).val() : value<19>{0u})))));
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:346.5-381.8
	// cell $procdff$778
	if (posedge_p_clk) {
		p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e__24_result.next = value<19>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:346.5-381.8
	// cell $procdff$779
	if (posedge_p_clk) {
		p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e_s.next = value<13>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:346.5-381.8
	// cell $procdff$780
	if (posedge_p_clk) {
		p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e_r.next = value<6>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:346.5-381.8
	// cell $procdff$781
	if (posedge_p_clk) {
		p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e__24_result.next = value<19>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:346.5-381.8
	// cell $procdff$782
	if (posedge_p_clk) {
		p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e_s.next = value<13>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:346.5-381.8
	// cell $procdff$783
	if (posedge_p_clk) {
		p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e_r.next = value<6>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:346.5-381.8
	// cell $procdff$784
	if (posedge_p_clk) {
		p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:346.5-381.8
	// cell $procdff$785
	if (posedge_p_clk) {
		p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_k__in.next = value<6>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:346.5-381.8
	// cell $procdff$786
	if (posedge_p_clk) {
		p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_ka.next = value<6>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:346.5-381.8
	// cell $procdff$787
	if (posedge_p_clk) {
		p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_acc__k.next = value<32>{0u};
	}
	// cells $procdff$788 $procmux$483
	if (posedge_p_clk) {
		p_ln__word2.next = (p_stall ? p_ln__word2.curr : i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_324_24_memrd_24_142_24__5c_ln__rom__DATA);
	}
	// cells $procdff$789 $procmux$513 $procmux$510
	if (posedge_p_clk) {
		p_out__valid.next = (p_rst ? value<1>{0u} : (p_stall ? p_out__valid.curr : p_v__s4.curr));
	}
	// cells $procdff$790 $procmux$508 $procmux$505
	if (posedge_p_clk) {
		p_out__mode.next = (p_rst ? value<2>{0u} : (p_stall ? p_out__mode.curr : p_m__s4.curr));
	}
	// cells $procdff$791 $procmux$503 $procmux$500
	if (posedge_p_clk) {
		p_out__op__neg.next = (p_rst ? value<1>{0u} : (p_stall ? p_out__op__neg.curr : p_neg__s4.curr));
	}
	// cells $procdff$792 $procmux$498 $procmux$495 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:274$ternary$126 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:274$logic_and$124 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:274$eq$123 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:274$neg$125
	if (posedge_p_clk) {
		p_term__grad.next = (p_rst ? value<32>{0u} : (p_stall ? p_term__grad.curr : (logic_and<1>(eq_uu<1>(p_m__s4.curr, value<2>{0x2u}), p_gs__s4.curr) ? neg_s<32>(p_exp__shifted) : p_exp__shifted)));
	}
	// cells $procdff$793 $procmux$493 $procmux$490 $procmux$488 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:291$ternary$131 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:291$logic_and$130 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:291$eq$129 $procmux$485 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:292$logic_and$133 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:292$eq$132 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:293$add$134
	if (posedge_p_clk) {
		p_sum__full.next = (p_rst ? value<46>{0u,0u} : (p_stall ? p_sum__full.curr : (p_clear__pipe.curr.slice<3>().val() ? (logic_and<1>(p_v__s4.curr, eq_uu<1>(p_m__s4.curr, value<2>{0x1u})) ? value<13>{0u}.concat(p_magnitude).val() : value<46>{0u,0u}) : (logic_and<1>(p_v__s4.curr, eq_uu<1>(p_m__s4.curr, value<2>{0x1u})) ? add_uu<46>(p_sum__full.curr, p_magnitude) : p_sum__full.curr))));
	}
	// cells $procdff$794 $procmux$639 $procmux$636
	if (posedge_p_clk) {
		p_v__s4.next = (p_rst ? value<1>{0u} : (p_stall ? p_v__s4.curr : p_v__s3.curr));
	}
	// cells $procdff$795 $procmux$633 $procmux$630
	if (posedge_p_clk) {
		p_m__s4.next = (p_rst ? p_m__s4.curr : (p_stall ? p_m__s4.curr : p_m__s3.curr));
	}
	// cells $procdff$796 $procmux$627 $procmux$624
	if (posedge_p_clk) {
		p_neg__s4.next = (p_rst ? p_neg__s4.curr : (p_stall ? p_neg__s4.curr : p_neg__s3.curr));
	}
	// cells $procdff$797 $procmux$621 $procmux$618
	if (posedge_p_clk) {
		p_gs__s4.next = (p_rst ? p_gs__s4.curr : (p_stall ? p_gs__s4.curr : p_gs__s3.curr));
	}
	// cells $procdff$798 $procmux$615 $procmux$612
	if (posedge_p_clk) {
		p_gz__s4.next = (p_rst ? p_gz__s4.curr : (p_stall ? p_gz__s4.curr : p_gz__s3.curr));
	}
	// cells $procdff$799 $procmux$609 $procmux$606 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:246$ternary$75 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:246$le$73 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:246$extend$74
	if (posedge_p_clk) {
		p_shift__s4.next = (p_rst ? p_shift__s4.curr : (p_stall ? p_shift__s4.curr : (le_ss<1>(p_shift__s3, value<32>{0u}) ? value<32>{0u} : pos_u<32>(p_shift__s3.slice<5,0>().val())).slice<5,0>().val()));
	}
	// cells $procdff$800 $procmux$603 $procmux$600 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:247$ternary$80 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:247$le$76 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:247$shl$78 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:247$sub$77
	if (posedge_p_clk) {
		p_round__s4.next = (p_rst ? p_round__s4.curr : (p_stall ? p_round__s4.curr : (le_ss<1>(p_shift__s3, value<32>{0u}) ? value<34>{0u,0u} : shl_uu<34>(value<34>{0x1u,0u}, sub_uu<6>(p_shift__s3.slice<5,0>().val(), value<1>{0x1u})))));
	}
	// cells $procdff$801 $procmux$597 $procmux$594 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:248$gt$81
	if (posedge_p_clk) {
		p_tiny__s4.next = (p_rst ? p_tiny__s4.curr : (p_stall ? p_tiny__s4.curr : gt_ss<1>(p_shift__s3, value<32>{0x21u})));
	}
	// cells $procdff$802 $procmux$591 $procmux$588 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:249$logic_and$84 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:249$ge$83 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:249$eq$82
	if (posedge_p_clk) {
		p_saturate__s4.next = (p_rst ? p_saturate__s4.curr : (p_stall ? p_saturate__s4.curr : logic_and<1>(eq_uu<1>(p_m__s3.curr, value<2>{0x2u}), ge_ss<1>(p_k__s3.curr, value<32>{0x7u}))));
	}
	// cells $procdff$803 $procmux$585 $procmux$582
	if (posedge_p_clk) {
		p_base__s4.next = (p_rst ? p_base__s4.curr : (p_stall ? p_base__s4.curr : p_exp__word__s3.curr.slice<37,14>().val()));
	}
	// cells $procdff$804 $procmux$579 $procmux$576 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:88$add$95 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:90$add$94 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:90$ternary$93 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:90$ternary$92 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:88$add$91 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:89$add$90 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:89$ternary$89 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:89$ternary$88 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:88$add$87 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:88$ternary$86 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:88$ternary$85
	if (posedge_p_clk) {
		p_plo__s4.next = (p_rst ? p_plo__s4.curr : (p_stall ? p_plo__s4.curr : add_uu<20>(add_uu<20>(add_uu<20>((p_rem__s3.curr.slice<0>().val() ? value<6>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).val() : value<20>{0u}), (p_rem__s3.curr.slice<1>().val() ? value<5>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).concat(value<1>{0u}).val() : value<20>{0u})), add_uu<20>((p_rem__s3.curr.slice<2>().val() ? value<4>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).concat(value<2>{0u}).val() : value<20>{0u}), (p_rem__s3.curr.slice<3>().val() ? value<3>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).concat(value<3>{0u}).val() : value<20>{0u}))), add_uu<20>((p_rem__s3.curr.slice<4>().val() ? value<2>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).concat(value<4>{0u}).val() : value<20>{0u}), (p_rem__s3.curr.slice<5>().val() ? value<1>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).concat(value<5>{0u}).val() : value<20>{0u})))));
	}
	// cells $procdff$805 $procmux$573 $procmux$570 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:88$add$106 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:90$add$105 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:90$ternary$104 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:90$ternary$103 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:88$add$102 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:89$add$101 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:89$ternary$100 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:89$ternary$99 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:88$add$98 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:88$ternary$97 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:88$ternary$96
	if (posedge_p_clk) {
		p_phi__s4.next = (p_rst ? p_phi__s4.curr : (p_stall ? p_phi__s4.curr : add_uu<20>(add_uu<20>(add_uu<20>((p_rem__s3.curr.slice<6>().val() ? value<6>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).val() : value<20>{0u}), (p_rem__s3.curr.slice<7>().val() ? value<5>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).concat(value<1>{0u}).val() : value<20>{0u})), add_uu<20>((p_rem__s3.curr.slice<8>().val() ? value<4>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).concat(value<2>{0u}).val() : value<20>{0u}), (p_rem__s3.curr.slice<9>().val() ? value<3>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).concat(value<3>{0u}).val() : value<20>{0u}))), add_uu<20>((p_rem__s3.curr.slice<10>().val() ? value<2>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).concat(value<4>{0u}).val() : value<20>{0u}), (p_rem__s3.curr.slice<11>().val() ? value<1>{0u}.concat(p_exp__word__s3.curr.slice<13,0>()).concat(value<5>{0u}).val() : value<20>{0u})))));
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:237.5-254.8
	// cell $procdff$806
	if (posedge_p_clk) {
		p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e__24_result.next = value<20>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:237.5-254.8
	// cell $procdff$807
	if (posedge_p_clk) {
		p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e_s.next = value<14>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:237.5-254.8
	// cell $procdff$808
	if (posedge_p_clk) {
		p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e_r.next = value<6>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:237.5-254.8
	// cell $procdff$809
	if (posedge_p_clk) {
		p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e__24_result.next = value<20>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:237.5-254.8
	// cell $procdff$810
	if (posedge_p_clk) {
		p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e_s.next = value<14>{0u};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:237.5-254.8
	// cell $procdff$811
	if (posedge_p_clk) {
		p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e_r.next = value<6>{0u};
	}
	// cells $procdff$812 $procmux$674 $procmux$671
	if (posedge_p_clk) {
		p_v__s3.next = (p_rst ? value<1>{0u} : (p_stall ? p_v__s3.curr : p_v__s2.curr));
	}
	// cells $procdff$813 $procmux$669 $procmux$666
	if (posedge_p_clk) {
		p_m__s3.next = (p_rst ? p_m__s3.curr : (p_stall ? p_m__s3.curr : p_m__s2.curr));
	}
	// cells $procdff$814 $procmux$664 $procmux$661
	if (posedge_p_clk) {
		p_neg__s3.next = (p_rst ? p_neg__s3.curr : (p_stall ? p_neg__s3.curr : p_neg__s2.curr));
	}
	// cells $procdff$815 $procmux$659 $procmux$656
	if (posedge_p_clk) {
		p_gs__s3.next = (p_rst ? p_gs__s3.curr : (p_stall ? p_gs__s3.curr : p_gs__s2.curr));
	}
	// cells $procdff$816 $procmux$654 $procmux$651
	if (posedge_p_clk) {
		p_gz__s3.next = (p_rst ? p_gz__s3.curr : (p_stall ? p_gz__s3.curr : p_gz__s2.curr));
	}
	// cells $procdff$817 $procmux$649 $procmux$646
	if (posedge_p_clk) {
		p_k__s3.next = (p_rst ? p_k__s3.curr : (p_stall ? p_k__s3.curr : p_k__s2.curr));
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:272.22-272.51
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:272$add$122
	p_sum__acc = add_uu<36>(p_sum__full.curr.slice<45,10>().val(), p_sum__full.curr.slice<9>().val());
	return converged;
}

void p_eml__fused__signed4__lane::debug_eval() {
	value<32> i_procmux_24_271__Y;
	value<32> i_procmux_24_268__Y;
	value<32> i_procmux_24_265__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.24-113.31
	value<1> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_257__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:318.40-318.45
	value<32> i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_255;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:112.24-112.31
	value<1> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_112_24_reduce__or_24_254__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:318.40-318.45
	value<32> i_2_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_252;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:111.24-111.32
	value<1> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_111_24_reduce__or_24_251__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:318.40-318.45
	value<32> i_1_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_249;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:110.24-110.33
	value<1> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_110_24_reduce__or_24_248__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.24-113.31
	value<1> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_240__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317.42-317.47
	value<32> i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_u_5b_31_3a_0_5d__24_238;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:172.23-172.28
	value<32> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_172_24_memrd_24_39_24__5c_loge3__DATA;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:171.23-171.28
	value<32> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_171_24_memrd_24_38_24__5c_loge2__DATA;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:170.23-170.28
	value<32> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_170_24_memrd_24_37_24__5c_loge1__DATA;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:169.23-169.28
	value<32> i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_169_24_memrd_24_36_24__5c_loge0__DATA;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:110.24-110.33
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:110$reduce_or$248
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_110_24_reduce__or_24_248__Y = reduce_or<1>(p_ln__acc__in.slice<31,16>().val());
	// \full_case: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:110.39-110.47|hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:110.35-110.61
	// cell $procmux$271
	i_procmux_24_271__Y = (i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_110_24_reduce__or_24_248__Y ? value<16>{0u}.concat(p_ln__acc__in.slice<31,16>()).val() : p_ln__acc__in.slice<31,0>().val());
	// connection
	i_1_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_249 = i_procmux_24_271__Y;
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:111.24-111.32
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:111$reduce_or$251
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_111_24_reduce__or_24_251__Y = reduce_or<1>(i_1_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_249.slice<15,8>().val());
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$108 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$107
	p_interp__sum = add_uu<26>(add_uu<26>(value<6>{0u}.concat(p_plo__s4.curr).val(), p_phi__s4.curr.concat(value<6>{0u}).val()), value<26>{0x800u});
	// \full_case: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:111.39-111.47|hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:111.35-111.60
	// cell $procmux$268
	i_procmux_24_268__Y = (i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_111_24_reduce__or_24_251__Y ? value<8>{0u}.concat(i_procmux_24_271__Y.slice<31,8>()).val() : i_1_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_249);
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:260$add$109 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$108 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$107
	p_mant__q1__23 = add_uu<25>(value<1>{0u}.concat(p_base__s4.curr).val(), value<11>{0u}.concat(p_interp__sum.slice<25,12>()).val());
	// connection
	i_2_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_252 = i_procmux_24_268__Y;
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:260$add$109 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$108 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$107
	p_base__q32 = p_mant__q1__23.concat(value<9>{0u}).val();
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:112.24-112.31
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:112$reduce_or$254
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_112_24_reduce__or_24_254__Y = reduce_or<1>(i_2_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_252.slice<7,4>().val());
	// connection
	i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_u_5b_31_3a_0_5d__24_238 = value<28>{0u}.concat(p_ln__acc__in.slice<35,32>()).val();
	// \full_case: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:112.39-112.47|hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:112.35-112.60
	// cell $procmux$265
	i_procmux_24_265__Y = (i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_112_24_reduce__or_24_254__Y ? value<4>{0u}.concat(i_procmux_24_268__Y.slice<31,4>()).val() : i_2_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_252);
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:265$shr$112 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:265$add$111 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:260$add$109 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$108 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$107
	p_rounded = shr_uu<34>(add_uu<34>(p_base__q32, p_round__s4.curr), p_shift__s4.curr);
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.24-113.31
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113$reduce_or$240
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_240__Y = reduce_or<1>(i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_u_5b_31_3a_0_5d__24_238.slice<3,2>().val());
	// connection
	i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_255 = i_procmux_24_265__Y;
	// connection
	p_u__comb = (p_op__neg ? sub_ss<34>(p_w__in, p_x__in) : add_ss<34>(p_w__in, p_x__in));
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.24-113.31
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113$reduce_or$257
	i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_257__Y = reduce_or<1>(i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_255.slice<3,2>().val());
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:266$ternary$117 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:266$logic_or$113 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:267$ternary$115 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:267$ternary$114 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:265$shr$112 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:265$add$111 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:260$add$109 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$108 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259$add$107
	p_magnitude = (logic_or<1>(p_gz__s4.curr, p_tiny__s4.curr) ? value<33>{0u,0u} : (p_saturate__s4.curr ? (p_gs__s4.curr ? value<33>{0x80000000u,0u} : value<33>{0x7fffffffu,0u}) : p_rounded.slice<32,0>().val()));
	// \full_case: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.39-113.47|hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.35-113.60
	// cell $procmux$274
	p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_3_2e__24_result = value<1>{0u}.concat(value<1>{0u}).concat(value<1>{0u}).concat(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_240__Y).concat((i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_240__Y ? value<30>{0u}.concat(p_ln__acc__in.slice<35,34>()).val() : i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_u_5b_31_3a_0_5d__24_238).slice<1>()).val();
	// \full_case: 1
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.39-113.47|hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:113.35-113.60
	// cell $procmux$262
	p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_4_2e__24_result = i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_110_24_reduce__or_24_248__Y.concat(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_111_24_reduce__or_24_251__Y).concat(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_112_24_reduce__or_24_254__Y).concat(i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_257__Y).concat((i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_113_24_reduce__or_24_257__Y ? value<2>{0u}.concat(i_procmux_24_265__Y.slice<31,2>()).val() : i_3_5c_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u_5b_31_3a_0_5d__24_255).slice<1>()).val();
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:316.22-316.39
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:316$reduce_or$135
	p_high__bits = reduce_or<1>(p_ln__acc__in.slice<35,32>().val());
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:263.21-263.33
	// cell $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:263$eq$110
	p_backward = eq_uu<1>(p_m__s4.curr, value<2>{0x2u});
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122$ternary$17 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122$eq$13 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122$sub$15 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122$add$14 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:123$sub$16
	p_z__comb = (eq_uu<1>(p_mode, value<2>{0x2u}) ? sub_ss<36>(add_ss<36>(p_ln__abs__g, p_u__comb), p_ref__lse) : sub_ss<36>(p_u__comb, p_ref__lse));
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:170.23-170.28
	// memory \loge1 read port 0
	auto tmp_6 = memory_index(p_z__s1.curr.slice<15,8>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_6.valid && "out of bounds read");
	if(tmp_6.valid) {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_170_24_memrd_24_37_24__5c_loge1__DATA = memory_p_loge1[tmp_6.index];
	} else {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_170_24_memrd_24_37_24__5c_loge1__DATA = value<32> {};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:169.23-169.28
	// memory \loge0 read port 0
	auto tmp_7 = memory_index(p_z__s1.curr.slice<7,0>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_7.valid && "out of bounds read");
	if(tmp_7.valid) {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_169_24_memrd_24_36_24__5c_loge0__DATA = memory_p_loge0[tmp_7.index];
	} else {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_169_24_memrd_24_36_24__5c_loge0__DATA = value<32> {};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:172.23-172.28
	// memory \loge3 read port 0
	auto tmp_8 = memory_index(p_z__s1.curr.slice<31,24>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_8.valid && "out of bounds read");
	if(tmp_8.valid) {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_172_24_memrd_24_39_24__5c_loge3__DATA = memory_p_loge3[tmp_8.index];
	} else {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_172_24_memrd_24_39_24__5c_loge3__DATA = value<32> {};
	}
	// \src: hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:171.23-171.28
	// memory \loge2 read port 0
	auto tmp_9 = memory_index(p_z__s1.curr.slice<23,16>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_9.valid && "out of bounds read");
	if(tmp_9.valid) {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_171_24_memrd_24_38_24__5c_loge2__DATA = memory_p_loge2[tmp_9.index];
	} else {
		i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_171_24_memrd_24_38_24__5c_loge2__DATA = value<32> {};
	}
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:343$add$144 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:343$add$143
	p_ln__isum = add_uu<25>(add_uu<25>(value<6>{0u}.concat(p_ln__plo3.curr).val(), p_ln__phi3.curr.concat(value<6>{0u}).val()), value<25>{0x800u});
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:229$sub$52 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:229$ternary$51 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:229$eq$50
	p_shift__s3 = sub_ss<11>((eq_uu<1>(p_m__s3.curr, value<2>{0x2u}) ? value<11>{0x8u} : value<11>{0u}), p_k__s3.curr.slice<9>().concat(p_k__s3.curr).val());
	// connection
	p_le1 = i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_170_24_memrd_24_37_24__5c_loge1__DATA;
	// connection
	p_le0 = i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_169_24_memrd_24_36_24__5c_loge0__DATA;
	// connection
	p_le3 = i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_172_24_memrd_24_39_24__5c_loge3__DATA;
	// connection
	p_le2 = i_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_171_24_memrd_24_38_24__5c_loge2__DATA;
	// connection
	p_p__w = (p_high__bits ? add_uu<6>(value<6>{0x20u}, p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_3_2e__24_result) : value<1>{0u}.concat(p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_4_2e__24_result).val());
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:269$ternary$121 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:263$eq$110 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:269$extend$120 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:270$add$118
	p_exp__shifted = (p_backward ? pos_u<34>(p_magnitude.slice<31,0>().val()) : value<10>{0u}.concat(add_uu<34>(value<1>{0u}.concat(p_magnitude).val(), value<34>{0x200u,0u}).slice<33,10>()).val()).slice<31,0>().val();
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:344$add$145 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:343$add$144 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:343$add$143
	p_ln__frac = add_uu<24>(value<1>{0u}.concat(p_ln__base3.curr).val(), value<11>{0u}.concat(p_ln__isum.slice<24,12>()).val());
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:319$shl$139 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:319$sub$138
	p_normalized = shl_uu<36>(p_ln__acc__in, sub_uu<6>(value<6>{0x23u}, p_p__w));
	// connection
	p_norm__w = p_normalized.slice<35,4>().val();
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:274$ternary$126 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:274$logic_and$124 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:274$eq$123 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:274$neg$125
	p_signed__out = (logic_and<1>(eq_uu<1>(p_m__s4.curr, value<2>{0x2u}), p_gs__s4.curr) ? neg_s<32>(p_exp__shifted) : p_exp__shifted);
	// connection
	p_t__comb = add_uu<32>(add_uu<32>(p_le0, p_le1), add_uu<32>(p_le2, p_le3));
	// cells $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:127$ternary$21 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:127$lt$18 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:128$ternary$20 $hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:128$gt$19
	p_bounded__z = (lt_ss<1>(p_z__comb, value<36>{0xf8000000u,0xfu}) ? value<32>{0xf8000000u} : (gt_ss<1>(p_z__comb, value<36>{0x2000000u,0u}) ? value<32>{0x2000000u} : p_z__comb.slice<31,0>().val()));
}

CXXRTL_EXTREMELY_COLD
void p_eml__fused__signed4__lane::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "eml_fused_signed4_lane", metadata_map({
			{ "top", UINT64_C(1) },
			{ "src", "hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:29.1-382.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		static const value<32> const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u = value<32>{0u};
		items->add(path, "msb32$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:318$9.u", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:107.22-107.23\000", const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_u);
		static const value<32> const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_v = value<32>{0u};
		items->add(path, "msb32$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:318$9.v", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:106.22-106.23\000", const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e_v);
		static const value<5> const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e__24_result = value<5>{0u};
		items->add(path, "msb32$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:318$9.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:105.25-105.25\000", const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_9_2e__24_result);
		static const value<32> const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_u = value<32>{0u};
		items->add(path, "msb32$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317$8.u", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:107.22-107.23\000", const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_u);
		static const value<32> const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_v = value<32>{0u};
		items->add(path, "msb32$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317$8.v", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:106.22-106.23\000", const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e_v);
		static const value<5> const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e__24_result = value<5>{0u};
		items->add(path, "msb32$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317$8.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:105.25-105.25\000", const_p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_8_2e__24_result);
		items->add(path, "mul_k_ln2$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:379$7.acc_k", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:331.20-331.25\000", p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_acc__k, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul_k_ln2$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:379$7.ka", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:330.19-330.21\000", p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_ka, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul_k_ln2$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:379$7.k_in", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:329.28-329.32\000", p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e_k__in, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul_k_ln2$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:379$7.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:328.37-328.37\000", p_mul__k__ln2_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_379_24_7_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul13x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:374$6.r", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:96.22-96.23\000", p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e_r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul13x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:374$6.s", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:95.22-95.23\000", p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e_s, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul13x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:374$6.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:94.28-94.28\000", p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_374_24_6_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul13x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:373$5.r", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:96.22-96.23\000", p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e_r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul13x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:373$5.s", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:95.22-95.23\000", p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e_s, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul13x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:373$5.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:94.28-94.28\000", p_mul13x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_373_24_5_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "msb32$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:318$4.$result", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:105.25-105.25\000", debug_eval_outline, p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_318_24_4_2e__24_result);
		items->add(path, "msb32$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317$3.$result", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:105.25-105.25\000", debug_eval_outline, p_msb32_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_317_24_3_2e__24_result);
		items->add(path, "mul14x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:252$2.r", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:86.22-86.23\000", p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e_r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul14x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:252$2.s", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:85.22-85.23\000", p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e_s, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul14x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:252$2.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:84.28-84.28\000", p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_252_24_2_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul14x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:251$1.r", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:86.22-86.23\000", p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e_r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul14x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:251$1.s", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:85.22-85.23\000", p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e_s, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul14x6$func$hardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:251$1.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:84.28-84.28\000", p_mul14x6_24_func_24_hardware_2f_eml__training_2f_fused__lse__unit_2f_eml__fused__signed4__lane_2e_v_3a_251_24_1_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_frac", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:344.17-344.24\000", debug_eval_outline, p_ln__frac);
		items->add(path, "ln_isum", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:343.17-343.24\000", debug_eval_outline, p_ln__isum);
		items->add(path, "norm_w", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:320.17-320.23\000", debug_eval_outline, p_norm__w);
		items->add(path, "normalized", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:319.17-319.27\000", debug_eval_outline, p_normalized);
		items->add(path, "p_w", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:317.16-317.19\000", debug_eval_outline, p_p__w);
		items->add(path, "high_bits", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:316.10-316.19\000", debug_eval_outline, p_high__bits);
		items->add(path, "ln_phi3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:314.32-314.39\000", p_ln__phi3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_plo3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:314.23-314.30\000", p_ln__plo3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_base3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:313.23-313.31\000", p_ln__base3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_word2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:312.23-312.31\000", p_ln__word2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_rem2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:311.23-311.30\000", p_ln__rem2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_exp3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:310.32-310.39\000", p_ln__exp3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_exp2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:310.23-310.30\000", p_ln__exp2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_max3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:309.41-309.48\000", p_ln__max3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_max2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:309.32-309.39\000", p_ln__max2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_max1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:309.23-309.30\000", p_ln__max1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_norm1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:308.23-308.31\000", p_ln__norm1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_bad", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:307.15-307.21\000", p_ln__bad, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_p1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:306.23-306.28\000", p_ln__p1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_v3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:305.37-305.42\000", p_ln__v3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_v2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:305.30-305.35\000", p_ln__v2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_v1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:305.23-305.28\000", p_ln__v1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "signed_out", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:274.24-274.34\000", debug_eval_outline, p_signed__out);
		items->add(path, "sum_full", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:271.16-271.24\000", p_sum__full, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "exp_shifted", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:269.17-269.28\000", debug_eval_outline, p_exp__shifted);
		items->add(path, "magnitude", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:266.17-266.26\000", debug_eval_outline, p_magnitude);
		items->add(path, "rounded", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:265.17-265.24\000", debug_eval_outline, p_rounded);
		items->add(path, "base_q32", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:264.17-264.25\000", debug_eval_outline, p_base__q32);
		items->add(path, "backward", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:263.10-263.18\000", debug_eval_outline, p_backward);
		items->add(path, "mant_q1_23", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:260.17-260.27\000", debug_eval_outline, p_mant__q1__23);
		items->add(path, "interp_sum", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:259.17-259.27\000", debug_eval_outline, p_interp__sum);
		items->add(path, "phi_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:235.31-235.37\000", p_phi__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "plo_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:235.23-235.29\000", p_plo__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "base_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:234.23-234.30\000", p_base__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "saturate_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:233.18-233.29\000", p_saturate__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "tiny_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:233.9-233.16\000", p_tiny__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "round_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:232.16-232.24\000", p_round__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "shift_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:231.15-231.23\000", p_shift__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "shift_s3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:229.24-229.32\000", debug_eval_outline, p_shift__s3);
		items->add(path, "gz_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:228.38-228.43\000", p_gz__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "gs_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:228.31-228.36\000", p_gs__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "neg_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:228.23-228.29\000", p_neg__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "m_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:227.23-227.27\000", p_m__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "v_s4", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:226.23-226.27\000", p_v__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rem_s3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:207.23-207.29\000", p_rem__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "k_s3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:206.23-206.27\000", p_k__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "gz_s3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:205.38-205.43\000", p_gz__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "gs_s3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:205.31-205.36\000", p_gs__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "neg_s3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:205.23-205.29\000", p_neg__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "m_s3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:204.23-204.27\000", p_m__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "v_s3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:203.23-203.27\000", p_v__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "exp_word_s3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:198.16-198.27\000", p_exp__word__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "f_s2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:179.23-179.27\000", p_f__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "k_s2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:178.23-178.27\000", p_k__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "gz_s2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:177.38-177.43\000", p_gz__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "gs_s2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:177.31-177.36\000", p_gs__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "neg_s2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:177.23-177.29\000", p_neg__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "m_s2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:176.23-176.27\000", p_m__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "v_s2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:175.23-175.27\000", p_v__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "t_comb", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:173.24-173.30\000", debug_eval_outline, p_t__comb);
		items->add(path, "le3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:172.17-172.20\000", debug_eval_outline, p_le3);
		items->add(path, "le2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:171.17-171.20\000", debug_eval_outline, p_le2);
		items->add(path, "le1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:170.17-170.20\000", debug_eval_outline, p_le1);
		items->add(path, "le0", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:169.17-169.20\000", debug_eval_outline, p_le0);
		items->add(path, "z_s1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:137.23-137.27\000", p_z__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "gz_s1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:136.38-136.43\000", p_gz__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "gs_s1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:136.31-136.36\000", p_gs__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "neg_s1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:136.23-136.29\000", p_neg__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "m_s1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:135.23-135.27\000", p_m__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "v_s1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:134.23-134.27\000", p_v__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "clear_pipe", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:129.15-129.25\000", p_clear__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "bounded_z", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:127.24-127.33\000", debug_eval_outline, p_bounded__z);
		items->add(path, "z_comb", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:122.24-122.30\000", debug_eval_outline, p_z__comb);
		items->add(path, "u_comb", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:121.24-121.30\000", debug_eval_outline, p_u__comb);
		items->add(path, "ln_domain_error", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:62.16-62.31\000", p_ln__domain__error, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "stall", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:61.16-61.21\000", p_stall, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "lse_out", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:60.31-60.38\000", p_lse__out, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "ln_valid", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:59.31-59.39\000", p_ln__valid, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "ln_max_in", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:58.31-58.40\000", p_ln__max__in, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "ln_acc_in", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:57.31-57.40\000", p_ln__acc__in, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "ln_start", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:56.31-56.39\000", p_ln__start, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "sum_acc", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:53.31-53.38\000", p_sum__acc, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "max_u", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:52.31-52.36\000", p_max__u, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "term_grad", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:49.31-49.40\000", p_term__grad, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "out_op_neg", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:48.24-48.34\000", p_out__op__neg, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "out_mode", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:47.24-47.32\000", p_out__mode, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "out_valid", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:46.24-46.33\000", p_out__valid, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "ln_abs_g", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:43.31-43.39\000", p_ln__abs__g, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "ref_lse", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:42.31-42.38\000", p_ref__lse, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "w_in", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:41.31-41.35\000", p_w__in, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "x_in", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:40.31-40.35\000", p_x__in, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clear_acc", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:39.24-39.33\000", p_clear__acc, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "g_zero", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:38.24-38.30\000", p_g__zero, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "g_sign", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:37.24-37.30\000", p_g__sign, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "op_neg", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:36.24-36.30\000", p_op__neg, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "mode", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:35.24-35.28\000", p_mode, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "in_valid", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:34.24-34.32\000", p_in__valid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rst", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:31.24-31.27\000", p_rst, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:30.24-30.27\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "ln_rom", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:72.16-72.22\000", memory_p_ln__rom, 0);
		items->add(path, "exp2_rom", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:71.16-71.24\000", memory_p_exp2__rom, 0);
		items->add(path, "loge3", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:70.16-70.21\000", memory_p_loge3, 0);
		items->add(path, "loge2", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:69.16-69.21\000", memory_p_loge2, 0);
		items->add(path, "loge1", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:68.16-68.21\000", memory_p_loge1, 0);
		items->add(path, "loge0", "src\000shardware/eml_training/fused_lse_unit/eml_fused_signed4_lane.v:67.16-67.21\000", memory_p_loge0, 0);
	}
}

} // namespace cxxrtl_design

extern "C"
cxxrtl_toplevel cxxrtl_design_create() {
	return new _cxxrtl_toplevel { std::unique_ptr<cxxrtl_design::p_eml__fused__signed4__lane>(new cxxrtl_design::p_eml__fused__signed4__lane) };
}
