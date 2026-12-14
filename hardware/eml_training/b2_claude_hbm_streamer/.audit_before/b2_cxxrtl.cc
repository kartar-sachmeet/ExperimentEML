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

// \dynports: 1
// \top: 1
// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:150.1-245.10
struct p_eml__b2__channel : public module {
	// \hdlname: c c_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:33.26-33.33
	wire<1> p_c_2e_c__start;
	// \hdlname: c c_start_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:34.26-34.35
	wire<1> p_c_2e_c__start__h;
	// \hdlname: c c_done
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:35.26-35.32
	wire<1> p_c_2e_c__done;
	// \hdlname: c c_done_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:36.26-36.34
	wire<1> p_c_2e_c__done__h;
	// \hdlname: c c_we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:40.26-40.30
	wire<1> p_c_2e_c__we;
	// \hdlname: c c_wa
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:41.26-41.30
	wire<12> p_c_2e_c__wa;
	// \hdlname: c c_wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:42.26-42.30
	wire<256> p_c_2e_c__wd;
	// \hdlname: c obs_valid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:43.26-43.35
	wire<1> p_c_2e_obs__valid;
	// \hdlname: c obs_tile
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:44.26-44.34
	wire<6> p_c_2e_obs__tile;
	// \hdlname: c obs_beat
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:45.26-45.34
	wire<11> p_c_2e_obs__beat;
	// \hdlname: c obs_data
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:46.26-46.34
	wire<256> p_c_2e_obs__data;
	// \hdlname: c tiles_done
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:47.26-47.36
	wire<7> p_c_2e_tiles__done;
	// \hdlname: c n_busy
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:48.26-48.32
	wire<32> p_c_2e_n__busy;
	// \hdlname: c n_switch
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:49.26-49.34
	wire<32> p_c_2e_n__switch;
	// \hdlname: c n_stall_r
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:50.26-50.35
	wire<32> p_c_2e_n__stall__r;
	// \hdlname: c n_stall_w
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:51.26-51.35
	wire<32> p_c_2e_n__stall__w;
	// \hdlname: c n_warmup
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:52.26-52.34
	wire<32> p_c_2e_n__warmup;
	// \hdlname: c running
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:54.18-54.25
	wire<1> p_c_2e_running;
	// \hdlname: c act
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:54.27-54.30
	wire<1> p_c_2e_act;
	// \hdlname: c h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:54.32-54.33
	wire<1> p_c_2e_h;
	// \hdlname: c warm
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:54.35-54.39
	wire<1> p_c_2e_warm;
	// \hdlname: c t
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:55.18-55.19
	wire<7> p_c_2e_t;
	// \hdlname: c ti
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:56.18-56.20
	wire<6> p_c_2e_ti;
	// \hdlname: c k
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:57.18-57.19
	wire<12> p_c_2e_k;
	// \hdlname: c n
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:57.21-57.22
	wire<12> p_c_2e_n;
	// \hdlname: c md
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:58.18-58.20
	wire<2> p_c_2e_md;
	// \hdlname: c cc
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:59.18-59.20
	wire<10> p_c_2e_cc;
	// \hdlname: c p1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.18-61.20
	wire<1> p_c_2e_p1;
	// \hdlname: c p2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.22-61.24
	wire<1> p_c_2e_p2;
	// \hdlname: c h1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.26-61.28
	wire<1> p_c_2e_h1;
	// \hdlname: c h2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.30-61.32
	wire<1> p_c_2e_h2;
	// \hdlname: c z1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.34-61.36
	wire<1> p_c_2e_z1;
	// \hdlname: c z2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.38-61.40
	wire<1> p_c_2e_z2;
	// \hdlname: c m1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:62.18-62.20
	wire<2> p_c_2e_m1;
	// \hdlname: c m2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:62.22-62.24
	wire<2> p_c_2e_m2;
	// \hdlname: c k1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:63.18-63.20
	wire<11> p_c_2e_k1;
	// \hdlname: c k2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:63.22-63.24
	wire<11> p_c_2e_k2;
	// \hdlname: c t1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:64.18-64.20
	wire<6> p_c_2e_t1;
	// \hdlname: c t2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:64.22-64.24
	wire<6> p_c_2e_t2;
	// \hdlname: c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$659.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:77.30-77.30
	wire<256> p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e__24_result;
	// \hdlname: c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$659.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:78.24-78.25
	wire<256> p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e_x;
	// \hdlname: c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$659.j
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:79.17-79.18
	wire<32> p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e_j;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:85.29-85.29
	wire<256> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e__24_result;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:86.24-86.25
	wire<256> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_x;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.j
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:87.17-87.18
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_j;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.w
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.20-88.21
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_w;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.m
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.23-88.24
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_m;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.v
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.26-88.27
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_v;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.g
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.29-88.30
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_g;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.ag
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.32-88.34
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_ag;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.m1_
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.36-88.39
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_m1__;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.v1_
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.41-88.44
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_v1__;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.w1_
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.46-88.49
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_w1__;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$661.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_661_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$661.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_661_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$662.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_662_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$662.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_662_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$663.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_663_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$663.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_663_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$664.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_664_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$664.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_664_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$665.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_665_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$665.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_665_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$666.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_666_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$666.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_666_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$667.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_667_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$667.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_667_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$668.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_668_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$668.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_668_2e_x;
	// \hdlname: s run
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:92.30-92.33
	wire<1> p_s_2e_run;
	// \hdlname: s m_arid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:112.30-112.36
	wire<3> p_s_2e_m__arid;
	// \hdlname: s m_araddr
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:113.30-113.38
	wire<34> p_s_2e_m__araddr;
	// \hdlname: s m_arlen
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:114.30-114.37
	wire<8> p_s_2e_m__arlen;
	// \hdlname: s m_arvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:117.30-117.39
	wire<1> p_s_2e_m__arvalid;
	// \hdlname: s m_awaddr
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:127.30-127.38
	wire<34> p_s_2e_m__awaddr;
	// \hdlname: s m_awlen
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:128.30-128.37
	wire<8> p_s_2e_m__awlen;
	// \hdlname: s m_awvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:131.30-131.39
	wire<1> p_s_2e_m__awvalid;
	// \hdlname: s max_rd_out
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:144.30-144.40
	wire<4> p_s_2e_max__rd__out;
	// \hdlname: s err_r
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:150.15-150.20
	wire<2> p_s_2e_err__r;
	// \hdlname: s err_w
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:150.22-150.27
	wire<2> p_s_2e_err__w;
	// \hdlname: s rw_we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:179.19-179.24
	wire<1> p_s_2e_rw__we;
	// \hdlname: s rw_wa
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:180.19-180.24
	wire<12> p_s_2e_rw__wa;
	// \hdlname: s rw_wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:181.19-181.24
	wire<256> p_s_2e_rw__wd;
	// \hdlname: s r_tile
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:205.19-205.25
	wire<7> p_s_2e_r__tile;
	// \hdlname: s r_act
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:206.19-206.24
	wire<1> p_s_2e_r__act;
	// \hdlname: s r_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:206.26-206.29
	wire<1> p_s_2e_r__h;
	// \hdlname: s r_addr
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:207.19-207.25
	wire<34> p_s_2e_r__addr;
	// \hdlname: s r_rem
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:208.19-208.24
	wire<12> p_s_2e_r__rem;
	// \hdlname: s r_off
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:209.19-209.24
	wire<11> p_s_2e_r__off;
	// \hdlname: s rbs
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:210.19-210.22
	wire<4> p_s_2e_rbs;
	// \hdlname: s idbusy
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:213.19-213.25
	wire<8> p_s_2e_idbusy;
	// \hdlname: s idh
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:214.19-214.22
	wire<8> p_s_2e_idh;
	// \hdlname: s w_tile
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:218.19-218.25
	wire<7> p_s_2e_w__tile;
	// \hdlname: s w_act
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:219.19-219.24
	wire<1> p_s_2e_w__act;
	// \hdlname: s aw_cnt
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:220.19-220.25
	wire<16> p_s_2e_aw__cnt;
	// \hdlname: s b_cnt
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:220.27-220.32
	wire<16> p_s_2e_b__cnt;
	// \hdlname: s ir
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:232.20-232.22
	wire<32> p_s_2e_ir;
	// \hdlname: s iw
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:232.24-232.26
	wire<32> p_s_2e_iw;
	// \hdlname: s w_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:300.19-300.22
	wire<1> p_s_2e_w__h;
	// \hdlname: s w_addr
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:301.19-301.25
	wire<34> p_s_2e_w__addr;
	// \hdlname: s w_rem
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:302.19-302.24
	wire<12> p_s_2e_w__rem;
	// \hdlname: s w_off
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:303.19-303.24
	wire<11> p_s_2e_w__off;
	// \hdlname: s wbs
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:304.19-304.22
	wire<4> p_s_2e_wbs;
	// \hdlname: s wq_wp
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:308.19-308.24
	wire<3> p_s_2e_wq__wp;
	// \hdlname: s wq_rp
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:308.26-308.31
	wire<3> p_s_2e_wq__rp;
	// \hdlname: s wq_n
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:309.19-309.23
	wire<4> p_s_2e_wq__n;
	// \hdlname: s cl
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:311.19-311.21
	wire<8> p_s_2e_cl;
	// \hdlname: s coff
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:312.19-312.23
	wire<11> p_s_2e_coff;
	// \hdlname: s ch
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:313.19-313.21
	wire<1> p_s_2e_ch;
	// \hdlname: s ctl
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:313.23-313.26
	wire<1> p_s_2e_ctl;
	// \hdlname: s v1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:314.19-314.21
	wire<1> p_s_2e_v1;
	// \hdlname: s v2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:314.23-314.25
	wire<1> p_s_2e_v2;
	// \hdlname: s l1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:314.27-314.29
	wire<1> p_s_2e_l1;
	// \hdlname: s l2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:314.31-314.33
	wire<1> p_s_2e_l2;
	// \hdlname: s wf_wp
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:317.19-317.24
	wire<3> p_s_2e_wf__wp;
	// \hdlname: s wf_rp
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:317.26-317.31
	wire<3> p_s_2e_wf__rp;
	// \hdlname: s wf_n
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:318.19-318.23
	wire<4> p_s_2e_wf__n;
	// \hdlname: s idoff[0]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24
	wire<11> p_s_2e_idoff_5b_0_5d_;
	// \hdlname: s idoff[1]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24
	wire<11> p_s_2e_idoff_5b_1_5d_;
	// \hdlname: s idoff[2]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24
	wire<11> p_s_2e_idoff_5b_2_5d_;
	// \hdlname: s idoff[3]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24
	wire<11> p_s_2e_idoff_5b_3_5d_;
	// \hdlname: s idoff[4]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24
	wire<11> p_s_2e_idoff_5b_4_5d_;
	// \hdlname: s idoff[5]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24
	wire<11> p_s_2e_idoff_5b_5_5d_;
	// \hdlname: s idoff[6]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24
	wire<11> p_s_2e_idoff_5b_6_5d_;
	// \hdlname: s idoff[7]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24
	wire<11> p_s_2e_idoff_5b_7_5d_;
	// \hdlname: s rneed[0]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:211.19-211.24
	wire<12> p_s_2e_rneed_5b_0_5d_;
	// \hdlname: s rneed[1]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:211.19-211.24
	wire<12> p_s_2e_rneed_5b_1_5d_;
	// \hdlname: s rgot[0]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:212.19-212.23
	wire<12> p_s_2e_rgot_5b_0_5d_;
	// \hdlname: s rgot[1]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:212.19-212.23
	wire<12> p_s_2e_rgot_5b_1_5d_;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.9-170.39
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.9-170.39
	wire<34> i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.9-170.39
	wire<34> i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.42-170.73
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.42-170.73
	wire<12> i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.42-170.73
	wire<12> i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.9-171.39
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.9-171.39
	wire<34> i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.9-171.39
	wire<34> i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.42-171.73
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.42-171.73
	wire<12> i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.42-171.73
	wire<12> i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.9-172.36
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.9-172.36
	wire<2> i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.9-172.36
	wire<2> i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.42-172.70
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__ADDR;
	// \single_bit_vector: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.42-172.70
	wire<1> i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__DATA;
	// \single_bit_vector: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.42-172.70
	wire<1> i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349.17-349.83
	wire<3> i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349.17-349.83
	wire<21> i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349.17-349.83
	wire<21> i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367.27-367.51
	wire<3> i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367.27-367.51
	wire<257> i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367.27-367.51
	wire<257> i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__EN;
	// \hdlname: s rbuf col[3].u rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28
	wire<64> p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd;
	// \hdlname: s rbuf col[3].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18
	wire<64> p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN;
	// \hdlname: s rbuf col[2].u rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28
	wire<64> p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd;
	// \hdlname: s rbuf col[2].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18
	wire<64> p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN;
	// \hdlname: s rbuf col[1].u rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28
	wire<64> p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd;
	// \hdlname: s rbuf col[1].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18
	wire<64> p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN;
	// \hdlname: s rbuf col[0].u rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28
	wire<64> p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd;
	// \hdlname: s rbuf col[0].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18
	wire<64> p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN;
	// \hdlname: s wbuf col[3].u rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28
	wire<64> p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd;
	// \hdlname: s wbuf col[3].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18
	wire<64> p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN;
	// \hdlname: s wbuf col[2].u rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28
	wire<64> p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd;
	// \hdlname: s wbuf col[2].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18
	wire<64> p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN;
	// \hdlname: s wbuf col[1].u rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28
	wire<64> p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd;
	// \hdlname: s wbuf col[1].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18
	wire<64> p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN;
	// \hdlname: s wbuf col[0].u rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28
	wire<64> p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd;
	// \hdlname: s wbuf col[0].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18
	wire<64> p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:208.30-208.38
	/*output*/ value<32> p_n__warmup;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:207.30-207.39
	/*output*/ value<32> p_n__stall__w;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:206.30-206.39
	/*output*/ value<32> p_n__stall__r;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:205.30-205.38
	/*output*/ value<32> p_n__switch;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:204.30-204.36
	/*output*/ value<32> p_n__busy;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:203.30-203.40
	/*output*/ value<4> p_max__rd__out;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:202.30-202.33
	/*output*/ value<4> p_err;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:201.30-201.38
	/*output*/ value<256> p_obs__data;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:200.30-200.38
	/*output*/ value<11> p_obs__beat;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:199.30-199.38
	/*output*/ value<6> p_obs__tile;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:198.30-198.39
	/*output*/ value<1> p_obs__valid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:197.30-197.38
	/*output*/ value<1> p_m__bready;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:196.30-196.38
	/*input*/ value<1> p_m__bvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:195.30-195.37
	/*input*/ value<2> p_m__bresp;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:194.30-194.35
	/*input*/ value<3> p_m__bid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:193.30-193.38
	/*input*/ value<1> p_m__wready;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:192.30-192.38
	/*output*/ value<1> p_m__wvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:191.30-191.37
	/*output*/ value<1> p_m__wlast;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:190.31-190.38
	/*output*/ value<32> p_m__wstrb;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:189.30-189.37
	/*output*/ value<256> p_m__wdata;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:188.30-188.39
	/*input*/ value<1> p_m__awready;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:187.30-187.39
	/*output*/ value<1> p_m__awvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:186.30-186.39
	/*output*/ value<2> p_m__awburst;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:185.30-185.38
	/*output*/ value<3> p_m__awsize;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:184.30-184.37
	/*output*/ value<8> p_m__awlen;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:183.30-183.38
	/*output*/ value<34> p_m__awaddr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:182.30-182.36
	/*output*/ value<3> p_m__awid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:181.30-181.38
	/*output*/ value<1> p_m__rready;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:180.30-180.38
	/*input*/ value<1> p_m__rvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:179.30-179.37
	/*input*/ value<1> p_m__rlast;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:178.30-178.37
	/*input*/ value<2> p_m__rresp;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:177.30-177.37
	/*input*/ value<256> p_m__rdata;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:176.30-176.35
	/*input*/ value<3> p_m__rid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:175.30-175.39
	/*input*/ value<1> p_m__arready;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:174.30-174.39
	/*output*/ value<1> p_m__arvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:173.30-173.39
	/*output*/ value<2> p_m__arburst;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:172.30-172.38
	/*output*/ value<3> p_m__arsize;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:171.30-171.37
	/*output*/ value<8> p_m__arlen;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:170.30-170.38
	/*output*/ value<34> p_m__araddr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:169.30-169.36
	/*output*/ value<3> p_m__arid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:168.30-168.34
	/*output*/ value<1> p_done;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:167.30-167.37
	/*input*/ value<10> p_cfg__cpb;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:166.30-166.41
	/*input*/ value<7> p_cfg__max__len;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:165.30-165.37
	/*input*/ value<7> p_n__tiles;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:164.30-164.35
	/*input*/ value<1> p_start;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:163.30-163.40
	/*input*/ value<1> p_desc__fence;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:162.30-162.39
	/*input*/ value<2> p_desc__mode;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:161.30-161.43
	/*input*/ value<12> p_desc__wr__beats;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:160.30-160.42
	/*input*/ value<34> p_desc__wr__addr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:159.30-159.43
	/*input*/ value<12> p_desc__rd__beats;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:158.30-158.42
	/*input*/ value<34> p_desc__rd__addr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:157.30-157.38
	/*input*/ value<6> p_desc__idx;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:156.30-156.37
	/*input*/ value<1> p_desc__we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:155.30-155.33
	/*input*/ value<1> p_rst;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:154.30-154.33
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \hdlname: c c_idx
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:27.26-27.31
	/*outline*/ value<6> p_c_2e_c__idx;
	// \hdlname: c c_re
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:37.26-37.30
	/*outline*/ value<1> p_c_2e_c__re;
	// \hdlname: c c_ra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:38.26-38.30
	/*outline*/ value<12> p_c_2e_c__ra;
	// \hdlname: c th
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:67.12-67.14
	/*outline*/ value<1> p_c_2e_th;
	// \hdlname: c can
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68.12-68.15
	/*outline*/ value<1> p_c_2e_can;
	// \hdlname: c empty
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:69.12-69.17
	/*outline*/ value<1> p_c_2e_empty;
	// \hdlname: s flushed
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:93.30-93.37
	/*outline*/ value<1> p_s_2e_flushed;
	// \hdlname: s c_mode
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:96.30-96.36
	/*outline*/ value<2> p_s_2e_c__mode;
	// \hdlname: s c_rd_beats
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:97.30-97.40
	/*outline*/ value<12> p_s_2e_c__rd__beats;
	// \hdlname: s c_wr_beats
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:98.30-98.40
	/*outline*/ value<12> p_s_2e_c__wr__beats;
	// \hdlname: s rb_full
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:99.30-99.37
	/*outline*/ value<2> p_s_2e_rb__full;
	// \hdlname: s wb_free
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:100.30-100.37
	/*outline*/ value<2> p_s_2e_wb__free;
	// \hdlname: s m_wdata
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:133.30-133.37
	/*outline*/ value<256> p_s_2e_m__wdata;
	// \hdlname: s m_wlast
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:135.30-135.37
	/*outline*/ value<1> p_s_2e_m__wlast;
	// \hdlname: s m_wvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:136.30-136.38
	/*outline*/ value<1> p_s_2e_m__wvalid;
	// \hdlname: s err
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:143.30-143.33
	/*outline*/ value<4> p_s_2e_err;
	// \hdlname: s wb_re
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:184.19-184.24
	/*outline*/ value<1> p_s_2e_wb__re;
	// \hdlname: s wb_ra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:185.19-185.24
	/*outline*/ value<12> p_s_2e_wb__ra;
	// \hdlname: s cap
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:191.16-191.19
	/*outline*/ value<8> p_s_2e_cap;
	// \hdlname: s rti
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:222.19-222.22
	/*outline*/ value<6> p_s_2e_rti;
	// \hdlname: s rhn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:223.19-223.22
	/*outline*/ value<1> p_s_2e_rhn;
	// \hdlname: s fence_ok
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224.19-224.27
	/*outline*/ value<1> p_s_2e_fence__ok;
	// \hdlname: s r_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225.19-225.26
	/*outline*/ value<1> p_s_2e_r__start;
	// \hdlname: s fid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:229.19-229.22
	/*outline*/ value<3> p_s_2e_fid;
	// \hdlname: s fany
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:230.19-230.23
	/*outline*/ value<1> p_s_2e_fany;
	// \hdlname: s nbusy
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:231.19-231.24
	/*outline*/ value<4> p_s_2e_nbusy;
	// \hdlname: s r_issue
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239.10-239.17
	/*outline*/ value<1> p_s_2e_r__issue;
	// \hdlname: s rh
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:241.19-241.21
	/*outline*/ value<1> p_s_2e_rh;
	// \hdlname: s roff
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:242.19-242.23
	/*outline*/ value<11> p_s_2e_roff;
	// \hdlname: s wti
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:320.19-320.22
	/*outline*/ value<6> p_s_2e_wti;
	// \hdlname: s whn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:321.19-321.22
	/*outline*/ value<1> p_s_2e_whn;
	// \hdlname: s w_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322.19-322.26
	/*outline*/ value<1> p_s_2e_w__start;
	// \hdlname: s w_out
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:324.19-324.24
	/*outline*/ value<16> p_s_2e_w__out;
	// \hdlname: s w_issue
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325.19-325.26
	/*outline*/ value<1> p_s_2e_w__issue;
	// \hdlname: s wq_pop
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:326.19-326.25
	/*outline*/ value<1> p_s_2e_wq__pop;
	// \hdlname: s wf_pop
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:329.19-329.25
	/*outline*/ value<1> p_s_2e_wf__pop;
	// \hdlname: s wq_head
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:330.19-330.26
	/*outline*/ value<21> p_s_2e_wq__head;
	// \hdlname: s wf_head
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:388.17-388.24
	/*outline*/ value<257> p_s_2e_wf__head;
	// \hdlname: s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:227$875.$result
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:192.24-192.24
	/*outline*/ value<8> p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_875_2e__24_result;
	// \hdlname: s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323$876.$result
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:192.24-192.24
	/*outline*/ value<8> p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_876_2e__24_result;
	// \hdlname: s rbuf col[3].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_wd;
	// \hdlname: s rbuf col[2].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_wd;
	// \hdlname: s rbuf col[1].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_wd;
	// \hdlname: s rbuf col[0].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_wd;
	// \hdlname: s rbuf rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:58.26-58.28
	/*outline*/ value<256> p_s_2e_rbuf_2e_rd;
	// \hdlname: s wbuf col[3].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_wd;
	// \hdlname: s wbuf col[2].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_wd;
	// \hdlname: s wbuf col[1].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_wd;
	// \hdlname: s wbuf col[0].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_wd;
	// \hdlname: s wbuf rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:58.26-58.28
	/*outline*/ value<256> p_s_2e_wbuf_2e_rd;
	// \hdlname: s d_ra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:163.18-163.22
	memory<34> memory_p_s_2e_d__ra { 64u };
	// \hdlname: s d_rn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:164.18-164.22
	memory<12> memory_p_s_2e_d__rn { 64u };
	// \hdlname: s d_wa
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:165.18-165.22
	memory<34> memory_p_s_2e_d__wa { 64u };
	// \hdlname: s d_wn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:166.18-166.22
	memory<12> memory_p_s_2e_d__wn { 64u };
	// \hdlname: s d_md
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:167.18-167.22
	memory<2> memory_p_s_2e_d__md { 64u };
	// \hdlname: s d_fe
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:168.18-168.22
	memory<1> memory_p_s_2e_d__fe { 64u };
	// \hdlname: s wq
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:307.19-307.21
	memory<21> memory_p_s_2e_wq { 8u };
	// \hdlname: s wf
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:316.19-316.21
	memory<257> memory_p_s_2e_wf { 8u };
	// \hdlname: s rbuf col[3].u mem
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46
	memory<64> memory_p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s rbuf col[2].u mem
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46
	memory<64> memory_p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s rbuf col[1].u mem
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46
	memory<64> memory_p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s rbuf col[0].u mem
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46
	memory<64> memory_p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s wbuf col[3].u mem
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46
	memory<64> memory_p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s wbuf col[2].u mem
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46
	memory<64> memory_p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s wbuf col[1].u mem
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46
	memory<64> memory_p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s wbuf col[0].u mem
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46
	memory<64> memory_p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_mem { 4096u };

	p_eml__b2__channel(interior) {}
	p_eml__b2__channel() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (p_c_2e_c__start.commit(observer)) changed = true;
		if (p_c_2e_c__start__h.commit(observer)) changed = true;
		if (p_c_2e_c__done.commit(observer)) changed = true;
		if (p_c_2e_c__done__h.commit(observer)) changed = true;
		if (p_c_2e_c__we.commit(observer)) changed = true;
		if (p_c_2e_c__wa.commit(observer)) changed = true;
		if (p_c_2e_c__wd.commit(observer)) changed = true;
		if (p_c_2e_obs__valid.commit(observer)) changed = true;
		if (p_c_2e_obs__tile.commit(observer)) changed = true;
		if (p_c_2e_obs__beat.commit(observer)) changed = true;
		if (p_c_2e_obs__data.commit(observer)) changed = true;
		if (p_c_2e_tiles__done.commit(observer)) changed = true;
		if (p_c_2e_n__busy.commit(observer)) changed = true;
		if (p_c_2e_n__switch.commit(observer)) changed = true;
		if (p_c_2e_n__stall__r.commit(observer)) changed = true;
		if (p_c_2e_n__stall__w.commit(observer)) changed = true;
		if (p_c_2e_n__warmup.commit(observer)) changed = true;
		if (p_c_2e_running.commit(observer)) changed = true;
		if (p_c_2e_act.commit(observer)) changed = true;
		if (p_c_2e_h.commit(observer)) changed = true;
		if (p_c_2e_warm.commit(observer)) changed = true;
		if (p_c_2e_t.commit(observer)) changed = true;
		if (p_c_2e_ti.commit(observer)) changed = true;
		if (p_c_2e_k.commit(observer)) changed = true;
		if (p_c_2e_n.commit(observer)) changed = true;
		if (p_c_2e_md.commit(observer)) changed = true;
		if (p_c_2e_cc.commit(observer)) changed = true;
		if (p_c_2e_p1.commit(observer)) changed = true;
		if (p_c_2e_p2.commit(observer)) changed = true;
		if (p_c_2e_h1.commit(observer)) changed = true;
		if (p_c_2e_h2.commit(observer)) changed = true;
		if (p_c_2e_z1.commit(observer)) changed = true;
		if (p_c_2e_z2.commit(observer)) changed = true;
		if (p_c_2e_m1.commit(observer)) changed = true;
		if (p_c_2e_m2.commit(observer)) changed = true;
		if (p_c_2e_k1.commit(observer)) changed = true;
		if (p_c_2e_k2.commit(observer)) changed = true;
		if (p_c_2e_t1.commit(observer)) changed = true;
		if (p_c_2e_t2.commit(observer)) changed = true;
		if (p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e_x.commit(observer)) changed = true;
		if (p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e_j.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_x.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_j.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_w.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_m.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_v.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_g.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_ag.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_m1__.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_v1__.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_w1__.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_661_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_661_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_662_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_662_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_663_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_663_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_664_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_664_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_665_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_665_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_666_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_666_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_667_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_667_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_668_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_668_2e_x.commit(observer)) changed = true;
		if (p_s_2e_run.commit(observer)) changed = true;
		if (p_s_2e_m__arid.commit(observer)) changed = true;
		if (p_s_2e_m__araddr.commit(observer)) changed = true;
		if (p_s_2e_m__arlen.commit(observer)) changed = true;
		if (p_s_2e_m__arvalid.commit(observer)) changed = true;
		if (p_s_2e_m__awaddr.commit(observer)) changed = true;
		if (p_s_2e_m__awlen.commit(observer)) changed = true;
		if (p_s_2e_m__awvalid.commit(observer)) changed = true;
		if (p_s_2e_max__rd__out.commit(observer)) changed = true;
		if (p_s_2e_err__r.commit(observer)) changed = true;
		if (p_s_2e_err__w.commit(observer)) changed = true;
		if (p_s_2e_rw__we.commit(observer)) changed = true;
		if (p_s_2e_rw__wa.commit(observer)) changed = true;
		if (p_s_2e_rw__wd.commit(observer)) changed = true;
		if (p_s_2e_r__tile.commit(observer)) changed = true;
		if (p_s_2e_r__act.commit(observer)) changed = true;
		if (p_s_2e_r__h.commit(observer)) changed = true;
		if (p_s_2e_r__addr.commit(observer)) changed = true;
		if (p_s_2e_r__rem.commit(observer)) changed = true;
		if (p_s_2e_r__off.commit(observer)) changed = true;
		if (p_s_2e_rbs.commit(observer)) changed = true;
		if (p_s_2e_idbusy.commit(observer)) changed = true;
		if (p_s_2e_idh.commit(observer)) changed = true;
		if (p_s_2e_w__tile.commit(observer)) changed = true;
		if (p_s_2e_w__act.commit(observer)) changed = true;
		if (p_s_2e_aw__cnt.commit(observer)) changed = true;
		if (p_s_2e_b__cnt.commit(observer)) changed = true;
		if (p_s_2e_ir.commit(observer)) changed = true;
		if (p_s_2e_iw.commit(observer)) changed = true;
		if (p_s_2e_w__h.commit(observer)) changed = true;
		if (p_s_2e_w__addr.commit(observer)) changed = true;
		if (p_s_2e_w__rem.commit(observer)) changed = true;
		if (p_s_2e_w__off.commit(observer)) changed = true;
		if (p_s_2e_wbs.commit(observer)) changed = true;
		if (p_s_2e_wq__wp.commit(observer)) changed = true;
		if (p_s_2e_wq__rp.commit(observer)) changed = true;
		if (p_s_2e_wq__n.commit(observer)) changed = true;
		if (p_s_2e_cl.commit(observer)) changed = true;
		if (p_s_2e_coff.commit(observer)) changed = true;
		if (p_s_2e_ch.commit(observer)) changed = true;
		if (p_s_2e_ctl.commit(observer)) changed = true;
		if (p_s_2e_v1.commit(observer)) changed = true;
		if (p_s_2e_v2.commit(observer)) changed = true;
		if (p_s_2e_l1.commit(observer)) changed = true;
		if (p_s_2e_l2.commit(observer)) changed = true;
		if (p_s_2e_wf__wp.commit(observer)) changed = true;
		if (p_s_2e_wf__rp.commit(observer)) changed = true;
		if (p_s_2e_wf__n.commit(observer)) changed = true;
		if (p_s_2e_idoff_5b_0_5d_.commit(observer)) changed = true;
		if (p_s_2e_idoff_5b_1_5d_.commit(observer)) changed = true;
		if (p_s_2e_idoff_5b_2_5d_.commit(observer)) changed = true;
		if (p_s_2e_idoff_5b_3_5d_.commit(observer)) changed = true;
		if (p_s_2e_idoff_5b_4_5d_.commit(observer)) changed = true;
		if (p_s_2e_idoff_5b_5_5d_.commit(observer)) changed = true;
		if (p_s_2e_idoff_5b_6_5d_.commit(observer)) changed = true;
		if (p_s_2e_idoff_5b_7_5d_.commit(observer)) changed = true;
		if (p_s_2e_rneed_5b_0_5d_.commit(observer)) changed = true;
		if (p_s_2e_rneed_5b_1_5d_.commit(observer)) changed = true;
		if (p_s_2e_rgot_5b_0_5d_.commit(observer)) changed = true;
		if (p_s_2e_rgot_5b_1_5d_.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__EN.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		if (memory_p_s_2e_d__ra.commit(observer)) changed = true;
		if (memory_p_s_2e_d__rn.commit(observer)) changed = true;
		if (memory_p_s_2e_d__wa.commit(observer)) changed = true;
		if (memory_p_s_2e_d__wn.commit(observer)) changed = true;
		if (memory_p_s_2e_d__md.commit(observer)) changed = true;
		if (memory_p_s_2e_d__fe.commit(observer)) changed = true;
		if (memory_p_s_2e_wq.commit(observer)) changed = true;
		if (memory_p_s_2e_wf.commit(observer)) changed = true;
		if (memory_p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_mem.commit(observer)) changed = true;
		if (memory_p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_mem.commit(observer)) changed = true;
		if (memory_p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_mem.commit(observer)) changed = true;
		if (memory_p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_mem.commit(observer)) changed = true;
		if (memory_p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_mem.commit(observer)) changed = true;
		if (memory_p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_mem.commit(observer)) changed = true;
		if (memory_p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_mem.commit(observer)) changed = true;
		if (memory_p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_mem.commit(observer)) changed = true;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&p_eml__b2__channel::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_eml__b2__channel

void p_eml__b2__channel::reset() {
}

bool p_eml__b2__channel::eval(performer *performer) {
	bool converged = true;
	bool posedge_p_clk = this->posedge_p_clk();
	// \hdlname: c clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:22.26-22.29
	value<1> p_c_2e_clk;
	// \hdlname: c rst
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:23.26-23.29
	value<1> p_c_2e_rst;
	// \hdlname: c n_tiles
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:25.26-25.33
	value<7> p_c_2e_n__tiles;
	// \hdlname: c c_rd_beats
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:29.26-29.36
	value<12> p_c_2e_c__rd__beats;
	// \hdlname: c rb_full
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:31.26-31.33
	value<2> p_c_2e_rb__full;
	// \hdlname: c c_rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:39.26-39.30
	value<256> p_c_2e_c__rd;
	// \hdlname: c th
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:67.12-67.14
	value<1> p_c_2e_th;
	// \hdlname: c can
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68.12-68.15
	value<1> p_c_2e_can;
	// \hdlname: c empty
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:69.12-69.17
	value<1> p_c_2e_empty;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:70.20-70.47
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_70_24_logic__and_24_681__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:110.22-110.44
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_745__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:113.34-113.38
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_113_24_shiftx_24_749__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:129.21-129.28
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_129_24_ne_24_755__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:140.21-140.31
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_140_24_ne_24_793__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93.31-93.36
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_sub_24_850__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93.23-93.40
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_add_24_852__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94.31-94.37
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_853__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93.31-93.36
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_sub_24_862__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93.23-93.40
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_add_24_864__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94.31-94.37
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_865__Y;
	value<1> i_flatten_5c_c_2e__24_procmux_24_1861__Y;
	value<12> i_flatten_5c_c_2e__24_procmux_24_1938__Y;
	value<1> i_flatten_5c_c_2e__24_procmux_24_1977__Y;
	value<7> i_flatten_5c_c_2e__24_procmux_24_2062__Y;
	value<1> i_flatten_5c_c_2e__24_procmux_24_2111__Y;
	// \hdlname: s clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:78.30-78.33
	value<1> p_s_2e_clk;
	// \hdlname: s rst
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:79.30-79.33
	value<1> p_s_2e_rst;
	// \hdlname: s desc_we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:81.30-81.37
	value<1> p_s_2e_desc__we;
	// \hdlname: s desc_idx
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:82.30-82.38
	value<6> p_s_2e_desc__idx;
	// \hdlname: s start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:89.30-89.35
	value<1> p_s_2e_start;
	// \hdlname: s n_tiles
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:90.30-90.37
	value<7> p_s_2e_n__tiles;
	// \hdlname: s c_idx
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:95.30-95.35
	value<6> p_s_2e_c__idx;
	// \hdlname: s c_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:101.30-101.37
	value<1> p_s_2e_c__start;
	// \hdlname: s c_start_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:102.30-102.39
	value<1> p_s_2e_c__start__h;
	// \hdlname: s c_done
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:103.30-103.36
	value<1> p_s_2e_c__done;
	// \hdlname: s c_done_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:104.30-104.38
	value<1> p_s_2e_c__done__h;
	// \hdlname: s m_rid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:119.30-119.35
	value<3> p_s_2e_m__rid;
	// \hdlname: s m_rlast
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:122.30-122.37
	value<1> p_s_2e_m__rlast;
	// \hdlname: s m_rvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:123.30-123.38
	value<1> p_s_2e_m__rvalid;
	// \hdlname: s m_wvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:136.30-136.38
	value<1> p_s_2e_m__wvalid;
	// \hdlname: s m_bvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:140.30-140.38
	value<1> p_s_2e_m__bvalid;
	// \hdlname: s wb_re
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:184.19-184.24
	value<1> p_s_2e_wb__re;
	// \hdlname: s cap
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:191.16-191.19
	value<8> p_s_2e_cap;
	// \hdlname: s rti
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:222.19-222.22
	value<6> p_s_2e_rti;
	// \hdlname: s rhn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:223.19-223.22
	value<1> p_s_2e_rhn;
	// \hdlname: s r_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225.19-225.26
	value<1> p_s_2e_r__start;
	// \hdlname: s rlen
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:227.19-227.23
	value<8> p_s_2e_rlen;
	// \hdlname: s fid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:229.19-229.22
	value<3> p_s_2e_fid;
	// \hdlname: s nbusy
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:231.19-231.24
	value<4> p_s_2e_nbusy;
	// \hdlname: s r_issue
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239.10-239.17
	value<1> p_s_2e_r__issue;
	// \hdlname: s rh
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:241.19-241.21
	value<1> p_s_2e_rh;
	// \hdlname: s wti
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:320.19-320.22
	value<6> p_s_2e_wti;
	// \hdlname: s whn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:321.19-321.22
	value<1> p_s_2e_whn;
	// \hdlname: s w_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322.19-322.26
	value<1> p_s_2e_w__start;
	// \hdlname: s wlen
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323.19-323.23
	value<8> p_s_2e_wlen;
	// \hdlname: s w_issue
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325.19-325.26
	value<1> p_s_2e_w__issue;
	// \hdlname: s wq_pop
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:326.19-326.25
	value<1> p_s_2e_wq__pop;
	// \hdlname: s wf_pop
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:329.19-329.25
	value<1> p_s_2e_wf__pop;
	// \hdlname: s wf_head
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:388.17-388.24
	value<257> p_s_2e_wf__head;
	// \hdlname: s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323$876.$result
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:192.24-192.24
	value<8> p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_876_2e__24_result;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:174.25-174.29
	value<2> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_174_24_memrd_24_924_24__5c_d__md__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:175.25-175.29
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_175_24_memrd_24_925_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:226.34-226.38
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_226_24_memrd_24_941_24__5c_d__fe__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_968__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_969__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_970__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_971__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_972__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_973__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_974__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_975__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:259.54-259.58
	value<34> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_259_24_memrd_24_979_24__5c_d__ra__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:259.74-259.78
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_259_24_memrd_24_980_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:261.26-261.61
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_261_24_logic__and_24_985__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271.21-271.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_992__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273.30-273.53
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_994__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271.21-271.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_997__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273.30-273.53
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_999__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271.21-271.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1002__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273.30-273.53
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1004__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271.21-271.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1007__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273.30-273.53
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1009__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271.21-271.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1012__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273.30-273.53
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1014__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271.21-271.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1017__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273.30-273.53
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1019__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271.21-271.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1022__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273.30-273.53
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1024__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271.21-271.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1027__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273.30-273.53
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1029__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:285.21-285.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_285_24_logic__and_24_1035__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:286.61-286.65
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_286_24_memrd_24_1036_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:285.21-285.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_285_24_logic__and_24_1046__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:286.61-286.65
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_286_24_memrd_24_1047_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:327.27-327.71
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_327_24_logic__and_24_1082__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:330.29-330.31
	value<21> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:342.21-342.25
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_memrd_24_1103_24__5c_d__wn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:342.21-342.35
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_ne_24_1104__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:343.58-343.62
	value<34> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_343_24_memrd_24_1105_24__5c_d__wa__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:343.78-343.82
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_343_24_memrd_24_1106_24__5c_d__wn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:345.26-345.61
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:382.43-382.47
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_382_24_memrd_24_1147_24__5c_d__wn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:382.43-382.47
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_382_24_memrd_24_1161_24__5c_d__wn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:388.27-388.29
	value<257> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_388_24_memrd_24_1169_24__5c_wf__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198.17-198.61
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1208__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199.17-199.61
	value<9> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1209__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:200.20-200.35
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_200_24_ternary_24_1211__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198.17-198.61
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1221__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199.17-199.61
	value<9> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1222__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:200.20-200.35
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_200_24_ternary_24_1224__Y;
	value<257> i_flatten_5c_s_2e__24_procmux_24_2276__Y;
	value<257> i_flatten_5c_s_2e__24_procmux_24_2279__Y;
	value<3> i_flatten_5c_s_2e__24_procmux_24_2282__Y;
	value<21> i_flatten_5c_s_2e__24_procmux_24_2285__Y;
	value<21> i_flatten_5c_s_2e__24_procmux_24_2288__Y;
	value<3> i_flatten_5c_s_2e__24_procmux_24_2291__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_2439__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_2466__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_2850__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_2993__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_2996__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_2999__Y;
	value<2> i_flatten_5c_s_2e__24_procmux_24_3002__Y;
	value<2> i_flatten_5c_s_2e__24_procmux_24_3005__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3008__Y;
	value<12> i_flatten_5c_s_2e__24_procmux_24_3011__Y;
	value<12> i_flatten_5c_s_2e__24_procmux_24_3014__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3017__Y;
	value<34> i_flatten_5c_s_2e__24_procmux_24_3020__Y;
	value<34> i_flatten_5c_s_2e__24_procmux_24_3023__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3026__Y;
	value<12> i_flatten_5c_s_2e__24_procmux_24_3029__Y;
	value<12> i_flatten_5c_s_2e__24_procmux_24_3032__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3035__Y;
	value<34> i_flatten_5c_s_2e__24_procmux_24_3038__Y;
	value<34> i_flatten_5c_s_2e__24_procmux_24_3041__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3044__Y;
	// \hdlname: s rbuf col[3].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29
	value<1> p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_clk;
	// \hdlname: s rbuf col[3].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28
	value<1> p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2127__Y;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2130__Y;
	value<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2133__Y;
	// \hdlname: s rbuf col[2].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29
	value<1> p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_clk;
	// \hdlname: s rbuf col[2].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28
	value<1> p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2127__Y;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2130__Y;
	value<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2133__Y;
	// \hdlname: s rbuf col[1].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29
	value<1> p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_clk;
	// \hdlname: s rbuf col[1].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28
	value<1> p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2127__Y;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2130__Y;
	value<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2133__Y;
	// \hdlname: s rbuf col[0].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29
	value<1> p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_clk;
	// \hdlname: s rbuf col[0].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28
	value<1> p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2127__Y;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2130__Y;
	value<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2133__Y;
	// \hdlname: s rbuf rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:58.26-58.28
	value<256> p_s_2e_rbuf_2e_rd;
	// \hdlname: s rbuf ra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:57.26-57.28
	value<12> p_s_2e_rbuf_2e_ra;
	// \hdlname: s rbuf re
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:56.26-56.28
	value<1> p_s_2e_rbuf_2e_re;
	// \hdlname: s rbuf wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:55.26-55.28
	value<256> p_s_2e_rbuf_2e_wd;
	// \hdlname: s rbuf wa
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:54.26-54.28
	value<12> p_s_2e_rbuf_2e_wa;
	// \hdlname: s rbuf we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:53.26-53.28
	value<1> p_s_2e_rbuf_2e_we;
	// \hdlname: s rbuf clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:52.26-52.29
	value<1> p_s_2e_rbuf_2e_clk;
	// \hdlname: s wbuf col[3].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29
	value<1> p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_clk;
	// \hdlname: s wbuf col[3].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28
	value<1> p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2127__Y;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2130__Y;
	value<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2133__Y;
	// \hdlname: s wbuf col[2].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29
	value<1> p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_clk;
	// \hdlname: s wbuf col[2].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28
	value<1> p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2127__Y;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2130__Y;
	value<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2133__Y;
	// \hdlname: s wbuf col[1].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29
	value<1> p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_clk;
	// \hdlname: s wbuf col[1].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28
	value<1> p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2127__Y;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2130__Y;
	value<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2133__Y;
	// \hdlname: s wbuf col[0].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29
	value<1> p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_clk;
	// \hdlname: s wbuf col[0].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28
	value<1> p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2127__Y;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2130__Y;
	value<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2133__Y;
	// \hdlname: s wbuf rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:58.26-58.28
	value<256> p_s_2e_wbuf_2e_rd;
	// \hdlname: s wbuf ra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:57.26-57.28
	value<12> p_s_2e_wbuf_2e_ra;
	// \hdlname: s wbuf re
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:56.26-56.28
	value<1> p_s_2e_wbuf_2e_re;
	// \hdlname: s wbuf wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:55.26-55.28
	value<256> p_s_2e_wbuf_2e_wd;
	// \hdlname: s wbuf wa
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:54.26-54.28
	value<12> p_s_2e_wbuf_2e_wa;
	// \hdlname: s wbuf we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:53.26-53.28
	value<1> p_s_2e_wbuf_2e_we;
	// \hdlname: s wbuf clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:52.26-52.29
	value<1> p_s_2e_wbuf_2e_clk;
	// connection
	p_s_2e_m__rid = p_m__rid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$968
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_968__Y = logic_not<1>(p_s_2e_m__rid);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:191.22-191.48
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:191$add$927
	p_s_2e_cap = add_uu<8>(value<1>{0u}.concat(p_cfg__max__len).val(), value<8>{0x1u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$969
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_969__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x1u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199.17-199.61
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199$sub$1222
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1222__Y = sub_uu<9>(value<9>{0x80u}, value<2>{0u}.concat(p_s_2e_w__addr.curr.slice<11,5>()).val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198$ternary$1221 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198$gt$1220
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1221__Y = (gt_uu<1>(p_s_2e_w__rem.curr, value<4>{0u}.concat(p_s_2e_cap).val()) ? p_s_2e_cap : p_s_2e_w__rem.curr.slice<7,0>().val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$970
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_970__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x2u});
	// connection
	p_s_2e_whn = p_s_2e_w__tile.curr.slice<0>().val();
	// connection
	p_s_2e_rbuf_2e_rd.slice<255,192>() = p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<191,128>() = p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<127,64>() = p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<63,0>() = p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_n__tiles = p_n__tiles;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:200$ternary$1224 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:200$gt$1223
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_200_24_ternary_24_1224__Y = (gt_uu<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1221__Y, i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1222__Y.slice<7,0>().val()) ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1222__Y.slice<7,0>().val() : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1221__Y);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$971
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_971__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x3u});
	// connection
	p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_876_2e__24_result = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_200_24_ternary_24_1224__Y;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$logic_and$1074 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$lt$1073 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:324$sub$1066 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$logic_and$1072 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$ne$1071 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$logic_and$1070 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$ne$1069 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$logic_and$1068 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$logic_not$1067
	p_s_2e_w__issue = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_w__act.curr, logic_not<1>(p_s_2e_m__awvalid.curr)), reduce_bool<1>(p_s_2e_w__rem.curr)), ne_uu<1>(p_s_2e_wq__n.curr, value<4>{0x8u})), lt_uu<1>(sub_uu<16>(p_s_2e_aw__cnt.curr, p_s_2e_b__cnt.curr), value<32>{0x20u}));
	// connection
	p_s_2e_wlen = p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_876_2e__24_result;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$972
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_972__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x4u});
	// connection
	p_c_2e_c__rd = p_s_2e_rbuf_2e_rd;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:345$logic_and$1110 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:345$eq$1109 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:345$logic_and$1108 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:345$logic_not$1107
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y = logic_and<1>(logic_and<1>(p_s_2e_w__act.curr, logic_not<1>(p_s_2e_m__awvalid.curr)), logic_not<1>(p_s_2e_w__rem.curr));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93.31-93.36
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$sub$850
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_sub_24_850__Y = sub_uu<32>(p_c_2e_c__rd.slice<127,96>().val(), p_c_2e_c__rd.slice<63,32>().val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93.31-93.36
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$sub$862
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_sub_24_862__Y = sub_uu<32>(p_c_2e_c__rd.slice<255,224>().val(), p_c_2e_c__rd.slice<191,160>().val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$logic_and$1065 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$eq$1064 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$shiftx$1063 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$add$1062 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$logic_and$1061 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$lt$1060 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$logic_and$1059 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$logic_not$1058
	p_s_2e_w__start = logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, logic_not<1>(p_s_2e_w__act.curr)), lt_uu<1>(p_s_2e_w__tile.curr, p_s_2e_n__tiles)), eq_uu<1>(shiftx_us<2>(p_s_2e_wbs.curr, add_uu<32>(value<30>{0u}.concat(p_s_2e_whn).concat(value<1>{0u}).val(), value<32>{0u})), value<2>{0x2u}));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$973
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_973__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x5u});
	// connection
	p_s_2e_c__idx = p_c_2e_t.curr.slice<5,0>().val();
	// connection
	p_s_2e_rst = p_rst;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:175.25-175.29
	// memory \s.d_rn read port 3
	auto tmp_0 = memory_index(p_s_2e_c__idx, 0, 64);
	CXXRTL_ASSERT(tmp_0.valid && "out of bounds read");
	if(tmp_0.valid) {
		value<12> tmp_1 = memory_p_s_2e_d__rn[tmp_0.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_175_24_memrd_24_925_24__5c_d__rn__DATA = tmp_1;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_175_24_memrd_24_925_24__5c_d__rn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93.23-93.40
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$add$852
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_add_24_852__Y = add_uu<32>(p_c_2e_c__rd.slice<63,32>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_sub_24_850__Y.slice<31>().val().repeat<3>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_sub_24_850__Y.slice<31,3>()).val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93.23-93.40
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$add$864
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_add_24_864__Y = add_uu<32>(p_c_2e_c__rd.slice<191,160>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_sub_24_862__Y.slice<31>().val().repeat<3>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_sub_24_862__Y.slice<31,3>()).val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$974
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_974__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x6u});
	// connection
	p_c_2e_n__tiles = p_n__tiles;
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$sub$853 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:92$ternary$849 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:92$sub$848
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_853__Y = sub_uu<32>((p_c_2e_c__rd.slice<127>().val() ? sub_uu<32>(value<32>{0u}, p_c_2e_c__rd.slice<127,96>().val()) : p_c_2e_c__rd.slice<127,96>().val()), p_c_2e_c__rd.slice<95,64>().val());
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$sub$865 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:92$ternary$861 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:92$sub$860
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_865__Y = sub_uu<32>((p_c_2e_c__rd.slice<255>().val() ? sub_uu<32>(value<32>{0u}, p_c_2e_c__rd.slice<255,224>().val()) : p_c_2e_c__rd.slice<255,224>().val()), p_c_2e_c__rd.slice<223,192>().val());
	// connection
	p_s_2e_rhn = p_s_2e_r__tile.curr.slice<0>().val();
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:327$logic_and$1082 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:327$lt$1081 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:327$add$1080 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:327$add$1079 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:327$ne$1078
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_327_24_logic__and_24_1082__Y = logic_and<1>(reduce_bool<1>(p_s_2e_cl.curr), lt_uu<1>(add_uu<5>(add_uu<5>(value<1>{0u}.concat(p_s_2e_wf__n.curr).val(), p_s_2e_v1.curr), p_s_2e_v2.curr), value<5>{0x8u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:297$eq$1056 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:297$eq$1057
	p_c_2e_rb__full = eq_uu<1>(p_s_2e_rbs.curr.slice<3,2>().val(), value<2>{0x2u}).concat(eq_uu<1>(p_s_2e_rbs.curr.slice<1,0>().val(), value<2>{0x2u})).val();
	// connection
	p_c_2e_th = p_c_2e_t.curr.slice<0>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:140.21-140.31
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:140$ne$793
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_140_24_ne_24_793__Y = reduce_bool<1>(p_c_2e_m2.curr);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$975
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_975__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x7u});
	// connection
	p_s_2e_rti = p_s_2e_r__tile.curr.slice<5,0>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199.17-199.61
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199$sub$1209
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1209__Y = sub_uu<9>(value<9>{0x80u}, value<2>{0u}.concat(p_s_2e_r__addr.curr.slice<11,5>()).val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198$ternary$1208 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198$gt$1207
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1208__Y = (gt_uu<1>(p_s_2e_r__rem.curr, value<4>{0u}.concat(p_s_2e_cap).val()) ? p_s_2e_cap : p_s_2e_r__rem.curr.slice<7,0>().val());
	// connection
	p_s_2e_wb__re = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_327_24_logic__and_24_1082__Y;
	// connection
	p_c_2e_c__rd__beats = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_175_24_memrd_24_925_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:226.34-226.38
	// memory \s.d_fe read port 0
	auto tmp_2 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_2.valid && "out of bounds read");
	if(tmp_2.valid) {
		value<1> tmp_3 = memory_p_s_2e_d__fe[tmp_2.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_226_24_memrd_24_941_24__5c_d__fe__DATA = tmp_3;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_226_24_memrd_24_941_24__5c_d__fe__DATA = value<1> {};
	}
	// connection
	p_c_2e_rst = p_rst;
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:70$logic_and$681 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:70$lt$680 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:70$logic_and$679 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:70$eq$678
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_70_24_logic__and_24_681__Y = logic_and<1>(logic_and<1>(p_c_2e_act.curr, logic_not<1>(p_c_2e_cc.curr)), lt_uu<1>(p_c_2e_k.curr, p_c_2e_n.curr));
	// connection
	p_s_2e_c__done__h = p_c_2e_c__done__h.curr;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:200$ternary$1211 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:200$gt$1210
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_200_24_ternary_24_1211__Y = (gt_uu<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1208__Y, i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1209__Y.slice<7,0>().val()) ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1209__Y.slice<7,0>().val() : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1208__Y);
	// connection
	p_s_2e_start = p_start;
	// connection
	p_s_2e_wti = p_s_2e_w__tile.curr.slice<5,0>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:69.21-69.36
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:69$eq$677
	p_c_2e_empty = logic_not<1>(p_c_2e_c__rd__beats);
	// connection
	p_s_2e_wbuf_2e_rd.slice<255,192>() = p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<191,128>() = p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<127,64>() = p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<63,0>() = p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd.curr;
	// cells $flatten\s.$procmux$2900 $flatten\s.$procmux$2906 $flatten\s.$procmux$2912 $flatten\s.$procmux$2918 $flatten\s.$procmux$2924 $flatten\s.$procmux$2930 $flatten\s.$procmux$2936 $flatten\s.$procmux$2942
	p_s_2e_rh = (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_975__Y ? p_s_2e_idh.curr.slice<7>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_974__Y ? p_s_2e_idh.curr.slice<6>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_973__Y ? p_s_2e_idh.curr.slice<5>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_972__Y ? p_s_2e_idh.curr.slice<4>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_971__Y ? p_s_2e_idh.curr.slice<3>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_970__Y ? p_s_2e_idh.curr.slice<2>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_969__Y ? p_s_2e_idh.curr.slice<1>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_968__Y ? p_s_2e_idh.curr.slice<0>().val() : value<1>{0u}))))))));
	// connection
	p_s_2e_c__done = p_c_2e_c__done.curr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:382.43-382.47
	// memory \s.d_wn read port 1
	auto tmp_4 = memory_index(p_s_2e_wti, 0, 64);
	CXXRTL_ASSERT(tmp_4.valid && "out of bounds read");
	if(tmp_4.valid) {
		value<12> tmp_5 = memory_p_s_2e_d__wn[tmp_4.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_382_24_memrd_24_1147_24__5c_d__wn__DATA = tmp_5;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_382_24_memrd_24_1147_24__5c_d__wn__DATA = value<12> {};
	}
	// connection
	p_s_2e_c__start__h = p_c_2e_c__start__h.curr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:382.43-382.47
	// memory \s.d_wn read port 0
	auto tmp_6 = memory_index(p_s_2e_wti, 0, 64);
	CXXRTL_ASSERT(tmp_6.valid && "out of bounds read");
	if(tmp_6.valid) {
		value<12> tmp_7 = memory_p_s_2e_d__wn[tmp_6.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_382_24_memrd_24_1161_24__5c_d__wn__DATA = tmp_7;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_382_24_memrd_24_1161_24__5c_d__wn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:174.25-174.29
	// memory \s.d_md read port 0
	auto tmp_8 = memory_index(p_s_2e_c__idx, 0, 64);
	CXXRTL_ASSERT(tmp_8.valid && "out of bounds read");
	if(tmp_8.valid) {
		value<2> tmp_9 = memory_p_s_2e_d__md[tmp_8.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_174_24_memrd_24_924_24__5c_d__md__DATA = tmp_9;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_174_24_memrd_24_924_24__5c_d__md__DATA = value<2> {};
	}
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$logic_and$676 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$shiftx$675 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:392$eq$1171 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:392$eq$1172 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$logic_and$674 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$shiftx$673 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$logic_and$672 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$lt$671 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$logic_and$670 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$logic_not$669
	p_c_2e_can = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_c_2e_running.curr, logic_not<1>(p_c_2e_act.curr)), lt_uu<1>(p_c_2e_t.curr, p_c_2e_n__tiles)), shiftx_uu<1>(p_c_2e_rb__full, p_c_2e_th)), shiftx_uu<1>(logic_not<1>(p_s_2e_wbs.curr.slice<3,2>().val()).concat(logic_not<1>(p_s_2e_wbs.curr.slice<1,0>().val())).val(), p_c_2e_th));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:113.34-113.38
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:113$shiftx$749
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_113_24_shiftx_24_749__Y = shiftx_uu<1>(p_c_2e_rb__full, p_c_2e_th);
	// connection
	p_s_2e_m__rvalid = p_m__rvalid;
	// cells $flatten\s.$procmux$2945 $flatten\s.$procmux$2951 $flatten\s.$procmux$2957 $flatten\s.$procmux$2963 $flatten\s.$procmux$2969 $flatten\s.$procmux$2975 $flatten\s.$procmux$2981 $flatten\s.$procmux$2987
	p_s_2e_fid = (p_s_2e_idbusy.curr.slice<0>().val() ? (p_s_2e_idbusy.curr.slice<1>().val() ? (p_s_2e_idbusy.curr.slice<2>().val() ? (p_s_2e_idbusy.curr.slice<3>().val() ? (p_s_2e_idbusy.curr.slice<4>().val() ? (p_s_2e_idbusy.curr.slice<5>().val() ? (p_s_2e_idbusy.curr.slice<6>().val() ? (p_s_2e_idbusy.curr.slice<7>().val() ? value<3>{0u} : value<3>{0x7u}) : value<3>{0x6u}) : value<3>{0x5u}) : value<3>{0x4u}) : value<3>{0x3u}) : value<3>{0x2u}) : value<3>{0x1u}) : value<3>{0u});
	// connection
	p_s_2e_m__rlast = p_m__rlast;
	// connection
	p_s_2e_rlen = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_200_24_ternary_24_1211__Y;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239$logic_and$966 $flatten\s.$procmux$2948 $flatten\s.$procmux$2954 $flatten\s.$procmux$2960 $flatten\s.$procmux$2966 $flatten\s.$procmux$2972 $flatten\s.$procmux$2978 $flatten\s.$procmux$2984 $flatten\s.$procmux$2990 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239$logic_and$965 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239$ne$964 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239$logic_and$963 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239$logic_not$962
	p_s_2e_r__issue = logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_r__act.curr, logic_not<1>(p_s_2e_m__arvalid.curr)), reduce_bool<1>(p_s_2e_r__rem.curr)), (p_s_2e_idbusy.curr.slice<0>().val() ? (p_s_2e_idbusy.curr.slice<1>().val() ? (p_s_2e_idbusy.curr.slice<2>().val() ? (p_s_2e_idbusy.curr.slice<3>().val() ? (p_s_2e_idbusy.curr.slice<4>().val() ? (p_s_2e_idbusy.curr.slice<5>().val() ? (p_s_2e_idbusy.curr.slice<6>().val() ? (p_s_2e_idbusy.curr.slice<7>().val() ? value<1>{0u} : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:389.24-389.33
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:389$ne$1170
	p_s_2e_m__wvalid = reduce_bool<1>(p_s_2e_wf__n.curr);
	// connection
	p_s_2e_c__start = p_c_2e_c__start.curr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:342.21-342.25
	// memory \s.d_wn read port 3
	auto tmp_10 = memory_index(p_s_2e_wti, 0, 64);
	CXXRTL_ASSERT(tmp_10.valid && "out of bounds read");
	if(tmp_10.valid) {
		value<12> tmp_11 = memory_p_s_2e_d__wn[tmp_10.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_memrd_24_1103_24__5c_d__wn__DATA = tmp_11;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_memrd_24_1103_24__5c_d__wn__DATA = value<12> {};
	}
	// connection
	p_s_2e_wbuf_2e_we = p_c_2e_c__we.curr;
	// connection
	p_s_2e_rbuf_2e_we = p_s_2e_rw__we.curr;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$logic_and$944 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:226$logic_or$943 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$logic_and$932 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$eq$931 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$logic_and$930 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$eq$929 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$logic_not$928 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:226$logic_not$942 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$logic_and$940 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$eq$939 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$shiftx$938 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$add$937 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$logic_and$936 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$lt$935 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$logic_and$934 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$logic_not$933
	p_s_2e_r__start = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, logic_not<1>(p_s_2e_r__act.curr)), lt_uu<1>(p_s_2e_r__tile.curr, p_s_2e_n__tiles)), logic_not<1>(shiftx_us<2>(p_s_2e_rbs.curr, add_uu<32>(value<30>{0u}.concat(p_s_2e_rhn).concat(value<1>{0u}).val(), value<32>{0u})))), logic_or<1>(logic_not<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_226_24_memrd_24_941_24__5c_d__fe__DATA), logic_and<1>(logic_and<1>(logic_not<1>(p_s_2e_w__act.curr), eq_uu<1>(p_s_2e_w__tile.curr, p_s_2e_r__tile.curr)), eq_uu<1>(p_s_2e_aw__cnt.curr, p_s_2e_b__cnt.curr))));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$logic_and$1029 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$eq$1028
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1029__Y = logic_and<1>(p_s_2e_m__rvalid, eq_uu<1>(p_s_2e_m__rid, value<3>{0x7u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$logic_and$1024 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$eq$1023
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1024__Y = logic_and<1>(p_s_2e_m__rvalid, eq_uu<1>(p_s_2e_m__rid, value<3>{0x6u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$logic_and$1019 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$eq$1018
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1019__Y = logic_and<1>(p_s_2e_m__rvalid, eq_uu<1>(p_s_2e_m__rid, value<3>{0x5u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$logic_and$1014 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$eq$1013
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1014__Y = logic_and<1>(p_s_2e_m__rvalid, eq_uu<1>(p_s_2e_m__rid, value<3>{0x4u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$logic_and$1009 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$eq$1008
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1009__Y = logic_and<1>(p_s_2e_m__rvalid, eq_uu<1>(p_s_2e_m__rid, value<3>{0x3u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$logic_and$1004 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$eq$1003
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1004__Y = logic_and<1>(p_s_2e_m__rvalid, eq_uu<1>(p_s_2e_m__rid, value<3>{0x2u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$logic_and$999 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$eq$998
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_999__Y = logic_and<1>(p_s_2e_m__rvalid, eq_uu<1>(p_s_2e_m__rid, value<3>{0x1u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$logic_and$994 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:273$eq$993
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_994__Y = logic_and<1>(p_s_2e_m__rvalid, logic_not<1>(p_s_2e_m__rid));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:261$logic_and$985 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:261$eq$984 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:261$logic_and$983 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:261$logic_not$982
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_261_24_logic__and_24_985__Y = logic_and<1>(logic_and<1>(p_s_2e_r__act.curr, logic_not<1>(p_s_2e_m__arvalid.curr)), logic_not<1>(p_s_2e_r__rem.curr));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$961 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$960 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$959 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$958 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$957 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$956 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$955 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$954
	p_s_2e_nbusy = add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(value<4>{0u}, p_s_2e_idbusy.curr.slice<0>().val()), p_s_2e_idbusy.curr.slice<1>().val()), p_s_2e_idbusy.curr.slice<2>().val()), p_s_2e_idbusy.curr.slice<3>().val()), p_s_2e_idbusy.curr.slice<4>().val()), p_s_2e_idbusy.curr.slice<5>().val()), p_s_2e_idbusy.curr.slice<6>().val()), p_s_2e_idbusy.curr.slice<7>().val());
	// cells $flatten\s.$procmux$2850 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:257$logic_and$978
	i_flatten_5c_s_2e__24_procmux_24_2850__Y = (logic_and<1>(p_s_2e_m__arvalid.curr, p_m__arready) ? value<1>{0u} : p_s_2e_m__arvalid.curr);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:342.21-342.35
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:342$ne$1104
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_ne_24_1104__Y = reduce_bool<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_memrd_24_1103_24__5c_d__wn__DATA);
	// cells $flatten\s.$procmux$2466 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:339$logic_and$1098
	i_flatten_5c_s_2e__24_procmux_24_2466__Y = (logic_and<1>(p_s_2e_m__awvalid.curr, p_m__awready) ? value<1>{0u} : p_s_2e_m__awvalid.curr);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:129.21-129.28
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:129$ne$755
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_129_24_ne_24_755__Y = reduce_bool<1>(p_c_2e_cc.curr);
	// cells $flatten\c.$procmux$1977 $flatten\c.$procmux$1975
	i_flatten_5c_c_2e__24_procmux_24_1977__Y = (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_act.curr : value<1>{0x1u}) : p_c_2e_act.curr);
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:110$logic_and$745 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:110$lt$744
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_745__Y = logic_and<1>(p_c_2e_running.curr, lt_uu<1>(p_c_2e_t.curr, p_c_2e_n__tiles));
	// connection
	p_s_2e_wbuf_2e_wa = p_c_2e_c__wa.curr;
	// connection
	p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_we = p_s_2e_wbuf_2e_we;
	// connection
	p_s_2e_wbuf_2e_wd = p_c_2e_c__wd.curr;
	// connection
	p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_we = p_s_2e_wbuf_2e_we;
	// connection
	p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_we = p_s_2e_wbuf_2e_we;
	// connection
	p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_we = p_s_2e_wbuf_2e_we;
	// connection
	p_s_2e_rbuf_2e_wa = p_s_2e_rw__wa.curr;
	// connection
	p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_we = p_s_2e_rbuf_2e_we;
	// connection
	p_s_2e_rbuf_2e_wd = p_s_2e_rw__wd.curr;
	// connection
	p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_we = p_s_2e_rbuf_2e_we;
	// connection
	p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_we = p_s_2e_rbuf_2e_we;
	// connection
	p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_we = p_s_2e_rbuf_2e_we;
	// connection
	p_s_2e_desc__we = p_desc__we;
	// connection
	p_s_2e_wbuf_2e_ra = p_s_2e_ch.curr.concat(p_s_2e_coff.curr).val();
	// connection
	p_s_2e_wbuf_2e_re = p_s_2e_wb__re;
	// connection
	p_s_2e_rbuf_2e_ra = p_c_2e_h.curr.concat(p_c_2e_k.curr.slice<10,0>()).val();
	// connection
	p_s_2e_rbuf_2e_re = i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_70_24_logic__and_24_681__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:285.21-285.41
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:285$logic_and$1046
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_285_24_logic__and_24_1046__Y = logic_and<1>(p_s_2e_r__start, p_s_2e_rhn);
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:285$logic_and$1035 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:285$eq$1034
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_285_24_logic__and_24_1035__Y = logic_and<1>(p_s_2e_r__start, not_u<1>(p_s_2e_rhn));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$logic_and$1027 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$eq$1026
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1027__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x7u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$logic_and$1022 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$eq$1021
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1022__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x6u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$logic_and$1017 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$eq$1016
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1017__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x5u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$logic_and$1012 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$eq$1011
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1012__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x4u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$logic_and$1007 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$eq$1006
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1007__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x3u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$logic_and$1002 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$eq$1001
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1002__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x2u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$logic_and$997 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$eq$996
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_997__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x1u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$logic_and$992 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:271$eq$991
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_992__Y = logic_and<1>(p_s_2e_r__issue, logic_not<1>(p_s_2e_fid));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:329.28-329.48
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:329$logic_and$1083
	p_s_2e_wf__pop = logic_and<1>(p_s_2e_m__wvalid, p_m__wready);
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:326$logic_and$1077 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:326$ne$1076 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:326$eq$1075
	p_s_2e_wq__pop = logic_and<1>(logic_not<1>(p_s_2e_cl.curr), reduce_bool<1>(p_s_2e_wq__n.curr));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:343.78-343.82
	// memory \s.d_wn read port 2
	auto tmp_12 = memory_index(p_s_2e_wti, 0, 64);
	CXXRTL_ASSERT(tmp_12.valid && "out of bounds read");
	if(tmp_12.valid) {
		value<12> tmp_13 = memory_p_s_2e_d__wn[tmp_12.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_343_24_memrd_24_1106_24__5c_d__wn__DATA = tmp_13;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_343_24_memrd_24_1106_24__5c_d__wn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:343.58-343.62
	// memory \s.d_wa read port 0
	auto tmp_14 = memory_index(p_s_2e_wti, 0, 64);
	CXXRTL_ASSERT(tmp_14.valid && "out of bounds read");
	if(tmp_14.valid) {
		value<34> tmp_15 = memory_p_s_2e_d__wa[tmp_14.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_343_24_memrd_24_1105_24__5c_d__wa__DATA = tmp_15;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_343_24_memrd_24_1105_24__5c_d__wa__DATA = value<34> {};
	}
	// connection
	p_s_2e_m__bvalid = p_m__bvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:338.17-338.22|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:338.13-338.84
	// cell $flatten\s.$procmux$2439
	i_flatten_5c_s_2e__24_procmux_24_2439__Y = (p_s_2e_start ? value<1>{0u} : p_s_2e_w__act.curr);
	// cells $flatten\c.$procmux$1938 $flatten\c.$procmux$1936
	i_flatten_5c_c_2e__24_procmux_24_1938__Y = (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_k.curr : value<12>{0u}) : p_c_2e_k.curr);
	// cells $flatten\c.$procmux$2062 $flatten\c.$procmux$2060 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:122$add$754
	i_flatten_5c_c_2e__24_procmux_24_2062__Y = (p_c_2e_can ? (p_c_2e_empty ? add_uu<7>(p_c_2e_tiles__done.curr, value<1>{0x1u}) : p_c_2e_tiles__done.curr) : p_c_2e_tiles__done.curr);
	// cells $flatten\c.$procmux$2111 $flatten\c.$procmux$2109
	i_flatten_5c_c_2e__24_procmux_24_2111__Y = (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_t.curr.slice<0>().val() : p_c_2e_c__done__h.curr) : p_c_2e_c__done__h.curr);
	// cells $flatten\c.$procmux$1861 $flatten\c.$procmux$1859
	i_flatten_5c_c_2e__24_procmux_24_1861__Y = (p_c_2e_can ? (p_c_2e_empty ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u});
	// connection
	p_s_2e_clk = p_clk;
	// connection
	p_s_2e_desc__idx = p_desc__idx;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:286.61-286.65
	// memory \s.d_rn read port 0
	auto tmp_16 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_16.valid && "out of bounds read");
	if(tmp_16.valid) {
		value<12> tmp_17 = memory_p_s_2e_d__rn[tmp_16.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_286_24_memrd_24_1047_24__5c_d__rn__DATA = tmp_17;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_286_24_memrd_24_1047_24__5c_d__rn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:286.61-286.65
	// memory \s.d_rn read port 1
	auto tmp_18 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_18.valid && "out of bounds read");
	if(tmp_18.valid) {
		value<12> tmp_19 = memory_p_s_2e_d__rn[tmp_18.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_286_24_memrd_24_1036_24__5c_d__rn__DATA = tmp_19;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_286_24_memrd_24_1036_24__5c_d__rn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:259.74-259.78
	// memory \s.d_rn read port 2
	auto tmp_20 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_20.valid && "out of bounds read");
	if(tmp_20.valid) {
		value<12> tmp_21 = memory_p_s_2e_d__rn[tmp_20.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_259_24_memrd_24_980_24__5c_d__rn__DATA = tmp_21;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_259_24_memrd_24_980_24__5c_d__rn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:259.54-259.58
	// memory \s.d_ra read port 0
	auto tmp_22 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_22.valid && "out of bounds read");
	if(tmp_22.valid) {
		value<34> tmp_23 = memory_p_s_2e_d__ra[tmp_22.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_259_24_memrd_24_979_24__5c_d__ra__DATA = tmp_23;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_259_24_memrd_24_979_24__5c_d__ra__DATA = value<34> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:330.29-330.31
	// memory \s.wq read port 0
	auto tmp_24 = memory_index(p_s_2e_wq__rp.curr, 0, 8);
	CXXRTL_ASSERT(tmp_24.valid && "out of bounds read");
	if(tmp_24.valid) {
		value<21> tmp_25 = memory_p_s_2e_wq[tmp_24.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA = tmp_25;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA = value<21> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:388.27-388.29
	// memory \s.wf read port 0
	auto tmp_26 = memory_index(p_s_2e_wf__rp.curr, 0, 8);
	CXXRTL_ASSERT(tmp_26.valid && "out of bounds read");
	if(tmp_26.valid) {
		value<257> tmp_27 = memory_p_s_2e_wf[tmp_26.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_388_24_memrd_24_1169_24__5c_wf__DATA = tmp_27;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_388_24_memrd_24_1169_24__5c_wf__DATA = value<257> {};
	}
	// connection
	p_s_2e_wbuf_2e_clk = p_s_2e_clk;
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[0].u.$procmux$2133
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2133__Y = (p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[0].u.$procmux$2130
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2130__Y = (p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wd.slice<63,0>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[0].u.$procmux$2127
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2127__Y = (p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[1].u.$procmux$2133
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2133__Y = (p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[1].u.$procmux$2130
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2130__Y = (p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wd.slice<127,64>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[1].u.$procmux$2127
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2127__Y = (p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[2].u.$procmux$2133
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2133__Y = (p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[2].u.$procmux$2130
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2130__Y = (p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wd.slice<191,128>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[2].u.$procmux$2127
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2127__Y = (p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[3].u.$procmux$2133
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2133__Y = (p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[3].u.$procmux$2130
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2130__Y = (p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wd.slice<255,192>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\wbuf.\col[3].u.$procmux$2127
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2127__Y = (p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// connection
	p_s_2e_rbuf_2e_clk = p_s_2e_clk;
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[0].u.$procmux$2133
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2133__Y = (p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[0].u.$procmux$2130
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2130__Y = (p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wd.slice<63,0>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[0].u.$procmux$2127
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2127__Y = (p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[1].u.$procmux$2133
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2133__Y = (p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[1].u.$procmux$2130
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2130__Y = (p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wd.slice<127,64>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[1].u.$procmux$2127
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2127__Y = (p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[2].u.$procmux$2133
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2133__Y = (p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[2].u.$procmux$2130
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2130__Y = (p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wd.slice<191,128>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[2].u.$procmux$2127
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2127__Y = (p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[3].u.$procmux$2133
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2133__Y = (p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[3].u.$procmux$2130
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2130__Y = (p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wd.slice<255,192>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.13-45.15|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.9-45.31
	// cell $flatten\s.\rbuf.\col[3].u.$procmux$2127
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2127__Y = (p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// cells $flatten\s.$procmux$2282 $flatten\s.$procmux$2186 $flatten\s.$procmux$2183
	i_flatten_5c_s_2e__24_procmux_24_2282__Y = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_rst ? value<3>{0u} : (p_s_2e_v2.curr ? p_s_2e_wf__wp.curr : value<3>{0u})));
	// cells $flatten\s.$procmux$2279 $flatten\s.$procmux$2180 $flatten\s.$procmux$2177
	i_flatten_5c_s_2e__24_procmux_24_2279__Y = (p_s_2e_rst ? value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u} : (p_s_2e_rst ? value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u} : (p_s_2e_v2.curr ? p_s_2e_l2.curr.concat(p_s_2e_wbuf_2e_rd).val() : value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u})));
	// cells $flatten\s.$procmux$2276 $flatten\s.$procmux$2464 $flatten\s.$procmux$2461
	i_flatten_5c_s_2e__24_procmux_24_2276__Y = (p_s_2e_rst ? value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u} : (p_s_2e_rst ? value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u} : (p_s_2e_v2.curr ? value<257>{0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu,0x1u} : value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u})));
	// cells $flatten\s.$procmux$2291 $flatten\s.$procmux$2261 $flatten\s.$procmux$2258 $flatten\s.$procmux$2243 $flatten\s.$procmux$2240 $flatten\s.$procmux$2237 $flatten\s.$procmux$2216 $flatten\s.$procmux$2213 $flatten\s.$procmux$2210 $flatten\s.$procmux$2207
	i_flatten_5c_s_2e__24_procmux_24_2291__Y = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_rst ? value<3>{0u} : (p_s_2e_w__start ? value<3>{0u} : (p_s_2e_rst ? value<3>{0u} : (p_s_2e_w__start ? value<3>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? value<3>{0u} : (p_s_2e_rst ? value<3>{0u} : (p_s_2e_w__start ? value<3>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? value<3>{0u} : (p_s_2e_w__issue ? p_s_2e_wq__wp.curr : value<3>{0u}))))))))));
	// cells $flatten\s.$procmux$2288 $flatten\s.$procmux$2255 $flatten\s.$procmux$2252 $flatten\s.$procmux$2234 $flatten\s.$procmux$2231 $flatten\s.$procmux$2228 $flatten\s.$procmux$2204 $flatten\s.$procmux$2201 $flatten\s.$procmux$2198 $flatten\s.$procmux$2195 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349$eq$1118
	i_flatten_5c_s_2e__24_procmux_24_2288__Y = (p_s_2e_rst ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? value<21>{0u} : (p_s_2e_w__issue ? eq_uu<1>(p_s_2e_w__rem.curr, value<4>{0u}.concat(p_s_2e_wlen).val()).concat(p_s_2e_w__h.curr).concat(p_s_2e_w__off.curr).concat(p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_876_2e__24_result).val() : value<21>{0u}))))))))));
	// cells $flatten\s.$procmux$2285 $flatten\s.$procmux$2249 $flatten\s.$procmux$2246 $flatten\s.$procmux$2225 $flatten\s.$procmux$2222 $flatten\s.$procmux$2219 $flatten\s.$procmux$2345 $flatten\s.$procmux$2342 $flatten\s.$procmux$2339 $flatten\s.$procmux$2336
	i_flatten_5c_s_2e__24_procmux_24_2285__Y = (p_s_2e_rst ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? value<21>{0u} : (p_s_2e_w__issue ? value<21>{0x1fffffu} : value<21>{0u}))))))))));
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$2999
	i_flatten_5c_s_2e__24_procmux_24_2999__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$2996
	i_flatten_5c_s_2e__24_procmux_24_2996__Y = (p_s_2e_desc__we ? p_desc__fence : value<1>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$2993
	i_flatten_5c_s_2e__24_procmux_24_2993__Y = (p_s_2e_desc__we ? value<1>{0x1u} : value<1>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3008
	i_flatten_5c_s_2e__24_procmux_24_3008__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3005
	i_flatten_5c_s_2e__24_procmux_24_3005__Y = (p_s_2e_desc__we ? p_desc__mode : value<2>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3002
	i_flatten_5c_s_2e__24_procmux_24_3002__Y = (p_s_2e_desc__we ? value<2>{0x3u} : value<2>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3017
	i_flatten_5c_s_2e__24_procmux_24_3017__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3014
	i_flatten_5c_s_2e__24_procmux_24_3014__Y = (p_s_2e_desc__we ? p_desc__wr__beats : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3011
	i_flatten_5c_s_2e__24_procmux_24_3011__Y = (p_s_2e_desc__we ? value<12>{0xfffu} : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3026
	i_flatten_5c_s_2e__24_procmux_24_3026__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3023
	i_flatten_5c_s_2e__24_procmux_24_3023__Y = (p_s_2e_desc__we ? p_desc__wr__addr : value<34>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3020
	i_flatten_5c_s_2e__24_procmux_24_3020__Y = (p_s_2e_desc__we ? value<34>{0xffffffffu,0x3u} : value<34>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3035
	i_flatten_5c_s_2e__24_procmux_24_3035__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3032
	i_flatten_5c_s_2e__24_procmux_24_3032__Y = (p_s_2e_desc__we ? p_desc__rd__beats : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3029
	i_flatten_5c_s_2e__24_procmux_24_3029__Y = (p_s_2e_desc__we ? value<12>{0xfffu} : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3044
	i_flatten_5c_s_2e__24_procmux_24_3044__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3041
	i_flatten_5c_s_2e__24_procmux_24_3041__Y = (p_s_2e_desc__we ? p_desc__rd__addr : value<34>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.31-169.38|hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.27-173.8
	// cell $flatten\s.$procmux$3038
	i_flatten_5c_s_2e__24_procmux_24_3038__Y = (p_s_2e_desc__we ? value<34>{0xffffffffu,0x3u} : value<34>{0u,0u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	// memory \s.wbuf.col[0].u.mem read port 0
	auto tmp_28 = memory_index(p_s_2e_wbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_28.valid && "out of bounds read");
	if(tmp_28.valid) {
		value<64> tmp_29 = memory_p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_mem[tmp_28.index];
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = tmp_29;
	} else {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	// memory \s.wbuf.col[1].u.mem read port 0
	auto tmp_30 = memory_index(p_s_2e_wbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_30.valid && "out of bounds read");
	if(tmp_30.valid) {
		value<64> tmp_31 = memory_p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_mem[tmp_30.index];
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = tmp_31;
	} else {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	// memory \s.wbuf.col[2].u.mem read port 0
	auto tmp_32 = memory_index(p_s_2e_wbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_32.valid && "out of bounds read");
	if(tmp_32.valid) {
		value<64> tmp_33 = memory_p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_mem[tmp_32.index];
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = tmp_33;
	} else {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	// memory \s.wbuf.col[3].u.mem read port 0
	auto tmp_34 = memory_index(p_s_2e_wbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_34.valid && "out of bounds read");
	if(tmp_34.valid) {
		value<64> tmp_35 = memory_p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_mem[tmp_34.index];
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = tmp_35;
	} else {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	// memory \s.rbuf.col[0].u.mem read port 0
	auto tmp_36 = memory_index(p_s_2e_rbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_36.valid && "out of bounds read");
	if(tmp_36.valid) {
		value<64> tmp_37 = memory_p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_mem[tmp_36.index];
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = tmp_37;
	} else {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	// memory \s.rbuf.col[1].u.mem read port 0
	auto tmp_38 = memory_index(p_s_2e_rbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_38.valid && "out of bounds read");
	if(tmp_38.valid) {
		value<64> tmp_39 = memory_p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_mem[tmp_38.index];
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = tmp_39;
	} else {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	// memory \s.rbuf.col[2].u.mem read port 0
	auto tmp_40 = memory_index(p_s_2e_rbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_40.valid && "out of bounds read");
	if(tmp_40.valid) {
		value<64> tmp_41 = memory_p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_mem[tmp_40.index];
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = tmp_41;
	} else {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:46.22-46.25
	// memory \s.rbuf.col[3].u.mem read port 0
	auto tmp_42 = memory_index(p_s_2e_rbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_42.valid && "out of bounds read");
	if(tmp_42.valid) {
		value<64> tmp_43 = memory_p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_mem[tmp_42.index];
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = tmp_43;
	} else {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA = value<64> {};
	}
	// connection
	p_s_2e_wf__head = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_388_24_memrd_24_1169_24__5c_wf__DATA;
	// connection
	p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_clk = p_s_2e_wbuf_2e_clk;
	// connection
	p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_clk = p_s_2e_wbuf_2e_clk;
	// connection
	p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_clk = p_s_2e_wbuf_2e_clk;
	// connection
	p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_clk = p_s_2e_wbuf_2e_clk;
	// connection
	p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_clk = p_s_2e_rbuf_2e_clk;
	// connection
	p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_clk = p_s_2e_rbuf_2e_clk;
	// connection
	p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_clk = p_s_2e_rbuf_2e_clk;
	// connection
	p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_clk = p_s_2e_rbuf_2e_clk;
	// connection
	p_c_2e_clk = p_clk;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	// memory \s.wbuf.col[0].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_44 = memory_index(i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2133__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_44.valid && "out of bounds write");
		if (tmp_44.valid) {
			memory_p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_mem.update(tmp_44.index, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2130__Y, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2127__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	// memory \s.wbuf.col[1].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_45 = memory_index(i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2133__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_45.valid && "out of bounds write");
		if (tmp_45.valid) {
			memory_p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_mem.update(tmp_45.index, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2130__Y, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2127__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	// memory \s.wbuf.col[2].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_46 = memory_index(i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2133__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_46.valid && "out of bounds write");
		if (tmp_46.valid) {
			memory_p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_mem.update(tmp_46.index, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2130__Y, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2127__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	// memory \s.wbuf.col[3].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_47 = memory_index(i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2133__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_47.valid && "out of bounds write");
		if (tmp_47.valid) {
			memory_p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_mem.update(tmp_47.index, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2130__Y, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2127__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	// memory \s.rbuf.col[0].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_48 = memory_index(i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2133__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_48.valid && "out of bounds write");
		if (tmp_48.valid) {
			memory_p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_mem.update(tmp_48.index, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2130__Y, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2127__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	// memory \s.rbuf.col[1].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_49 = memory_index(i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2133__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_49.valid && "out of bounds write");
		if (tmp_49.valid) {
			memory_p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_mem.update(tmp_49.index, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2130__Y, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2127__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	// memory \s.rbuf.col[2].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_50 = memory_index(i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2133__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_50.valid && "out of bounds write");
		if (tmp_50.valid) {
			memory_p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_mem.update(tmp_50.index, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2130__Y, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2127__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30
	// memory \s.rbuf.col[3].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_51 = memory_index(i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2133__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_51.valid && "out of bounds write");
		if (tmp_51.valid) {
			memory_p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_mem.update(tmp_51.index, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2130__Y, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2127__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367.27-367.51
	// memory \s.wf write port 0
	if (posedge_p_clk) {
		auto tmp_52 = memory_index(i_flatten_5c_s_2e__24_procmux_24_2282__Y, 0, 8);
		CXXRTL_ASSERT(tmp_52.valid && "out of bounds write");
		if (tmp_52.valid) {
			memory_p_s_2e_wf.update(tmp_52.index, i_flatten_5c_s_2e__24_procmux_24_2279__Y, i_flatten_5c_s_2e__24_procmux_24_2276__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349.17-349.83
	// memory \s.wq write port 0
	if (posedge_p_clk) {
		auto tmp_53 = memory_index(i_flatten_5c_s_2e__24_procmux_24_2291__Y, 0, 8);
		CXXRTL_ASSERT(tmp_53.valid && "out of bounds write");
		if (tmp_53.valid) {
			memory_p_s_2e_wq.update(tmp_53.index, i_flatten_5c_s_2e__24_procmux_24_2288__Y, i_flatten_5c_s_2e__24_procmux_24_2285__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.42-172.70
	// memory \s.d_fe write port 0
	if (posedge_p_clk) {
		auto tmp_54 = memory_index(i_flatten_5c_s_2e__24_procmux_24_2999__Y, 0, 64);
		CXXRTL_ASSERT(tmp_54.valid && "out of bounds write");
		if (tmp_54.valid) {
			memory_p_s_2e_d__fe.update(tmp_54.index, i_flatten_5c_s_2e__24_procmux_24_2996__Y, i_flatten_5c_s_2e__24_procmux_24_2993__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.9-172.36
	// memory \s.d_md write port 0
	if (posedge_p_clk) {
		auto tmp_55 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3008__Y, 0, 64);
		CXXRTL_ASSERT(tmp_55.valid && "out of bounds write");
		if (tmp_55.valid) {
			memory_p_s_2e_d__md.update(tmp_55.index, i_flatten_5c_s_2e__24_procmux_24_3005__Y, i_flatten_5c_s_2e__24_procmux_24_3002__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.42-171.73
	// memory \s.d_wn write port 0
	if (posedge_p_clk) {
		auto tmp_56 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3017__Y, 0, 64);
		CXXRTL_ASSERT(tmp_56.valid && "out of bounds write");
		if (tmp_56.valid) {
			memory_p_s_2e_d__wn.update(tmp_56.index, i_flatten_5c_s_2e__24_procmux_24_3014__Y, i_flatten_5c_s_2e__24_procmux_24_3011__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.9-171.39
	// memory \s.d_wa write port 0
	if (posedge_p_clk) {
		auto tmp_57 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3026__Y, 0, 64);
		CXXRTL_ASSERT(tmp_57.valid && "out of bounds write");
		if (tmp_57.valid) {
			memory_p_s_2e_d__wa.update(tmp_57.index, i_flatten_5c_s_2e__24_procmux_24_3023__Y, i_flatten_5c_s_2e__24_procmux_24_3020__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.42-170.73
	// memory \s.d_rn write port 0
	if (posedge_p_clk) {
		auto tmp_58 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3035__Y, 0, 64);
		CXXRTL_ASSERT(tmp_58.valid && "out of bounds write");
		if (tmp_58.valid) {
			memory_p_s_2e_d__rn.update(tmp_58.index, i_flatten_5c_s_2e__24_procmux_24_3032__Y, i_flatten_5c_s_2e__24_procmux_24_3029__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.9-170.39
	// memory \s.d_ra write port 0
	if (posedge_p_clk) {
		auto tmp_59 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3044__Y, 0, 64);
		CXXRTL_ASSERT(tmp_59.valid && "out of bounds write");
		if (tmp_59.valid) {
			memory_p_s_2e_d__ra.update(tmp_59.index, i_flatten_5c_s_2e__24_procmux_24_3041__Y, i_flatten_5c_s_2e__24_procmux_24_3038__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[0].u.$procdff$3119
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2127__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[0].u.$procdff$3118
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2130__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[0].u.$procdff$3117
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2133__Y;
	}
	// cells $flatten\s.\wbuf.\col[0].u.$procdff$3116 $flatten\s.\wbuf.\col[0].u.$procmux$2135
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q.next = (p_s_2e_wbuf_2e_re ? i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA : p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[0].u.$procdff$3115
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd.next = p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[1].u.$procdff$3119
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2127__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[1].u.$procdff$3118
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2130__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[1].u.$procdff$3117
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2133__Y;
	}
	// cells $flatten\s.\wbuf.\col[1].u.$procdff$3116 $flatten\s.\wbuf.\col[1].u.$procmux$2135
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q.next = (p_s_2e_wbuf_2e_re ? i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA : p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[1].u.$procdff$3115
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd.next = p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[2].u.$procdff$3119
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2127__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[2].u.$procdff$3118
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2130__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[2].u.$procdff$3117
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2133__Y;
	}
	// cells $flatten\s.\wbuf.\col[2].u.$procdff$3116 $flatten\s.\wbuf.\col[2].u.$procmux$2135
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q.next = (p_s_2e_wbuf_2e_re ? i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA : p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[2].u.$procdff$3115
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd.next = p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[3].u.$procdff$3119
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2127__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[3].u.$procdff$3118
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2130__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[3].u.$procdff$3117
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2133__Y;
	}
	// cells $flatten\s.\wbuf.\col[3].u.$procdff$3116 $flatten\s.\wbuf.\col[3].u.$procmux$2135
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q.next = (p_s_2e_wbuf_2e_re ? i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA : p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\wbuf.\col[3].u.$procdff$3115
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd.next = p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[0].u.$procdff$3119
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2127__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[0].u.$procdff$3118
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2130__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[0].u.$procdff$3117
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2133__Y;
	}
	// cells $flatten\s.\rbuf.\col[0].u.$procdff$3116 $flatten\s.\rbuf.\col[0].u.$procmux$2135
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q.next = (p_s_2e_rbuf_2e_re ? i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA : p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[0].u.$procdff$3115
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd.next = p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[1].u.$procdff$3119
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2127__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[1].u.$procdff$3118
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2130__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[1].u.$procdff$3117
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2133__Y;
	}
	// cells $flatten\s.\rbuf.\col[1].u.$procdff$3116 $flatten\s.\rbuf.\col[1].u.$procmux$2135
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q.next = (p_s_2e_rbuf_2e_re ? i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA : p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[1].u.$procdff$3115
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd.next = p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[2].u.$procdff$3119
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2127__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[2].u.$procdff$3118
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2130__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[2].u.$procdff$3117
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2133__Y;
	}
	// cells $flatten\s.\rbuf.\col[2].u.$procdff$3116 $flatten\s.\rbuf.\col[2].u.$procmux$2135
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q.next = (p_s_2e_rbuf_2e_re ? i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA : p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[2].u.$procdff$3115
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd.next = p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[3].u.$procdff$3119
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2127__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[3].u.$procdff$3118
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2130__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[3].u.$procdff$3117
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2133__Y;
	}
	// cells $flatten\s.\rbuf.\col[3].u.$procdff$3116 $flatten\s.\rbuf.\col[3].u.$procmux$2135
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q.next = (p_s_2e_rbuf_2e_re ? i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_46_24_memrd_24_658_24__5c_mem__DATA : p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:44.5-48.8
	// cell $flatten\s.\rbuf.\col[3].u.$procdff$3115
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd.next = p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3202
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__DATA.next = i_flatten_5c_s_2e__24_procmux_24_2996__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3201
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_2999__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3200
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__EN.next = i_flatten_5c_s_2e__24_procmux_24_3002__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3199
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3005__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3198
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3008__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3197
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__EN.next = i_flatten_5c_s_2e__24_procmux_24_3011__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3196
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3014__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3195
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3017__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3194
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__EN.next = i_flatten_5c_s_2e__24_procmux_24_3020__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3193
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3023__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3192
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3026__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3191
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__EN.next = i_flatten_5c_s_2e__24_procmux_24_3029__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3190
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3032__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3189
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3035__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3188
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__EN.next = i_flatten_5c_s_2e__24_procmux_24_3038__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3187
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3041__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3186
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3044__Y;
	}
	// cells $flatten\s.$procdff$3185 $flatten\s.$procmux$2665 $flatten\s.$procmux$2662 $flatten\s.$procmux$2659 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:288$logic_and$1049 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:288$add$1050
	if (posedge_p_clk) {
		p_s_2e_rgot_5b_1_5d_.next = (p_s_2e_rst ? p_s_2e_rgot_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_285_24_logic__and_24_1046__Y ? value<12>{0u} : (logic_and<1>(p_s_2e_m__rvalid, p_s_2e_rh) ? add_uu<12>(p_s_2e_rgot_5b_1_5d_.curr, value<1>{0x1u}) : p_s_2e_rgot_5b_1_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3184 $flatten\s.$procmux$2673 $flatten\s.$procmux$2670 $flatten\s.$procmux$2667 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:288$logic_and$1038 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:288$eq$1037 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:288$add$1039
	if (posedge_p_clk) {
		p_s_2e_rgot_5b_0_5d_.next = (p_s_2e_rst ? p_s_2e_rgot_5b_0_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_285_24_logic__and_24_1035__Y ? value<12>{0u} : (logic_and<1>(p_s_2e_m__rvalid, not_u<1>(p_s_2e_rh)) ? add_uu<12>(p_s_2e_rgot_5b_0_5d_.curr, value<1>{0x1u}) : p_s_2e_rgot_5b_0_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3183 $flatten\s.$procmux$2679 $flatten\s.$procmux$2676
	if (posedge_p_clk) {
		p_s_2e_rneed_5b_1_5d_.next = (p_s_2e_rst ? p_s_2e_rneed_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_285_24_logic__and_24_1046__Y ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_286_24_memrd_24_1047_24__5c_d__rn__DATA : p_s_2e_rneed_5b_1_5d_.curr));
	}
	// cells $flatten\s.$procdff$3182 $flatten\s.$procmux$2685 $flatten\s.$procmux$2682
	if (posedge_p_clk) {
		p_s_2e_rneed_5b_0_5d_.next = (p_s_2e_rst ? p_s_2e_rneed_5b_0_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_285_24_logic__and_24_1035__Y ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_286_24_memrd_24_1036_24__5c_d__rn__DATA : p_s_2e_rneed_5b_0_5d_.curr));
	}
	// cells $flatten\s.$procdff$3181 $flatten\s.$procmux$2693 $flatten\s.$procmux$2690 $flatten\s.$procmux$2687 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:274$add$1030
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_7_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_7_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1027__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1029__Y ? add_uu<11>(p_s_2e_idoff_5b_7_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_7_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3180 $flatten\s.$procmux$2701 $flatten\s.$procmux$2698 $flatten\s.$procmux$2695 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:274$add$1025
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_6_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_6_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1022__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1024__Y ? add_uu<11>(p_s_2e_idoff_5b_6_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_6_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3179 $flatten\s.$procmux$2709 $flatten\s.$procmux$2706 $flatten\s.$procmux$2703 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:274$add$1020
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_5_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_5_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1017__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1019__Y ? add_uu<11>(p_s_2e_idoff_5b_5_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_5_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3178 $flatten\s.$procmux$2717 $flatten\s.$procmux$2714 $flatten\s.$procmux$2711 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:274$add$1015
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_4_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_4_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1012__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1014__Y ? add_uu<11>(p_s_2e_idoff_5b_4_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_4_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3177 $flatten\s.$procmux$2725 $flatten\s.$procmux$2722 $flatten\s.$procmux$2719 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:274$add$1010
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_3_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_3_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1007__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1009__Y ? add_uu<11>(p_s_2e_idoff_5b_3_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_3_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3176 $flatten\s.$procmux$2733 $flatten\s.$procmux$2730 $flatten\s.$procmux$2727 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:274$add$1005
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_2_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_2_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1002__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1004__Y ? add_uu<11>(p_s_2e_idoff_5b_2_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_2_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3175 $flatten\s.$procmux$2741 $flatten\s.$procmux$2738 $flatten\s.$procmux$2735 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:274$add$1000
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_1_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_997__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_999__Y ? add_uu<11>(p_s_2e_idoff_5b_1_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_1_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3174 $flatten\s.$procmux$2749 $flatten\s.$procmux$2746 $flatten\s.$procmux$2743 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:274$add$995
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_0_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_0_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_992__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_994__Y ? add_uu<11>(p_s_2e_idoff_5b_0_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_0_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3173 $flatten\s.$procmux$2762
	if (posedge_p_clk) {
		p_s_2e_ir.next = (p_s_2e_rst ? p_s_2e_ir.curr : value<32>{0x2u});
	}
	// cells $flatten\s.$procdff$3172 $flatten\s.$procmux$2642 $flatten\s.$procmux$2639 $flatten\s.$procmux$2626 $flatten\s.$procmux$2623 $flatten\s.$procmux$2610 $flatten\s.$procmux$2607 $flatten\s.$procmux$2594 $flatten\s.$procmux$2591 $flatten\s.$procmux$2578 $flatten\s.$procmux$2575 $flatten\s.$procmux$2562 $flatten\s.$procmux$2559 $flatten\s.$procmux$2546 $flatten\s.$procmux$2543 $flatten\s.$procmux$2843 $flatten\s.$procmux$2840
	if (posedge_p_clk) {
		p_s_2e_idh.next = (p_s_2e_rst ? p_s_2e_idh.curr.slice<7>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1027__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<7>().val())).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<6>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1022__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<6>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<5>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1017__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<5>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<4>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1012__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<4>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<3>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1007__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<3>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<2>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1002__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<2>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<1>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_997__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<1>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<0>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_992__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<0>().val()))).val();
	}
	// cells $flatten\s.$procdff$3171 $flatten\s.$procmux$2652 $flatten\s.$procmux$2649 $flatten\s.$procmux$2646 $flatten\s.$procmux$2644 $flatten\s.$procmux$2636 $flatten\s.$procmux$2633 $flatten\s.$procmux$2630 $flatten\s.$procmux$2628 $flatten\s.$procmux$2620 $flatten\s.$procmux$2617 $flatten\s.$procmux$2614 $flatten\s.$procmux$2612 $flatten\s.$procmux$2604 $flatten\s.$procmux$2601 $flatten\s.$procmux$2598 $flatten\s.$procmux$2596 $flatten\s.$procmux$2588 $flatten\s.$procmux$2585 $flatten\s.$procmux$2582 $flatten\s.$procmux$2580 $flatten\s.$procmux$2572 $flatten\s.$procmux$2569 $flatten\s.$procmux$2566 $flatten\s.$procmux$2564 $flatten\s.$procmux$2556 $flatten\s.$procmux$2553 $flatten\s.$procmux$2550 $flatten\s.$procmux$2548 $flatten\s.$procmux$2759 $flatten\s.$procmux$2756 $flatten\s.$procmux$2753 $flatten\s.$procmux$2751
	if (posedge_p_clk) {
		p_s_2e_idbusy.next = (p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1027__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1029__Y ? (p_s_2e_m__rlast ? value<1>{0u} : p_s_2e_idbusy.curr.slice<7>().val()) : p_s_2e_idbusy.curr.slice<7>().val()))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1022__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1024__Y ? (p_s_2e_m__rlast ? value<1>{0u} : p_s_2e_idbusy.curr.slice<6>().val()) : p_s_2e_idbusy.curr.slice<6>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1017__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1019__Y ? (p_s_2e_m__rlast ? value<1>{0u} : p_s_2e_idbusy.curr.slice<5>().val()) : p_s_2e_idbusy.curr.slice<5>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1012__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1014__Y ? (p_s_2e_m__rlast ? value<1>{0u} : p_s_2e_idbusy.curr.slice<4>().val()) : p_s_2e_idbusy.curr.slice<4>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1007__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1009__Y ? (p_s_2e_m__rlast ? value<1>{0u} : p_s_2e_idbusy.curr.slice<3>().val()) : p_s_2e_idbusy.curr.slice<3>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_1002__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_1004__Y ? (p_s_2e_m__rlast ? value<1>{0u} : p_s_2e_idbusy.curr.slice<2>().val()) : p_s_2e_idbusy.curr.slice<2>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_997__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_999__Y ? (p_s_2e_m__rlast ? value<1>{0u} : p_s_2e_idbusy.curr.slice<1>().val()) : p_s_2e_idbusy.curr.slice<1>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_271_24_logic__and_24_992__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_273_24_logic__and_24_994__Y ? (p_s_2e_m__rlast ? value<1>{0u} : p_s_2e_idbusy.curr.slice<0>().val()) : p_s_2e_idbusy.curr.slice<0>().val())))).val();
	}
	// cells $flatten\s.$procdff$3170 $flatten\s.$procmux$2533 $flatten\s.$procmux$2530 $flatten\s.$procmux$2527 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:289$logic_and$1042 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:289$eq$1041 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:289$eq$1040 $flatten\s.$procmux$2524 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:291$logic_and$1044 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:291$eq$1043 $flatten\s.$procmux$2522 $flatten\s.$procmux$2520 $flatten\s.$procmux$2517 $flatten\s.$procmux$2514 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:289$logic_and$1053 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:289$eq$1052 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:289$eq$1051 $flatten\s.$procmux$2511 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:291$logic_and$1055 $flatten\s.$procmux$2509
	if (posedge_p_clk) {
		p_s_2e_rbs.next = (p_s_2e_rst ? value<2>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_285_24_logic__and_24_1046__Y ? value<2>{0x1u} : (logic_and<1>(eq_uu<1>(p_s_2e_rbs.curr.slice<3,2>().val(), value<2>{0x1u}), eq_uu<1>(p_s_2e_rgot_5b_1_5d_.curr, p_s_2e_rneed_5b_1_5d_.curr)) ? value<2>{0x2u} : (logic_and<1>(p_s_2e_c__done, p_s_2e_c__done__h) ? value<2>{0u} : (p_s_2e_start ? value<2>{0u} : p_s_2e_rbs.curr.slice<3,2>().val()))))).concat((p_s_2e_rst ? value<2>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_285_24_logic__and_24_1035__Y ? value<2>{0x1u} : (logic_and<1>(eq_uu<1>(p_s_2e_rbs.curr.slice<1,0>().val(), value<2>{0x1u}), eq_uu<1>(p_s_2e_rgot_5b_0_5d_.curr, p_s_2e_rneed_5b_0_5d_.curr)) ? value<2>{0x2u} : (logic_and<1>(p_s_2e_c__done, not_u<1>(p_s_2e_c__done__h)) ? value<2>{0u} : (p_s_2e_start ? value<2>{0u} : p_s_2e_rbs.curr.slice<1,0>().val())))))).val();
	}
	// cells $flatten\s.$procdff$3169 $flatten\s.$procmux$2780 $flatten\s.$procmux$2777 $flatten\s.$procmux$2774 $flatten\s.$procmux$2771 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:266$add$989
	if (posedge_p_clk) {
		p_s_2e_r__off.next = (p_s_2e_rst ? p_s_2e_r__off.curr : (p_s_2e_r__start ? value<11>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_261_24_logic__and_24_985__Y ? p_s_2e_r__off.curr : (p_s_2e_r__issue ? add_uu<11>(p_s_2e_r__off.curr, p_s_2e_rlen) : p_s_2e_r__off.curr))));
	}
	// cells $flatten\s.$procdff$3168 $flatten\s.$procmux$2791 $flatten\s.$procmux$2788 $flatten\s.$procmux$2785 $flatten\s.$procmux$2782 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:267$sub$990
	if (posedge_p_clk) {
		p_s_2e_r__rem.next = (p_s_2e_rst ? p_s_2e_r__rem.curr : (p_s_2e_r__start ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_259_24_memrd_24_980_24__5c_d__rn__DATA : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_261_24_logic__and_24_985__Y ? p_s_2e_r__rem.curr : (p_s_2e_r__issue ? sub_uu<12>(p_s_2e_r__rem.curr, p_s_2e_rlen) : p_s_2e_r__rem.curr))));
	}
	// cells $flatten\s.$procdff$3167 $flatten\s.$procmux$2802 $flatten\s.$procmux$2799 $flatten\s.$procmux$2796 $flatten\s.$procmux$2793 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:265$add$988
	if (posedge_p_clk) {
		p_s_2e_r__addr.next = (p_s_2e_rst ? p_s_2e_r__addr.curr : (p_s_2e_r__start ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_259_24_memrd_24_979_24__5c_d__ra__DATA : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_261_24_logic__and_24_985__Y ? p_s_2e_r__addr.curr : (p_s_2e_r__issue ? add_uu<34>(p_s_2e_r__addr.curr, value<21>{0u}.concat(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_200_24_ternary_24_1211__Y).concat(value<5>{0u}).val()) : p_s_2e_r__addr.curr))));
	}
	// cells $flatten\s.$procdff$3166 $flatten\s.$procmux$2808 $flatten\s.$procmux$2805
	if (posedge_p_clk) {
		p_s_2e_r__h.next = (p_s_2e_rst ? p_s_2e_r__h.curr : (p_s_2e_r__start ? p_s_2e_r__tile.curr.slice<0>().val() : p_s_2e_r__h.curr));
	}
	// cells $flatten\s.$procdff$3165 $flatten\s.$procmux$2819 $flatten\s.$procmux$2816 $flatten\s.$procmux$2813 $flatten\s.$procmux$2810
	if (posedge_p_clk) {
		p_s_2e_r__act.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_r__start ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_261_24_logic__and_24_985__Y ? value<1>{0u} : (p_s_2e_start ? value<1>{0u} : p_s_2e_r__act.curr))));
	}
	// cells $flatten\s.$procdff$3164 $flatten\s.$procmux$2827 $flatten\s.$procmux$2824 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:260$add$981 $flatten\s.$procmux$2821
	if (posedge_p_clk) {
		p_s_2e_r__tile.next = (p_s_2e_rst ? value<7>{0u} : (p_s_2e_r__start ? add_uu<7>(p_s_2e_r__tile.curr, value<1>{0x1u}) : (p_s_2e_start ? value<7>{0u} : p_s_2e_r__tile.curr)));
	}
	// cells $flatten\s.$procdff$3163 $flatten\s.$procmux$2832 $flatten\s.$procmux$2829
	if (posedge_p_clk) {
		p_s_2e_rw__wd.next = (p_s_2e_rst ? p_s_2e_rw__wd.curr : (p_s_2e_m__rvalid ? p_m__rdata : p_s_2e_rw__wd.curr));
	}
	// cells $flatten\s.$procdff$3162 $flatten\s.$procmux$2837 $flatten\s.$procmux$2834 $flatten\s.$procmux$2897 $flatten\s.$procmux$2903 $flatten\s.$procmux$2909 $flatten\s.$procmux$2915 $flatten\s.$procmux$2921 $flatten\s.$procmux$2927 $flatten\s.$procmux$2933 $flatten\s.$procmux$2939
	if (posedge_p_clk) {
		p_s_2e_rw__wa.next = (p_s_2e_rst ? p_s_2e_rw__wa.curr : (p_s_2e_m__rvalid ? p_s_2e_rh.concat((i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_975__Y ? p_s_2e_idoff_5b_7_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_974__Y ? p_s_2e_idoff_5b_6_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_973__Y ? p_s_2e_idoff_5b_5_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_972__Y ? p_s_2e_idoff_5b_4_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_971__Y ? p_s_2e_idoff_5b_3_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_970__Y ? p_s_2e_idoff_5b_2_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_969__Y ? p_s_2e_idoff_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_968__Y ? p_s_2e_idoff_5b_0_5d_.curr : value<11>{0u}))))))))).val() : p_s_2e_rw__wa.curr));
	}
	// cells $flatten\s.$procdff$3161 $flatten\s.$procmux$2657 $flatten\s.$procmux$2654
	if (posedge_p_clk) {
		p_s_2e_rw__we.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_m__rvalid ? value<1>{0x1u} : value<1>{0u}));
	}
	// cells $flatten\s.$procdff$3160 $flatten\s.$procmux$2540 $flatten\s.$procmux$2537 $flatten\s.$procmux$2535 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:280$ne$1031 $flatten\s.$procmux$2769 $flatten\s.$procmux$2766 $flatten\s.$procmux$2764 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:281$shiftx$1032
	if (posedge_p_clk) {
		p_s_2e_err__r.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_m__rvalid ? (shiftx_uu<1>(p_s_2e_idbusy.curr, p_s_2e_m__rid) ? p_s_2e_err__r.curr.slice<1>().val() : value<1>{0x1u}) : p_s_2e_err__r.curr.slice<1>().val())).concat((p_s_2e_rst ? value<1>{0u} : (p_s_2e_m__rvalid ? (reduce_bool<1>(p_m__rresp) ? value<1>{0x1u} : p_s_2e_err__r.curr.slice<0>().val()) : p_s_2e_err__r.curr.slice<0>().val()))).val();
	}
	// cells $flatten\s.$procdff$3159 $flatten\s.$procmux$2848 $flatten\s.$procmux$2845 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:256$gt$977
	if (posedge_p_clk) {
		p_s_2e_max__rd__out.next = (p_s_2e_rst ? value<4>{0u} : (gt_uu<1>(p_s_2e_nbusy, p_s_2e_max__rd__out.curr) ? p_s_2e_nbusy : p_s_2e_max__rd__out.curr));
	}
	// cells $flatten\s.$procdff$3158 $flatten\s.$procmux$2861 $flatten\s.$procmux$2858 $flatten\s.$procmux$2855 $flatten\s.$procmux$2852
	if (posedge_p_clk) {
		p_s_2e_m__arvalid.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_r__start ? i_flatten_5c_s_2e__24_procmux_24_2850__Y : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_261_24_logic__and_24_985__Y ? i_flatten_5c_s_2e__24_procmux_24_2850__Y : (p_s_2e_r__issue ? value<1>{0x1u} : i_flatten_5c_s_2e__24_procmux_24_2850__Y))));
	}
	// cells $flatten\s.$procdff$3157 $flatten\s.$procmux$2872 $flatten\s.$procmux$2869 $flatten\s.$procmux$2866 $flatten\s.$procmux$2863 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:264$sub$986
	if (posedge_p_clk) {
		p_s_2e_m__arlen.next = (p_s_2e_rst ? p_s_2e_m__arlen.curr : (p_s_2e_r__start ? p_s_2e_m__arlen.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_261_24_logic__and_24_985__Y ? p_s_2e_m__arlen.curr : (p_s_2e_r__issue ? sub_uu<8>(p_s_2e_rlen, value<8>{0x1u}) : p_s_2e_m__arlen.curr))));
	}
	// cells $flatten\s.$procdff$3156 $flatten\s.$procmux$2883 $flatten\s.$procmux$2880 $flatten\s.$procmux$2877 $flatten\s.$procmux$2874
	if (posedge_p_clk) {
		p_s_2e_m__araddr.next = (p_s_2e_rst ? p_s_2e_m__araddr.curr : (p_s_2e_r__start ? p_s_2e_m__araddr.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_261_24_logic__and_24_985__Y ? p_s_2e_m__araddr.curr : (p_s_2e_r__issue ? p_s_2e_r__addr.curr : p_s_2e_m__araddr.curr))));
	}
	// cells $flatten\s.$procdff$3155 $flatten\s.$procmux$2894 $flatten\s.$procmux$2891 $flatten\s.$procmux$2888 $flatten\s.$procmux$2885
	if (posedge_p_clk) {
		p_s_2e_m__arid.next = (p_s_2e_rst ? p_s_2e_m__arid.curr : (p_s_2e_r__start ? p_s_2e_m__arid.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_261_24_logic__and_24_985__Y ? p_s_2e_m__arid.curr : (p_s_2e_r__issue ? p_s_2e_fid : p_s_2e_m__arid.curr))));
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:332.5-387.8
	// cell $flatten\s.$procdff$3154
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__EN.next = i_flatten_5c_s_2e__24_procmux_24_2276__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:332.5-387.8
	// cell $flatten\s.$procdff$3153
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__DATA.next = i_flatten_5c_s_2e__24_procmux_24_2279__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:332.5-387.8
	// cell $flatten\s.$procdff$3152
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_2282__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:332.5-387.8
	// cell $flatten\s.$procdff$3151
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__EN.next = i_flatten_5c_s_2e__24_procmux_24_2285__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:332.5-387.8
	// cell $flatten\s.$procdff$3150
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__DATA.next = i_flatten_5c_s_2e__24_procmux_24_2288__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:332.5-387.8
	// cell $flatten\s.$procdff$3149
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_2291__Y;
	}
	// cells $flatten\s.$procdff$3148 $flatten\s.$procmux$2264 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:369$sub$1137 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:369$add$1136
	if (posedge_p_clk) {
		p_s_2e_wf__n.next = (p_s_2e_rst ? value<4>{0u} : sub_uu<4>(add_uu<4>(p_s_2e_wf__n.curr, p_s_2e_v2.curr), p_s_2e_wf__pop));
	}
	// cells $flatten\s.$procdff$3147 $flatten\s.$procmux$2299 $flatten\s.$procmux$2296 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:368$add$1135
	if (posedge_p_clk) {
		p_s_2e_wf__rp.next = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_wf__pop ? add_uu<3>(p_s_2e_wf__rp.curr, value<1>{0x1u}) : p_s_2e_wf__rp.curr));
	}
	// cells $flatten\s.$procdff$3146 $flatten\s.$procmux$2305 $flatten\s.$procmux$2302 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367$add$1134
	if (posedge_p_clk) {
		p_s_2e_wf__wp.next = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_v2.curr ? add_uu<3>(p_s_2e_wf__wp.curr, value<1>{0x1u}) : p_s_2e_wf__wp.curr));
	}
	// cells $flatten\s.$procdff$3145 $flatten\s.$procmux$2308
	if (posedge_p_clk) {
		p_s_2e_l2.next = (p_s_2e_rst ? p_s_2e_l2.curr : p_s_2e_l1.curr);
	}
	// cells $flatten\s.$procdff$3144 $flatten\s.$procmux$2311 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:365$eq$1130
	if (posedge_p_clk) {
		p_s_2e_l1.next = (p_s_2e_rst ? p_s_2e_l1.curr : eq_uu<1>(p_s_2e_cl.curr, value<8>{0x1u}));
	}
	// cells $flatten\s.$procdff$3143 $flatten\s.$procmux$2267
	if (posedge_p_clk) {
		p_s_2e_v2.next = (p_s_2e_rst ? value<1>{0u} : p_s_2e_v1.curr);
	}
	// cells $flatten\s.$procdff$3142 $flatten\s.$procmux$2270
	if (posedge_p_clk) {
		p_s_2e_v1.next = (p_s_2e_rst ? value<1>{0u} : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_327_24_logic__and_24_1082__Y);
	}
	// cells $flatten\s.$procdff$3141 $flatten\s.$procmux$2192 $flatten\s.$procmux$2189
	if (posedge_p_clk) {
		p_s_2e_ctl.next = (p_s_2e_rst ? p_s_2e_ctl.curr : (p_s_2e_wq__pop ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA.slice<20>().val() : p_s_2e_ctl.curr));
	}
	// cells $flatten\s.$procdff$3140 $flatten\s.$procmux$2317 $flatten\s.$procmux$2314
	if (posedge_p_clk) {
		p_s_2e_ch.next = (p_s_2e_rst ? p_s_2e_ch.curr : (p_s_2e_wq__pop ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA.slice<19>().val() : p_s_2e_ch.curr));
	}
	// cells $flatten\s.$procdff$3139 $flatten\s.$procmux$2325 $flatten\s.$procmux$2322 $flatten\s.$procmux$2319 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:362$add$1128
	if (posedge_p_clk) {
		p_s_2e_coff.next = (p_s_2e_rst ? p_s_2e_coff.curr : (p_s_2e_wq__pop ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA.slice<18,8>().val() : (p_s_2e_wb__re ? add_uu<11>(p_s_2e_coff.curr, value<1>{0x1u}) : p_s_2e_coff.curr)));
	}
	// cells $flatten\s.$procdff$3138 $flatten\s.$procmux$2333 $flatten\s.$procmux$2330 $flatten\s.$procmux$2327 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:363$sub$1129
	if (posedge_p_clk) {
		p_s_2e_cl.next = (p_s_2e_rst ? value<8>{0u} : (p_s_2e_wq__pop ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA.slice<7,0>().val() : (p_s_2e_wb__re ? sub_uu<8>(p_s_2e_cl.curr, value<8>{0x1u}) : p_s_2e_cl.curr)));
	}
	// cells $flatten\s.$procdff$3137 $flatten\s.$procmux$2273 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:356$sub$1126 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:356$add$1125
	if (posedge_p_clk) {
		p_s_2e_wq__n.next = (p_s_2e_rst ? value<4>{0u} : sub_uu<4>(add_uu<4>(p_s_2e_wq__n.curr, p_s_2e_w__issue), p_s_2e_wq__pop));
	}
	// cells $flatten\s.$procdff$3136 $flatten\s.$procmux$2351 $flatten\s.$procmux$2348 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:360$add$1127
	if (posedge_p_clk) {
		p_s_2e_wq__rp.next = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_wq__pop ? add_uu<3>(p_s_2e_wq__rp.curr, value<1>{0x1u}) : p_s_2e_wq__rp.curr));
	}
	// cells $flatten\s.$procdff$3135 $flatten\s.$procmux$2363 $flatten\s.$procmux$2360 $flatten\s.$procmux$2357 $flatten\s.$procmux$2354 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:350$add$1119
	if (posedge_p_clk) {
		p_s_2e_wq__wp.next = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_w__start ? p_s_2e_wq__wp.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? p_s_2e_wq__wp.curr : (p_s_2e_w__issue ? add_uu<3>(p_s_2e_wq__wp.curr, value<1>{0x1u}) : p_s_2e_wq__wp.curr))));
	}
	// cells $flatten\s.$procdff$3134 $flatten\s.$procmux$2167 $flatten\s.$procmux$2164 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:377$logic_and$1142 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:377$eq$1141 $flatten\s.$procmux$2161 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:379$logic_and$1144 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:379$eq$1143 $flatten\s.$procmux$2158 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:381$logic_and$1146 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:381$eq$1145 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:382$ternary$1149 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:382$ne$1148 $flatten\s.$procmux$2155 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:383$logic_and$1154 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:383$eq$1153 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:383$logic_and$1152 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:383$logic_and$1151 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:383$eq$1150 $flatten\s.$procmux$2153 $flatten\s.$procmux$2151 $flatten\s.$procmux$2148 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:377$logic_and$1156 $flatten\s.$procmux$2145 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:379$logic_and$1158 $flatten\s.$procmux$2142 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:381$logic_and$1160 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:382$ternary$1163 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:382$ne$1162 $flatten\s.$procmux$2139 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:383$logic_and$1168 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:383$logic_and$1166 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:383$logic_and$1165 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:383$eq$1164 $flatten\s.$procmux$2137
	if (posedge_p_clk) {
		p_s_2e_wbs.next = (p_s_2e_rst ? value<2>{0u} : (logic_and<1>(p_s_2e_c__done, p_s_2e_c__done__h) ? value<2>{0x2u} : (logic_and<1>(p_s_2e_c__start, p_s_2e_c__start__h) ? value<2>{0x1u} : (logic_and<1>(p_s_2e_w__start, p_s_2e_whn) ? (reduce_bool<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_382_24_memrd_24_1161_24__5c_d__wn__DATA) ? value<2>{0x3u} : value<2>{0u}) : (logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_wb__re, eq_uu<1>(p_s_2e_cl.curr, value<8>{0x1u})), p_s_2e_ctl.curr), p_s_2e_ch.curr) ? value<2>{0u} : (p_s_2e_start ? value<2>{0u} : p_s_2e_wbs.curr.slice<3,2>().val())))))).concat((p_s_2e_rst ? value<2>{0u} : (logic_and<1>(p_s_2e_c__done, not_u<1>(p_s_2e_c__done__h)) ? value<2>{0x2u} : (logic_and<1>(p_s_2e_c__start, not_u<1>(p_s_2e_c__start__h)) ? value<2>{0x1u} : (logic_and<1>(p_s_2e_w__start, not_u<1>(p_s_2e_whn)) ? (reduce_bool<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_382_24_memrd_24_1147_24__5c_d__wn__DATA) ? value<2>{0x3u} : value<2>{0u}) : (logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_wb__re, eq_uu<1>(p_s_2e_cl.curr, value<8>{0x1u})), p_s_2e_ctl.curr), not_u<1>(p_s_2e_ch.curr)) ? value<2>{0u} : (p_s_2e_start ? value<2>{0u} : p_s_2e_wbs.curr.slice<1,0>().val()))))))).val();
	}
	// cells $flatten\s.$procdff$3133 $flatten\s.$procmux$2384 $flatten\s.$procmux$2381 $flatten\s.$procmux$2379 $flatten\s.$procmux$2376 $flatten\s.$procmux$2373 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:352$add$1122
	if (posedge_p_clk) {
		p_s_2e_w__off.next = (p_s_2e_rst ? p_s_2e_w__off.curr : (p_s_2e_w__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_ne_24_1104__Y ? value<11>{0u} : p_s_2e_w__off.curr) : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? p_s_2e_w__off.curr : (p_s_2e_w__issue ? add_uu<11>(p_s_2e_w__off.curr, p_s_2e_wlen) : p_s_2e_w__off.curr))));
	}
	// cells $flatten\s.$procdff$3132 $flatten\s.$procmux$2398 $flatten\s.$procmux$2395 $flatten\s.$procmux$2393 $flatten\s.$procmux$2390 $flatten\s.$procmux$2387 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:353$sub$1123
	if (posedge_p_clk) {
		p_s_2e_w__rem.next = (p_s_2e_rst ? p_s_2e_w__rem.curr : (p_s_2e_w__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_ne_24_1104__Y ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_343_24_memrd_24_1106_24__5c_d__wn__DATA : p_s_2e_w__rem.curr) : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? p_s_2e_w__rem.curr : (p_s_2e_w__issue ? sub_uu<12>(p_s_2e_w__rem.curr, p_s_2e_wlen) : p_s_2e_w__rem.curr))));
	}
	// cells $flatten\s.$procdff$3131 $flatten\s.$procmux$2412 $flatten\s.$procmux$2409 $flatten\s.$procmux$2407 $flatten\s.$procmux$2404 $flatten\s.$procmux$2401 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:351$add$1121
	if (posedge_p_clk) {
		p_s_2e_w__addr.next = (p_s_2e_rst ? p_s_2e_w__addr.curr : (p_s_2e_w__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_ne_24_1104__Y ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_343_24_memrd_24_1105_24__5c_d__wa__DATA : p_s_2e_w__addr.curr) : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? p_s_2e_w__addr.curr : (p_s_2e_w__issue ? add_uu<34>(p_s_2e_w__addr.curr, value<21>{0u}.concat(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_200_24_ternary_24_1224__Y).concat(value<5>{0u}).val()) : p_s_2e_w__addr.curr))));
	}
	// cells $flatten\s.$procdff$3130 $flatten\s.$procmux$2420 $flatten\s.$procmux$2417 $flatten\s.$procmux$2415
	if (posedge_p_clk) {
		p_s_2e_w__h.next = (p_s_2e_rst ? p_s_2e_w__h.curr : (p_s_2e_w__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_ne_24_1104__Y ? p_s_2e_w__tile.curr.slice<0>().val() : p_s_2e_w__h.curr) : p_s_2e_w__h.curr));
	}
	// cells $flatten\s.$procdff$3129 $flatten\s.$procmux$2294
	if (posedge_p_clk) {
		p_s_2e_iw.next = (p_s_2e_rst ? p_s_2e_iw.curr : value<32>{0x2u});
	}
	// cells $flatten\s.$procdff$3128 $flatten\s.$procmux$2425 $flatten\s.$procmux$2422 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:371$add$1138
	if (posedge_p_clk) {
		p_s_2e_b__cnt.next = (p_s_2e_rst ? value<16>{0u} : (p_s_2e_m__bvalid ? add_uu<16>(p_s_2e_b__cnt.curr, value<1>{0x1u}) : p_s_2e_b__cnt.curr));
	}
	// cells $flatten\s.$procdff$3127 $flatten\s.$procmux$2437 $flatten\s.$procmux$2434 $flatten\s.$procmux$2431 $flatten\s.$procmux$2428 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:354$add$1124
	if (posedge_p_clk) {
		p_s_2e_aw__cnt.next = (p_s_2e_rst ? value<16>{0u} : (p_s_2e_w__start ? p_s_2e_aw__cnt.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? p_s_2e_aw__cnt.curr : (p_s_2e_w__issue ? add_uu<16>(p_s_2e_aw__cnt.curr, value<1>{0x1u}) : p_s_2e_aw__cnt.curr))));
	}
	// cells $flatten\s.$procdff$3126 $flatten\s.$procmux$2450 $flatten\s.$procmux$2447 $flatten\s.$procmux$2445 $flatten\s.$procmux$2442
	if (posedge_p_clk) {
		p_s_2e_w__act.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_w__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_342_24_ne_24_1104__Y ? value<1>{0x1u} : i_flatten_5c_s_2e__24_procmux_24_2439__Y) : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? value<1>{0u} : i_flatten_5c_s_2e__24_procmux_24_2439__Y)));
	}
	// cells $flatten\s.$procdff$3125 $flatten\s.$procmux$2458 $flatten\s.$procmux$2455 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:341$add$1102 $flatten\s.$procmux$2452
	if (posedge_p_clk) {
		p_s_2e_w__tile.next = (p_s_2e_rst ? value<7>{0u} : (p_s_2e_w__start ? add_uu<7>(p_s_2e_w__tile.curr, value<1>{0x1u}) : (p_s_2e_start ? value<7>{0u} : p_s_2e_w__tile.curr)));
	}
	// cells $flatten\s.$procdff$3124 $flatten\s.$procmux$2174 $flatten\s.$procmux$2171 $flatten\s.$procmux$2169 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:372$ne$1139 $flatten\s.$procmux$2370 $flatten\s.$procmux$2367 $flatten\s.$procmux$2365 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:373$ne$1140
	if (posedge_p_clk) {
		p_s_2e_err__w.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_m__bvalid ? (reduce_bool<1>(p_m__bid) ? value<1>{0x1u} : p_s_2e_err__w.curr.slice<1>().val()) : p_s_2e_err__w.curr.slice<1>().val())).concat((p_s_2e_rst ? value<1>{0u} : (p_s_2e_m__bvalid ? (reduce_bool<1>(p_m__bresp) ? value<1>{0x1u} : p_s_2e_err__w.curr.slice<0>().val()) : p_s_2e_err__w.curr.slice<0>().val()))).val();
	}
	// cells $flatten\s.$procdff$3123 $flatten\s.$procmux$2478 $flatten\s.$procmux$2475 $flatten\s.$procmux$2472 $flatten\s.$procmux$2469
	if (posedge_p_clk) {
		p_s_2e_m__awvalid.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_w__start ? i_flatten_5c_s_2e__24_procmux_24_2466__Y : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? i_flatten_5c_s_2e__24_procmux_24_2466__Y : (p_s_2e_w__issue ? value<1>{0x1u} : i_flatten_5c_s_2e__24_procmux_24_2466__Y))));
	}
	// cells $flatten\s.$procdff$3122 $flatten\s.$procmux$2490 $flatten\s.$procmux$2487 $flatten\s.$procmux$2484 $flatten\s.$procmux$2481 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:348$sub$1117
	if (posedge_p_clk) {
		p_s_2e_m__awlen.next = (p_s_2e_rst ? p_s_2e_m__awlen.curr : (p_s_2e_w__start ? p_s_2e_m__awlen.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? p_s_2e_m__awlen.curr : (p_s_2e_w__issue ? sub_uu<8>(p_s_2e_wlen, value<8>{0x1u}) : p_s_2e_m__awlen.curr))));
	}
	// cells $flatten\s.$procdff$3121 $flatten\s.$procmux$2502 $flatten\s.$procmux$2499 $flatten\s.$procmux$2496 $flatten\s.$procmux$2493
	if (posedge_p_clk) {
		p_s_2e_m__awaddr.next = (p_s_2e_rst ? p_s_2e_m__awaddr.curr : (p_s_2e_w__start ? p_s_2e_m__awaddr.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_345_24_logic__and_24_1110__Y ? p_s_2e_m__awaddr.curr : (p_s_2e_w__issue ? p_s_2e_w__addr.curr : p_s_2e_m__awaddr.curr))));
	}
	// cells $flatten\s.$procdff$3120 $flatten\s.$procmux$2507 $flatten\s.$procmux$2504
	if (posedge_p_clk) {
		p_s_2e_run.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_start ? value<1>{0x1u} : p_s_2e_run.curr));
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:169.5-173.8
	// cell $flatten\s.$procdff$3203
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__EN.next = i_flatten_5c_s_2e__24_procmux_24_2993__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3098
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_w1__.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3097
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_v1__.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3096
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_m1__.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3095
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_ag.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3094
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_g.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3093
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_v.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3092
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_m.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3091
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_w.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3090
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_j.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3089
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_x.next = value<256>{0u,0u,0u,0u,0u,0u,0u,0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3088
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e__24_result.next = value<256>{0u,0u,0u,0u,0u,0u,0u,0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3087
	if (posedge_p_clk) {
		p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e_j.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3086
	if (posedge_p_clk) {
		p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e_x.next = value<256>{0u,0u,0u,0u,0u,0u,0u,0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3085
	if (posedge_p_clk) {
		p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e__24_result.next = value<256>{0u,0u,0u,0u,0u,0u,0u,0u};
	}
	// cells $flatten\c.$procdff$3084 $flatten\c.$procmux$1877
	if (posedge_p_clk) {
		p_c_2e_t2.next = (p_c_2e_rst ? p_c_2e_t2.curr : p_c_2e_t1.curr);
	}
	// cells $flatten\c.$procdff$3083 $flatten\c.$procmux$1880
	if (posedge_p_clk) {
		p_c_2e_t1.next = (p_c_2e_rst ? p_c_2e_t1.curr : p_c_2e_ti.curr);
	}
	// cells $flatten\c.$procdff$3082 $flatten\c.$procmux$1883
	if (posedge_p_clk) {
		p_c_2e_k2.next = (p_c_2e_rst ? p_c_2e_k2.curr : p_c_2e_k1.curr);
	}
	// cells $flatten\c.$procdff$3081 $flatten\c.$procmux$1886
	if (posedge_p_clk) {
		p_c_2e_k1.next = (p_c_2e_rst ? p_c_2e_k1.curr : p_c_2e_k.curr.slice<10,0>().val());
	}
	// cells $flatten\c.$procdff$3080 $flatten\c.$procmux$1889
	if (posedge_p_clk) {
		p_c_2e_m2.next = (p_c_2e_rst ? p_c_2e_m2.curr : p_c_2e_m1.curr);
	}
	// cells $flatten\c.$procdff$3079 $flatten\c.$procmux$1892
	if (posedge_p_clk) {
		p_c_2e_m1.next = (p_c_2e_rst ? p_c_2e_m1.curr : p_c_2e_md.curr);
	}
	// cells $flatten\c.$procdff$3078 $flatten\c.$procmux$1895
	if (posedge_p_clk) {
		p_c_2e_z2.next = (p_c_2e_rst ? p_c_2e_z2.curr : p_c_2e_z1.curr);
	}
	// cells $flatten\c.$procdff$3077 $flatten\c.$procmux$1898 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:136$eq$762 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:136$add$761
	if (posedge_p_clk) {
		p_c_2e_z1.next = (p_c_2e_rst ? p_c_2e_z1.curr : eq_uu<1>(add_uu<12>(p_c_2e_k.curr, value<1>{0x1u}), p_c_2e_n.curr));
	}
	// cells $flatten\c.$procdff$3076 $flatten\c.$procmux$1901
	if (posedge_p_clk) {
		p_c_2e_h2.next = (p_c_2e_rst ? p_c_2e_h2.curr : p_c_2e_h1.curr);
	}
	// cells $flatten\c.$procdff$3075 $flatten\c.$procmux$1904
	if (posedge_p_clk) {
		p_c_2e_h1.next = (p_c_2e_rst ? p_c_2e_h1.curr : p_c_2e_h.curr);
	}
	// cells $flatten\c.$procdff$3074 $flatten\c.$procmux$1748
	if (posedge_p_clk) {
		p_c_2e_p2.next = (p_c_2e_rst ? value<1>{0u} : p_c_2e_p1.curr);
	}
	// cells $flatten\c.$procdff$3073 $flatten\c.$procmux$1751
	if (posedge_p_clk) {
		p_c_2e_p1.next = (p_c_2e_rst ? value<1>{0u} : i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_70_24_logic__and_24_681__Y);
	}
	// cells $flatten\c.$procdff$3072 $flatten\c.$procmux$1917 $flatten\c.$procmux$1914 $flatten\c.$procmux$1912 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:129$sub$756 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:132$sub$758 $flatten\c.$procmux$1909 $flatten\c.$procmux$1907
	if (posedge_p_clk) {
		p_c_2e_cc.next = (p_c_2e_rst ? p_c_2e_cc.curr : (p_c_2e_act.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_129_24_ne_24_755__Y ? sub_uu<10>(p_c_2e_cc.curr, value<1>{0x1u}) : sub_uu<10>(p_cfg__cpb, value<1>{0x1u})) : (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_cc.curr : value<10>{0u}) : p_c_2e_cc.curr)));
	}
	// cells $flatten\c.$procdff$3071 $flatten\c.$procmux$1925 $flatten\c.$procmux$1922 $flatten\c.$procmux$1920
	if (posedge_p_clk) {
		p_c_2e_md.next = (p_c_2e_rst ? p_c_2e_md.curr : (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_md.curr : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_174_24_memrd_24_924_24__5c_d__md__DATA) : p_c_2e_md.curr));
	}
	// cells $flatten\c.$procdff$3070 $flatten\c.$procmux$1933 $flatten\c.$procmux$1930 $flatten\c.$procmux$1928
	if (posedge_p_clk) {
		p_c_2e_n.next = (p_c_2e_rst ? p_c_2e_n.curr : (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_n.curr : p_c_2e_c__rd__beats) : p_c_2e_n.curr));
	}
	// cells $flatten\c.$procdff$3069 $flatten\c.$procmux$1946 $flatten\c.$procmux$1943 $flatten\c.$procmux$1941 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:131$add$757
	if (posedge_p_clk) {
		p_c_2e_k.next = (p_c_2e_rst ? p_c_2e_k.curr : (p_c_2e_act.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_129_24_ne_24_755__Y ? i_flatten_5c_c_2e__24_procmux_24_1938__Y : add_uu<12>(p_c_2e_k.curr, value<1>{0x1u})) : i_flatten_5c_c_2e__24_procmux_24_1938__Y));
	}
	// cells $flatten\c.$procdff$3068 $flatten\c.$procmux$1954 $flatten\c.$procmux$1951 $flatten\c.$procmux$1949
	if (posedge_p_clk) {
		p_c_2e_ti.next = (p_c_2e_rst ? p_c_2e_ti.curr : (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_ti.curr : p_c_2e_t.curr.slice<5,0>().val()) : p_c_2e_ti.curr));
	}
	// cells $flatten\c.$procdff$3067 $flatten\c.$procmux$1959 $flatten\c.$procmux$1956 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:120$add$753
	if (posedge_p_clk) {
		p_c_2e_t.next = (p_c_2e_rst ? value<7>{0u} : (p_c_2e_can ? add_uu<7>(p_c_2e_t.curr, value<1>{0x1u}) : p_c_2e_t.curr));
	}
	// cells $flatten\c.$procdff$3066 $flatten\c.$procmux$1964 $flatten\c.$procmux$1961
	if (posedge_p_clk) {
		p_c_2e_warm.next = (p_c_2e_rst ? value<1>{0u} : (p_c_2e_can ? value<1>{0x1u} : p_c_2e_warm.curr));
	}
	// cells $flatten\c.$procdff$3065 $flatten\c.$procmux$1972 $flatten\c.$procmux$1969 $flatten\c.$procmux$1967
	if (posedge_p_clk) {
		p_c_2e_h.next = (p_c_2e_rst ? p_c_2e_h.curr : (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_h.curr : p_c_2e_t.curr.slice<0>().val()) : p_c_2e_h.curr));
	}
	// cells $flatten\c.$procdff$3064 $flatten\c.$procmux$1987 $flatten\c.$procmux$1984 $flatten\c.$procmux$1982 $flatten\c.$procmux$1979 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:133$eq$760 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:133$add$759
	if (posedge_p_clk) {
		p_c_2e_act.next = (p_c_2e_rst ? value<1>{0u} : (p_c_2e_act.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_129_24_ne_24_755__Y ? i_flatten_5c_c_2e__24_procmux_24_1977__Y : (eq_uu<1>(add_uu<12>(p_c_2e_k.curr, value<1>{0x1u}), p_c_2e_n.curr) ? value<1>{0u} : i_flatten_5c_c_2e__24_procmux_24_1977__Y)) : i_flatten_5c_c_2e__24_procmux_24_1977__Y));
	}
	// cells $flatten\c.$procdff$3063 $flatten\c.$procmux$1992 $flatten\c.$procmux$1989
	if (posedge_p_clk) {
		p_c_2e_running.next = (p_c_2e_rst ? value<1>{0u} : (p_start ? value<1>{0x1u} : p_c_2e_running.curr));
	}
	// cells $flatten\c.$procdff$3062 $flatten\c.$procmux$2006 $flatten\c.$procmux$2003 $flatten\c.$procmux$2000 $flatten\c.$procmux$1998 $flatten\c.$procmux$1995 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:112$add$748
	if (posedge_p_clk) {
		p_c_2e_n__warmup.next = (p_c_2e_rst ? value<32>{0u} : (p_c_2e_act.curr ? p_c_2e_n__warmup.curr : (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_745__Y ? (p_c_2e_can ? p_c_2e_n__warmup.curr : (p_c_2e_warm.curr ? p_c_2e_n__warmup.curr : add_uu<32>(p_c_2e_n__warmup.curr, value<32>{0x1u}))) : p_c_2e_n__warmup.curr)));
	}
	// cells $flatten\c.$procdff$3061 $flatten\c.$procmux$2023 $flatten\c.$procmux$2020 $flatten\c.$procmux$2017 $flatten\c.$procmux$2015 $flatten\c.$procmux$2012 $flatten\c.$procmux$2009 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:114$add$752
	if (posedge_p_clk) {
		p_c_2e_n__stall__w.next = (p_c_2e_rst ? value<32>{0u} : (p_c_2e_act.curr ? p_c_2e_n__stall__w.curr : (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_745__Y ? (p_c_2e_can ? p_c_2e_n__stall__w.curr : (p_c_2e_warm.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_113_24_shiftx_24_749__Y ? add_uu<32>(p_c_2e_n__stall__w.curr, value<32>{0x1u}) : p_c_2e_n__stall__w.curr) : p_c_2e_n__stall__w.curr)) : p_c_2e_n__stall__w.curr)));
	}
	// cells $flatten\c.$procdff$3060 $flatten\c.$procmux$2040 $flatten\c.$procmux$2037 $flatten\c.$procmux$2034 $flatten\c.$procmux$2032 $flatten\c.$procmux$2029 $flatten\c.$procmux$2026 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:113$add$751
	if (posedge_p_clk) {
		p_c_2e_n__stall__r.next = (p_c_2e_rst ? value<32>{0u} : (p_c_2e_act.curr ? p_c_2e_n__stall__r.curr : (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_745__Y ? (p_c_2e_can ? p_c_2e_n__stall__r.curr : (p_c_2e_warm.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_113_24_shiftx_24_749__Y ? p_c_2e_n__stall__r.curr : add_uu<32>(p_c_2e_n__stall__r.curr, value<32>{0x1u})) : p_c_2e_n__stall__r.curr)) : p_c_2e_n__stall__r.curr)));
	}
	// cells $flatten\c.$procdff$3059 $flatten\c.$procmux$2051 $flatten\c.$procmux$2048 $flatten\c.$procmux$2045 $flatten\c.$procmux$2043 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:111$add$746
	if (posedge_p_clk) {
		p_c_2e_n__switch.next = (p_c_2e_rst ? value<32>{0u} : (p_c_2e_act.curr ? p_c_2e_n__switch.curr : (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_745__Y ? (p_c_2e_can ? add_uu<32>(p_c_2e_n__switch.curr, value<32>{0x1u}) : p_c_2e_n__switch.curr) : p_c_2e_n__switch.curr)));
	}
	// cells $flatten\c.$procdff$3058 $flatten\c.$procmux$2057 $flatten\c.$procmux$2054 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:109$add$743
	if (posedge_p_clk) {
		p_c_2e_n__busy.next = (p_c_2e_rst ? value<32>{0u} : (p_c_2e_act.curr ? add_uu<32>(p_c_2e_n__busy.curr, value<32>{0x1u}) : p_c_2e_n__busy.curr));
	}
	// cells $flatten\c.$procdff$3057 $flatten\c.$procmux$2070 $flatten\c.$procmux$2067 $flatten\c.$procmux$2065 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:144$add$874
	if (posedge_p_clk) {
		p_c_2e_tiles__done.next = (p_c_2e_rst ? value<7>{0u} : (p_c_2e_p2.curr ? (p_c_2e_z2.curr ? add_uu<7>(p_c_2e_tiles__done.curr, value<1>{0x1u}) : i_flatten_5c_c_2e__24_procmux_24_2062__Y) : i_flatten_5c_c_2e__24_procmux_24_2062__Y));
	}
	// cells $flatten\c.$procdff$3056 $flatten\c.$procmux$2076 $flatten\c.$procmux$2073
	if (posedge_p_clk) {
		p_c_2e_obs__data.next = (p_c_2e_rst ? p_c_2e_obs__data.curr : (p_c_2e_p2.curr ? p_c_2e_c__rd : p_c_2e_obs__data.curr));
	}
	// cells $flatten\c.$procdff$3055 $flatten\c.$procmux$2082 $flatten\c.$procmux$2079
	if (posedge_p_clk) {
		p_c_2e_obs__beat.next = (p_c_2e_rst ? p_c_2e_obs__beat.curr : (p_c_2e_p2.curr ? p_c_2e_k2.curr : p_c_2e_obs__beat.curr));
	}
	// cells $flatten\c.$procdff$3054 $flatten\c.$procmux$2088 $flatten\c.$procmux$2085
	if (posedge_p_clk) {
		p_c_2e_obs__tile.next = (p_c_2e_rst ? p_c_2e_obs__tile.curr : (p_c_2e_p2.curr ? p_c_2e_t2.curr : p_c_2e_obs__tile.curr));
	}
	// cells $flatten\c.$procdff$3053 $flatten\c.$procmux$1847 $flatten\c.$procmux$1844
	if (posedge_p_clk) {
		p_c_2e_obs__valid.next = (p_c_2e_rst ? value<1>{0u} : (p_c_2e_p2.curr ? value<1>{0x1u} : value<1>{0u}));
	}
	// cells $flatten\c.$procdff$3052 $flatten\c.$procmux$2097 $flatten\c.$procmux$2094 $flatten\c.$procmux$2092 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$ternary$873 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$eq$872 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$add$826 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$xor$825 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$add$829 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$xor$828 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$add$832 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$xor$831 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$add$835 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$xor$834 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$add$838 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$xor$837 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$add$841 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$xor$840 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$add$844 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$xor$843 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$add$847 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:82$xor$846 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$sub$859 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$sub$858 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$add$855 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$sub$871 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$sub$870 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$add$867
	if (posedge_p_clk) {
		p_c_2e_c__wd.next = (p_c_2e_rst ? p_c_2e_c__wd.curr : (p_c_2e_p2.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_140_24_ne_24_793__Y ? (eq_uu<1>(p_c_2e_m2.curr, value<2>{0x1u}) ? add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<255,224>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<255,227>()).val()), value<32>{0x9e3779b9u}).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<223,192>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<223,195>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<191,160>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<191,163>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<159,128>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<159,131>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<127,96>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<127,99>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<95,64>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<95,67>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<63,32>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<63,35>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<31,0>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<31,3>()).val()), value<32>{0x9e3779b9u})).val() : value<32>{0u}.concat(add_uu<32>(p_c_2e_c__rd.slice<223,192>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_865__Y.slice<31>().val().repeat<4>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_865__Y.slice<31,4>()).val())).concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_add_24_864__Y).concat(sub_uu<32>(sub_uu<32>(p_c_2e_c__rd.slice<159,128>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_add_24_864__Y.slice<31>().val().repeat<6>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_add_24_864__Y.slice<31,6>()).val()), p_c_2e_c__rd.slice<159>().val().repeat<12>().concat(p_c_2e_c__rd.slice<159,140>()).val())).concat(value<32>{0u}).concat(add_uu<32>(p_c_2e_c__rd.slice<95,64>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_853__Y.slice<31>().val().repeat<4>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_853__Y.slice<31,4>()).val())).concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_add_24_852__Y).concat(sub_uu<32>(sub_uu<32>(p_c_2e_c__rd.slice<31,0>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_add_24_852__Y.slice<31>().val().repeat<6>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_add_24_852__Y.slice<31,6>()).val()), p_c_2e_c__rd.slice<31>().val().repeat<12>().concat(p_c_2e_c__rd.slice<31,12>()).val())).val()) : p_c_2e_c__wd.curr) : p_c_2e_c__wd.curr));
	}
	// cells $flatten\c.$procdff$3051 $flatten\c.$procmux$2106 $flatten\c.$procmux$2103 $flatten\c.$procmux$2101
	if (posedge_p_clk) {
		p_c_2e_c__wa.next = (p_c_2e_rst ? p_c_2e_c__wa.curr : (p_c_2e_p2.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_140_24_ne_24_793__Y ? p_c_2e_h2.curr.concat(p_c_2e_k2.curr).val() : p_c_2e_c__wa.curr) : p_c_2e_c__wa.curr));
	}
	// cells $flatten\c.$procdff$3050 $flatten\c.$procmux$1856 $flatten\c.$procmux$1853 $flatten\c.$procmux$1851
	if (posedge_p_clk) {
		p_c_2e_c__we.next = (p_c_2e_rst ? value<1>{0u} : (p_c_2e_p2.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_140_24_ne_24_793__Y ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u}));
	}
	// cells $flatten\c.$procdff$3049 $flatten\c.$procmux$2119 $flatten\c.$procmux$2116 $flatten\c.$procmux$2114
	if (posedge_p_clk) {
		p_c_2e_c__done__h.next = (p_c_2e_rst ? p_c_2e_c__done__h.curr : (p_c_2e_p2.curr ? (p_c_2e_z2.curr ? p_c_2e_h2.curr : i_flatten_5c_c_2e__24_procmux_24_2111__Y) : i_flatten_5c_c_2e__24_procmux_24_2111__Y));
	}
	// cells $flatten\c.$procdff$3048 $flatten\c.$procmux$1869 $flatten\c.$procmux$1866 $flatten\c.$procmux$1864
	if (posedge_p_clk) {
		p_c_2e_c__done.next = (p_c_2e_rst ? value<1>{0u} : (p_c_2e_p2.curr ? (p_c_2e_z2.curr ? value<1>{0x1u} : i_flatten_5c_c_2e__24_procmux_24_1861__Y) : i_flatten_5c_c_2e__24_procmux_24_1861__Y));
	}
	// cells $flatten\c.$procdff$3047 $flatten\c.$procmux$2124 $flatten\c.$procmux$2121
	if (posedge_p_clk) {
		p_c_2e_c__start__h.next = (p_c_2e_rst ? p_c_2e_c__start__h.curr : (p_c_2e_can ? p_c_2e_t.curr.slice<0>().val() : p_c_2e_c__start__h.curr));
	}
	// cells $flatten\c.$procdff$3046 $flatten\c.$procmux$1874 $flatten\c.$procmux$1871
	if (posedge_p_clk) {
		p_c_2e_c__start.next = (p_c_2e_rst ? value<1>{0u} : (p_c_2e_can ? value<1>{0x1u} : value<1>{0u}));
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3099
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_661_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3100
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_661_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3101
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_662_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3102
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_662_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3103
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_663_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3104
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_663_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3105
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_664_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3106
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_664_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3107
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_665_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3108
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_665_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3109
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_666_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3110
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_666_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3111
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_667_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3112
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_667_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3113
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_668_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:101.5-147.8
	// cell $flatten\c.$procdff$3114
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_668_2e_x.next = value<32>{0u};
	}
	// connection
	p_obs__valid = p_c_2e_obs__valid.curr;
	// connection
	p_obs__tile = p_c_2e_obs__tile.curr;
	// connection
	p_obs__beat = p_c_2e_obs__beat.curr;
	// connection
	p_obs__data = p_c_2e_obs__data.curr;
	// connection
	p_n__busy = p_c_2e_n__busy.curr;
	// connection
	p_n__switch = p_c_2e_n__switch.curr;
	// connection
	p_n__stall__r = p_c_2e_n__stall__r.curr;
	// connection
	p_n__stall__w = p_c_2e_n__stall__w.curr;
	// connection
	p_n__warmup = p_c_2e_n__warmup.curr;
	// connection
	p_m__arid = p_s_2e_m__arid.curr;
	// connection
	p_m__araddr = p_s_2e_m__araddr.curr;
	// connection
	p_m__arlen = p_s_2e_m__arlen.curr;
	// connection
	p_m__arsize = value<3>{0x5u};
	// connection
	p_m__arburst = value<2>{0x1u};
	// connection
	p_m__arvalid = p_s_2e_m__arvalid.curr;
	// connection
	p_m__rready = value<1>{0x1u};
	// connection
	p_m__awid = value<3>{0u};
	// connection
	p_m__awaddr = p_s_2e_m__awaddr.curr;
	// connection
	p_m__awlen = p_s_2e_m__awlen.curr;
	// connection
	p_m__awsize = value<3>{0x5u};
	// connection
	p_m__awburst = value<2>{0x1u};
	// connection
	p_m__awvalid = p_s_2e_m__awvalid.curr;
	// connection
	p_m__wdata = p_s_2e_wf__head.slice<255,0>().val();
	// connection
	p_m__wstrb = value<32>{0xffffffffu};
	// connection
	p_m__wlast = p_s_2e_wf__head.slice<256>().val();
	// connection
	p_m__wvalid = p_s_2e_m__wvalid;
	// connection
	p_m__bready = value<1>{0x1u};
	// connection
	p_err = p_s_2e_err__w.curr.concat(p_s_2e_err__r.curr).val();
	// connection
	p_max__rd__out = p_s_2e_max__rd__out.curr;
	// cells $hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:244$logic_and$586 $hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:244$eq$585 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1198 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:396$logic_not$1197 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1196 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:396$logic_not$1195 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1194 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:396$eq$1193 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1192 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:396$logic_not$1191 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1190 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:396$logic_not$1189 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1188 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:395$eq$1187 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1186 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:395$eq$1185 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1184 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:395$eq$1183 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1182 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:395$eq$1181 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1180 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_not$1179 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1178 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$eq$1177 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1176 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_not$1175 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1174 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$eq$1173
	p_done = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, eq_uu<1>(p_s_2e_r__tile.curr, p_s_2e_n__tiles)), logic_not<1>(p_s_2e_r__act.curr)), eq_uu<1>(p_s_2e_w__tile.curr, p_s_2e_n__tiles)), logic_not<1>(p_s_2e_w__act.curr)), eq_uu<1>(p_s_2e_aw__cnt.curr, p_s_2e_b__cnt.curr)), logic_not<1>(p_s_2e_wq__n.curr)), logic_not<1>(p_s_2e_cl.curr)), logic_not<1>(p_s_2e_wf__n.curr)), logic_not<1>(p_s_2e_v1.curr)), logic_not<1>(p_s_2e_v2.curr)), logic_not<1>(p_s_2e_idbusy.curr)), logic_not<1>(p_s_2e_m__arvalid.curr)), logic_not<1>(p_s_2e_m__awvalid.curr)), eq_uu<1>(p_c_2e_tiles__done.curr, p_n__tiles));
	return converged;
}

void p_eml__b2__channel::debug_eval() {
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:174.25-174.29
	value<2> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_174_24_memrd_24_924_24__5c_d__md__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:175.25-175.29
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_175_24_memrd_24_925_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:176.25-176.29
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_176_24_memrd_24_926_24__5c_d__wn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:226.34-226.38
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_226_24_memrd_24_941_24__5c_d__fe__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_968__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_969__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_970__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_971__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_972__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_973__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_974__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_975__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:330.29-330.31
	value<21> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:388.27-388.29
	value<257> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_388_24_memrd_24_1169_24__5c_wf__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198.17-198.61
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1208__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199.17-199.61
	value<9> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1209__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198.17-198.61
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1221__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199.17-199.61
	value<9> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1222__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$968
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_968__Y = logic_not<1>(p_m__rid);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:191.22-191.48
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:191$add$927
	p_s_2e_cap = add_uu<8>(value<1>{0u}.concat(p_cfg__max__len).val(), value<8>{0x1u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$969
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_969__Y = eq_uu<1>(p_m__rid, value<3>{0x1u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199.17-199.61
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199$sub$1222
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1222__Y = sub_uu<9>(value<9>{0x80u}, value<2>{0u}.concat(p_s_2e_w__addr.curr.slice<11,5>()).val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198$ternary$1221 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198$gt$1220
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1221__Y = (gt_uu<1>(p_s_2e_w__rem.curr, value<4>{0u}.concat(p_s_2e_cap).val()) ? p_s_2e_cap : p_s_2e_w__rem.curr.slice<7,0>().val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$970
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_970__Y = eq_uu<1>(p_m__rid, value<3>{0x2u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:324.27-324.41
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:324$sub$1066
	p_s_2e_w__out = sub_uu<16>(p_s_2e_aw__cnt.curr, p_s_2e_b__cnt.curr);
	// connection
	p_s_2e_whn = p_s_2e_w__tile.curr.slice<0>().val();
	// connection
	p_s_2e_rbuf_2e_rd.slice<255,192>() = p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<191,128>() = p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<127,64>() = p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<63,0>() = p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd.curr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$971
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_971__Y = eq_uu<1>(p_m__rid, value<3>{0x3u});
	// connection
	p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_876_2e__24_result = (gt_uu<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1221__Y, i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1222__Y.slice<7,0>().val()) ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1222__Y.slice<7,0>().val() : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1221__Y);
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$logic_and$1074 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$lt$1073 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:324$sub$1066 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$logic_and$1072 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$ne$1071 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$logic_and$1070 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$ne$1069 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$logic_and$1068 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325$logic_not$1067
	p_s_2e_w__issue = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_w__act.curr, logic_not<1>(p_s_2e_m__awvalid.curr)), reduce_bool<1>(p_s_2e_w__rem.curr)), ne_uu<1>(p_s_2e_wq__n.curr, value<4>{0x8u})), lt_uu<1>(p_s_2e_w__out, value<32>{0x20u}));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$972
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_972__Y = eq_uu<1>(p_m__rid, value<3>{0x4u});
	// connection
	p_c_2e_c__idx = p_c_2e_t.curr.slice<5,0>().val();
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$logic_and$1065 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$eq$1064 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$shiftx$1063 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$add$1062 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$logic_and$1061 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$lt$1060 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$logic_and$1059 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322$logic_not$1058
	p_s_2e_w__start = logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, logic_not<1>(p_s_2e_w__act.curr)), lt_uu<1>(p_s_2e_w__tile.curr, p_n__tiles)), eq_uu<1>(shiftx_us<2>(p_s_2e_wbs.curr, add_uu<32>(value<30>{0u}.concat(p_s_2e_whn).concat(value<1>{0u}).val(), value<32>{0u})), value<2>{0x2u}));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$973
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_973__Y = eq_uu<1>(p_m__rid, value<3>{0x5u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:175.25-175.29
	// memory \s.d_rn read port 3
	auto tmp_60 = memory_index(p_c_2e_c__idx, 0, 64);
	CXXRTL_ASSERT(tmp_60.valid && "out of bounds read");
	if(tmp_60.valid) {
		value<12> tmp_61 = memory_p_s_2e_d__rn[tmp_60.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_175_24_memrd_24_925_24__5c_d__rn__DATA = tmp_61;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_175_24_memrd_24_925_24__5c_d__rn__DATA = value<12> {};
	}
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:297$eq$1056 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:297$eq$1057
	p_s_2e_rb__full = eq_uu<1>(p_s_2e_rbs.curr.slice<3,2>().val(), value<2>{0x2u}).concat(eq_uu<1>(p_s_2e_rbs.curr.slice<1,0>().val(), value<2>{0x2u})).val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$974
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_974__Y = eq_uu<1>(p_m__rid, value<3>{0x6u});
	// connection
	p_s_2e_c__rd__beats = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_175_24_memrd_24_925_24__5c_d__rn__DATA;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:392$eq$1171 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:392$eq$1172
	p_s_2e_wb__free = logic_not<1>(p_s_2e_wbs.curr.slice<3,2>().val()).concat(logic_not<1>(p_s_2e_wbs.curr.slice<1,0>().val())).val();
	// connection
	p_s_2e_rhn = p_s_2e_r__tile.curr.slice<0>().val();
	// connection
	p_c_2e_th = p_c_2e_t.curr.slice<0>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246.17-246.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:246$eq$975
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_975__Y = eq_uu<1>(p_m__rid, value<3>{0x7u});
	// connection
	p_s_2e_rti = p_s_2e_r__tile.curr.slice<5,0>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199.17-199.61
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:199$sub$1209
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1209__Y = sub_uu<9>(value<9>{0x80u}, value<2>{0u}.concat(p_s_2e_r__addr.curr.slice<11,5>()).val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198$ternary$1208 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:198$gt$1207
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1208__Y = (gt_uu<1>(p_s_2e_r__rem.curr, value<4>{0u}.concat(p_s_2e_cap).val()) ? p_s_2e_cap : p_s_2e_r__rem.curr.slice<7,0>().val());
	// connection
	p_s_2e_wb__re = logic_and<1>(reduce_bool<1>(p_s_2e_cl.curr), lt_uu<1>(add_uu<5>(add_uu<5>(value<1>{0u}.concat(p_s_2e_wf__n.curr).val(), p_s_2e_v1.curr), p_s_2e_v2.curr), value<5>{0x8u}));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:226.34-226.38
	// memory \s.d_fe read port 0
	auto tmp_62 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_62.valid && "out of bounds read");
	if(tmp_62.valid) {
		value<1> tmp_63 = memory_p_s_2e_d__fe[tmp_62.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_226_24_memrd_24_941_24__5c_d__fe__DATA = tmp_63;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_226_24_memrd_24_941_24__5c_d__fe__DATA = value<1> {};
	}
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$logic_and$932 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$eq$931 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$logic_and$930 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$eq$929 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$logic_not$928
	p_s_2e_fence__ok = logic_and<1>(logic_and<1>(logic_not<1>(p_s_2e_w__act.curr), eq_uu<1>(p_s_2e_w__tile.curr, p_s_2e_r__tile.curr)), eq_uu<1>(p_s_2e_aw__cnt.curr, p_s_2e_b__cnt.curr));
	// cells $flatten\s.$procmux$2948 $flatten\s.$procmux$2954 $flatten\s.$procmux$2960 $flatten\s.$procmux$2966 $flatten\s.$procmux$2972 $flatten\s.$procmux$2978 $flatten\s.$procmux$2984 $flatten\s.$procmux$2990
	p_s_2e_fany = (p_s_2e_idbusy.curr.slice<0>().val() ? (p_s_2e_idbusy.curr.slice<1>().val() ? (p_s_2e_idbusy.curr.slice<2>().val() ? (p_s_2e_idbusy.curr.slice<3>().val() ? (p_s_2e_idbusy.curr.slice<4>().val() ? (p_s_2e_idbusy.curr.slice<5>().val() ? (p_s_2e_idbusy.curr.slice<6>().val() ? (p_s_2e_idbusy.curr.slice<7>().val() ? value<1>{0u} : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u});
	// connection
	p_s_2e_wti = p_s_2e_w__tile.curr.slice<5,0>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:69.21-69.36
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:69$eq$677
	p_c_2e_empty = logic_not<1>(p_s_2e_c__rd__beats);
	// connection
	p_s_2e_wbuf_2e_rd.slice<255,192>() = p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<191,128>() = p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<127,64>() = p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<63,0>() = p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd.curr;
	// connection
	p_c_2e_c__ra = p_c_2e_h.curr.concat(p_c_2e_k.curr.slice<10,0>()).val();
	// connection
	p_c_2e_c__re = logic_and<1>(logic_and<1>(p_c_2e_act.curr, logic_not<1>(p_c_2e_cc.curr)), lt_uu<1>(p_c_2e_k.curr, p_c_2e_n.curr));
	// cells $flatten\s.$procmux$2900 $flatten\s.$procmux$2906 $flatten\s.$procmux$2912 $flatten\s.$procmux$2918 $flatten\s.$procmux$2924 $flatten\s.$procmux$2930 $flatten\s.$procmux$2936 $flatten\s.$procmux$2942
	p_s_2e_rh = (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_975__Y ? p_s_2e_idh.curr.slice<7>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_974__Y ? p_s_2e_idh.curr.slice<6>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_973__Y ? p_s_2e_idh.curr.slice<5>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_972__Y ? p_s_2e_idh.curr.slice<4>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_971__Y ? p_s_2e_idh.curr.slice<3>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_970__Y ? p_s_2e_idh.curr.slice<2>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_969__Y ? p_s_2e_idh.curr.slice<1>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_968__Y ? p_s_2e_idh.curr.slice<0>().val() : value<1>{0u}))))))));
	// connection
	p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_875_2e__24_result = (gt_uu<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1208__Y, i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1209__Y.slice<7,0>().val()) ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_199_24_sub_24_1209__Y.slice<7,0>().val() : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_198_24_ternary_24_1208__Y);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:174.25-174.29
	// memory \s.d_md read port 0
	auto tmp_64 = memory_index(p_c_2e_c__idx, 0, 64);
	CXXRTL_ASSERT(tmp_64.valid && "out of bounds read");
	if(tmp_64.valid) {
		value<2> tmp_65 = memory_p_s_2e_d__md[tmp_64.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_174_24_memrd_24_924_24__5c_d__md__DATA = tmp_65;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_174_24_memrd_24_924_24__5c_d__md__DATA = value<2> {};
	}
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$logic_and$676 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$shiftx$675 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:392$eq$1171 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:392$eq$1172 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$logic_and$674 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$shiftx$673 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$logic_and$672 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$lt$671 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$logic_and$670 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68$logic_not$669
	p_c_2e_can = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_c_2e_running.curr, logic_not<1>(p_c_2e_act.curr)), lt_uu<1>(p_c_2e_t.curr, p_n__tiles)), shiftx_uu<1>(p_s_2e_rb__full, p_c_2e_th)), shiftx_uu<1>(p_s_2e_wb__free, p_c_2e_th));
	// cells $flatten\s.$procmux$2945 $flatten\s.$procmux$2951 $flatten\s.$procmux$2957 $flatten\s.$procmux$2963 $flatten\s.$procmux$2969 $flatten\s.$procmux$2975 $flatten\s.$procmux$2981 $flatten\s.$procmux$2987
	p_s_2e_fid = (p_s_2e_idbusy.curr.slice<0>().val() ? (p_s_2e_idbusy.curr.slice<1>().val() ? (p_s_2e_idbusy.curr.slice<2>().val() ? (p_s_2e_idbusy.curr.slice<3>().val() ? (p_s_2e_idbusy.curr.slice<4>().val() ? (p_s_2e_idbusy.curr.slice<5>().val() ? (p_s_2e_idbusy.curr.slice<6>().val() ? (p_s_2e_idbusy.curr.slice<7>().val() ? value<3>{0u} : value<3>{0x7u}) : value<3>{0x6u}) : value<3>{0x5u}) : value<3>{0x4u}) : value<3>{0x3u}) : value<3>{0x2u}) : value<3>{0x1u}) : value<3>{0u});
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239$logic_and$966 $flatten\s.$procmux$2948 $flatten\s.$procmux$2954 $flatten\s.$procmux$2960 $flatten\s.$procmux$2966 $flatten\s.$procmux$2972 $flatten\s.$procmux$2978 $flatten\s.$procmux$2984 $flatten\s.$procmux$2990 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239$logic_and$965 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239$ne$964 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239$logic_and$963 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239$logic_not$962
	p_s_2e_r__issue = logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_r__act.curr, logic_not<1>(p_s_2e_m__arvalid.curr)), reduce_bool<1>(p_s_2e_r__rem.curr)), p_s_2e_fany);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:389.24-389.33
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:389$ne$1170
	p_s_2e_m__wvalid = reduce_bool<1>(p_s_2e_wf__n.curr);
	// connection
	p_s_2e_c__mode = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_174_24_memrd_24_924_24__5c_d__md__DATA;
	// connection
	p_s_2e_wb__ra = p_s_2e_ch.curr.concat(p_s_2e_coff.curr).val();
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$logic_and$944 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:226$logic_or$943 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$logic_and$932 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$eq$931 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$logic_and$930 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$eq$929 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224$logic_not$928 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:226$logic_not$942 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$logic_and$940 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$eq$939 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$shiftx$938 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$add$937 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$logic_and$936 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$lt$935 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$logic_and$934 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225$logic_not$933
	p_s_2e_r__start = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, logic_not<1>(p_s_2e_r__act.curr)), lt_uu<1>(p_s_2e_r__tile.curr, p_n__tiles)), logic_not<1>(shiftx_us<2>(p_s_2e_rbs.curr, add_uu<32>(value<30>{0u}.concat(p_s_2e_rhn).concat(value<1>{0u}).val(), value<32>{0u})))), logic_or<1>(logic_not<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_226_24_memrd_24_941_24__5c_d__fe__DATA), p_s_2e_fence__ok));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$961 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$960 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$959 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$958 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$957 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$956 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$955 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:237$add$954
	p_s_2e_nbusy = add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(value<4>{0u}, p_s_2e_idbusy.curr.slice<0>().val()), p_s_2e_idbusy.curr.slice<1>().val()), p_s_2e_idbusy.curr.slice<2>().val()), p_s_2e_idbusy.curr.slice<3>().val()), p_s_2e_idbusy.curr.slice<4>().val()), p_s_2e_idbusy.curr.slice<5>().val()), p_s_2e_idbusy.curr.slice<6>().val()), p_s_2e_idbusy.curr.slice<7>().val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:329.28-329.48
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:329$logic_and$1083
	p_s_2e_wf__pop = logic_and<1>(p_s_2e_m__wvalid, p_m__wready);
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:326$logic_and$1077 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:326$ne$1076 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:326$eq$1075
	p_s_2e_wq__pop = logic_and<1>(logic_not<1>(p_s_2e_cl.curr), reduce_bool<1>(p_s_2e_wq__n.curr));
	// connection
	p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_wd = p_c_2e_c__wd.curr.slice<63,0>().val();
	// connection
	p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_wd = p_c_2e_c__wd.curr.slice<127,64>().val();
	// connection
	p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_wd = p_c_2e_c__wd.curr.slice<191,128>().val();
	// connection
	p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_wd = p_c_2e_c__wd.curr.slice<255,192>().val();
	// connection
	p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_wd = p_s_2e_rw__wd.curr.slice<63,0>().val();
	// connection
	p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_wd = p_s_2e_rw__wd.curr.slice<127,64>().val();
	// connection
	p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_wd = p_s_2e_rw__wd.curr.slice<191,128>().val();
	// connection
	p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_wd = p_s_2e_rw__wd.curr.slice<255,192>().val();
	// cells $flatten\s.$procmux$2897 $flatten\s.$procmux$2903 $flatten\s.$procmux$2909 $flatten\s.$procmux$2915 $flatten\s.$procmux$2921 $flatten\s.$procmux$2927 $flatten\s.$procmux$2933 $flatten\s.$procmux$2939
	p_s_2e_roff = (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_975__Y ? p_s_2e_idoff_5b_7_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_974__Y ? p_s_2e_idoff_5b_6_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_973__Y ? p_s_2e_idoff_5b_5_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_972__Y ? p_s_2e_idoff_5b_4_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_971__Y ? p_s_2e_idoff_5b_3_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_970__Y ? p_s_2e_idoff_5b_2_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_969__Y ? p_s_2e_idoff_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_246_24_eq_24_968__Y ? p_s_2e_idoff_5b_0_5d_.curr : value<11>{0u}))))))));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:330.29-330.31
	// memory \s.wq read port 0
	auto tmp_66 = memory_index(p_s_2e_wq__rp.curr, 0, 8);
	CXXRTL_ASSERT(tmp_66.valid && "out of bounds read");
	if(tmp_66.valid) {
		value<21> tmp_67 = memory_p_s_2e_wq[tmp_66.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA = tmp_67;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA = value<21> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:176.25-176.29
	// memory \s.d_wn read port 4
	auto tmp_68 = memory_index(p_c_2e_c__idx, 0, 64);
	CXXRTL_ASSERT(tmp_68.valid && "out of bounds read");
	if(tmp_68.valid) {
		value<12> tmp_69 = memory_p_s_2e_d__wn[tmp_68.index];
		value<12>() = tmp_69;
	} else {
		value<12>() = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:388.27-388.29
	// memory \s.wf read port 0
	auto tmp_70 = memory_index(p_s_2e_wf__rp.curr, 0, 8);
	CXXRTL_ASSERT(tmp_70.valid && "out of bounds read");
	if(tmp_70.valid) {
		value<257> tmp_71 = memory_p_s_2e_wf[tmp_70.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_388_24_memrd_24_1169_24__5c_wf__DATA = tmp_71;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_388_24_memrd_24_1169_24__5c_wf__DATA = value<257> {};
	}
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1198 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:396$logic_not$1197 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1196 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:396$logic_not$1195 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1194 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:396$eq$1193 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1192 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:396$logic_not$1191 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1190 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:396$logic_not$1189 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1188 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:395$eq$1187 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1186 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:395$eq$1185 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1184 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:395$eq$1183 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1182 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:395$eq$1181 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1180 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_not$1179 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1178 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$eq$1177 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1176 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_not$1175 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$logic_and$1174 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:394$eq$1173
	p_s_2e_flushed = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, eq_uu<1>(p_s_2e_r__tile.curr, p_n__tiles)), logic_not<1>(p_s_2e_r__act.curr)), eq_uu<1>(p_s_2e_w__tile.curr, p_n__tiles)), logic_not<1>(p_s_2e_w__act.curr)), eq_uu<1>(p_s_2e_aw__cnt.curr, p_s_2e_b__cnt.curr)), logic_not<1>(p_s_2e_wq__n.curr)), logic_not<1>(p_s_2e_cl.curr)), logic_not<1>(p_s_2e_wf__n.curr)), logic_not<1>(p_s_2e_v1.curr)), logic_not<1>(p_s_2e_v2.curr)), logic_not<1>(p_s_2e_idbusy.curr)), logic_not<1>(p_s_2e_m__arvalid.curr)), logic_not<1>(p_s_2e_m__awvalid.curr));
	// connection
	p_s_2e_c__wr__beats = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_176_24_memrd_24_926_24__5c_d__wn__DATA;
	// connection
	p_s_2e_wf__head = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_388_24_memrd_24_1169_24__5c_wf__DATA;
	// connection
	p_s_2e_m__wdata = p_s_2e_wf__head.slice<255,0>().val();
	// connection
	p_s_2e_m__wlast = p_s_2e_wf__head.slice<256>().val();
	// connection
	p_s_2e_err = p_s_2e_err__w.curr.concat(p_s_2e_err__r.curr).val();
	// connection
	p_s_2e_wq__head = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_330_24_memrd_24_1084_24__5c_wq__DATA;
}

CXXRTL_EXTREMELY_COLD
void p_eml__b2__channel::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "eml_b2_channel", metadata_map({
			{ "dynports", INT64_C(1) },
			{ "top", UINT64_C(1) },
			{ "src", "hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:150.1-245.10" },
		}), std::move(cell_attrs));
		scopes->add(path, "c", "eml_tile_consumer_standin", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000seml_tile_consumer_standin\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:19.1-148.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:235.60-242.96\000");
		scopes->add(path, "s", "eml_hbm2_pingpong_streamer", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000seml_hbm2_pingpong_streamer\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:67.1-397.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:217.92-233.65\000");
		scopes->add(path, "s rbuf col[3].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:33.1-49.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:62.40-63.83\000");
		scopes->add(path, "s rbuf col[2].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:33.1-49.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:62.40-63.83\000");
		scopes->add(path, "s rbuf col[1].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:33.1-49.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:62.40-63.83\000");
		scopes->add(path, "s rbuf col[0].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:33.1-49.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:62.40-63.83\000");
		scopes->add(path, "s rbuf", "b2_pingpong_buf", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_pingpong_buf\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:51.1-65.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:182.41-183.78\000");
		scopes->add(path, "s wbuf col[3].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:33.1-49.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:62.40-63.83\000");
		scopes->add(path, "s wbuf col[2].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:33.1-49.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:62.40-63.83\000");
		scopes->add(path, "s wbuf col[1].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:33.1-49.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:62.40-63.83\000");
		scopes->add(path, "s wbuf col[0].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:33.1-49.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:62.40-63.83\000");
		scopes->add(path, "s wbuf", "b2_pingpong_buf", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_pingpong_buf\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:51.1-65.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:187.41-188.81\000");
	}
	if (items) {
		items->add(path, "c clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:22.26-22.29\000", debug_alias(), p_clk);
		items->add(path, "c rst", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:23.26-23.29\000", debug_alias(), p_rst);
		items->add(path, "c start", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:24.26-24.31\000", debug_alias(), p_start);
		items->add(path, "c n_tiles", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:25.26-25.33\000", debug_alias(), p_n__tiles);
		items->add(path, "c cfg_cpb", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:26.26-26.33\000", debug_alias(), p_cfg__cpb);
		items->add(path, "c c_idx", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:27.26-27.31\000", debug_eval_outline, p_c_2e_c__idx);
		items->add(path, "c c_mode", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:28.26-28.32\000", debug_eval_outline, p_s_2e_c__mode);
		items->add(path, "c c_rd_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:29.26-29.36\000", debug_eval_outline, p_s_2e_c__rd__beats);
		items->add(path, "c c_wr_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:30.26-30.36\000", debug_eval_outline, p_s_2e_c__wr__beats);
		items->add(path, "c rb_full", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:31.26-31.33\000", debug_eval_outline, p_s_2e_rb__full);
		items->add(path, "c wb_free", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:32.26-32.33\000", debug_eval_outline, p_s_2e_wb__free);
		items->add(path, "c c_start", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:33.26-33.33\000", p_c_2e_c__start, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_start_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:34.26-34.35\000", p_c_2e_c__start__h, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_done", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:35.26-35.32\000", p_c_2e_c__done, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_done_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:36.26-36.34\000", p_c_2e_c__done__h, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:37.26-37.30\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "c c_ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:38.26-38.30\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "c c_rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:39.26-39.30\000", debug_eval_outline, p_s_2e_rbuf_2e_rd);
		items->add(path, "c c_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:40.26-40.30\000", p_c_2e_c__we, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:41.26-41.30\000", p_c_2e_c__wa, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:42.26-42.30\000", p_c_2e_c__wd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c obs_valid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:43.26-43.35\000", p_c_2e_obs__valid, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c obs_tile", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:44.26-44.34\000", p_c_2e_obs__tile, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c obs_beat", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:45.26-45.34\000", p_c_2e_obs__beat, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c obs_data", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:46.26-46.34\000", p_c_2e_obs__data, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c tiles_done", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:47.26-47.36\000", p_c_2e_tiles__done, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n_busy", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:48.26-48.32\000", p_c_2e_n__busy, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n_switch", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:49.26-49.34\000", p_c_2e_n__switch, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n_stall_r", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:50.26-50.35\000", p_c_2e_n__stall__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n_stall_w", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:51.26-51.35\000", p_c_2e_n__stall__w, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n_warmup", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:52.26-52.34\000", p_c_2e_n__warmup, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c running", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:54.18-54.25\000", p_c_2e_running, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c act", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:54.27-54.30\000", p_c_2e_act, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c h", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:54.32-54.33\000", p_c_2e_h, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c warm", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:54.35-54.39\000", p_c_2e_warm, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c t", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:55.18-55.19\000", p_c_2e_t, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c ti", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:56.18-56.20\000", p_c_2e_ti, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c k", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:57.18-57.19\000", p_c_2e_k, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:57.21-57.22\000", p_c_2e_n, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c md", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:58.18-58.20\000", p_c_2e_md, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c cc", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:59.18-59.20\000", p_c_2e_cc, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c p1", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.18-61.20\000", p_c_2e_p1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c p2", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.22-61.24\000", p_c_2e_p2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c h1", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.26-61.28\000", p_c_2e_h1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c h2", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.30-61.32\000", p_c_2e_h2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c z1", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.34-61.36\000", p_c_2e_z1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c z2", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:61.38-61.40\000", p_c_2e_z2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c m1", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:62.18-62.20\000", p_c_2e_m1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c m2", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:62.22-62.24\000", p_c_2e_m2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c k1", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:63.18-63.20\000", p_c_2e_k1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c k2", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:63.22-63.24\000", p_c_2e_k2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c t1", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:64.18-64.20\000", p_c_2e_t1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c t2", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:64.22-64.24\000", p_c_2e_t2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c th", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:67.12-67.14\000", debug_eval_outline, p_c_2e_th);
		items->add(path, "c can", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:68.12-68.15\000", debug_eval_outline, p_c_2e_can);
		items->add(path, "c empty", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:69.12-69.17\000", debug_eval_outline, p_c_2e_empty);
		items->add(path, "c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$659.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:77.30-77.30\000", p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$659.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:78.24-78.25\000", p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$659.j", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:79.17-79.18\000", p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_659_2e_j, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:85.29-85.29\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:86.24-86.25\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.j", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:87.17-87.18\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_j, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.w", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.20-88.21\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_w, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.m", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.23-88.24\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_m, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.v", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.26-88.27\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_v, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.g", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.29-88.30\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_g, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.ag", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.32-88.34\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_ag, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.m1_", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.36-88.39\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_m1__, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.v1_", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.41-88.44\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_v1__, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:142$660.w1_", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:88.46-88.49\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_142_24_660_2e_w1__, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$661.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_661_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$661.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_661_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$662.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_662_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$662.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_662_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$663.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_663_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$663.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_663_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$664.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_664_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$664.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_664_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$665.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_665_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:93$665.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_93_24_665_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$666.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_666_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:94$666.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_94_24_666_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$667.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_667_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$667.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_667_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$668.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:73.24-73.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_668_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:95$668.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:74.22-74.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__b2__channel_2e_v_3a_95_24_668_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:78.30-78.33\000", debug_alias(), p_clk);
		items->add(path, "s rst", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:79.30-79.33\000", debug_alias(), p_rst);
		items->add(path, "s desc_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:81.30-81.37\000", debug_alias(), p_desc__we);
		items->add(path, "s desc_idx", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:82.30-82.38\000", debug_alias(), p_desc__idx);
		items->add(path, "s desc_rd_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:83.30-83.42\000", debug_alias(), p_desc__rd__addr);
		items->add(path, "s desc_rd_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:84.30-84.43\000", debug_alias(), p_desc__rd__beats);
		items->add(path, "s desc_wr_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:85.30-85.42\000", debug_alias(), p_desc__wr__addr);
		items->add(path, "s desc_wr_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:86.30-86.43\000", debug_alias(), p_desc__wr__beats);
		items->add(path, "s desc_mode", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:87.30-87.39\000", debug_alias(), p_desc__mode);
		items->add(path, "s desc_fence", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:88.30-88.40\000", debug_alias(), p_desc__fence);
		items->add(path, "s start", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:89.30-89.35\000", debug_alias(), p_start);
		items->add(path, "s n_tiles", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:90.30-90.37\000", debug_alias(), p_n__tiles);
		items->add(path, "s cfg_max_len", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:91.30-91.41\000", debug_alias(), p_cfg__max__len);
		items->add(path, "s run", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:92.30-92.33\000", p_s_2e_run, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s flushed", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:93.30-93.37\000", debug_eval_outline, p_s_2e_flushed);
		items->add(path, "s c_idx", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:95.30-95.35\000", debug_eval_outline, p_c_2e_c__idx);
		items->add(path, "s c_mode", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:96.30-96.36\000", debug_eval_outline, p_s_2e_c__mode);
		items->add(path, "s c_rd_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:97.30-97.40\000", debug_eval_outline, p_s_2e_c__rd__beats);
		items->add(path, "s c_wr_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:98.30-98.40\000", debug_eval_outline, p_s_2e_c__wr__beats);
		items->add(path, "s rb_full", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:99.30-99.37\000", debug_eval_outline, p_s_2e_rb__full);
		items->add(path, "s wb_free", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:100.30-100.37\000", debug_eval_outline, p_s_2e_wb__free);
		items->add(path, "s c_start", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:101.30-101.37\000", debug_alias(), p_c_2e_c__start);
		items->add(path, "s c_start_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:102.30-102.39\000", debug_alias(), p_c_2e_c__start__h);
		items->add(path, "s c_done", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:103.30-103.36\000", debug_alias(), p_c_2e_c__done);
		items->add(path, "s c_done_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:104.30-104.38\000", debug_alias(), p_c_2e_c__done__h);
		items->add(path, "s c_re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:105.30-105.34\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s c_ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:106.30-106.34\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s c_rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:107.30-107.34\000", debug_eval_outline, p_s_2e_rbuf_2e_rd);
		items->add(path, "s c_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:108.30-108.34\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s c_wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:109.30-109.34\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s c_wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:110.30-110.34\000", debug_alias(), p_c_2e_c__wd);
		items->add(path, "s m_arid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:112.30-112.36\000", p_s_2e_m__arid, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s m_araddr", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:113.30-113.38\000", p_s_2e_m__araddr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s m_arlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:114.30-114.37\000", p_s_2e_m__arlen, 0, debug_item::DRIVEN_SYNC);
		static const value<3> const_p_s_2e_m__arsize = value<3>{0x5u};
		items->add(path, "s m_arsize", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:115.30-115.38\000", const_p_s_2e_m__arsize);
		static const value<2> const_p_s_2e_m__arburst = value<2>{0x1u};
		items->add(path, "s m_arburst", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:116.30-116.39\000", const_p_s_2e_m__arburst);
		items->add(path, "s m_arvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:117.30-117.39\000", p_s_2e_m__arvalid, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s m_arready", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:118.30-118.39\000", debug_alias(), p_m__arready);
		items->add(path, "s m_rid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:119.30-119.35\000", debug_alias(), p_m__rid);
		items->add(path, "s m_rdata", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:120.30-120.37\000", debug_alias(), p_m__rdata);
		items->add(path, "s m_rresp", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:121.30-121.37\000", debug_alias(), p_m__rresp);
		items->add(path, "s m_rlast", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:122.30-122.37\000", debug_alias(), p_m__rlast);
		items->add(path, "s m_rvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:123.30-123.38\000", debug_alias(), p_m__rvalid);
		static const value<1> const_p_s_2e_m__rready = value<1>{0x1u};
		items->add(path, "s m_rready", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:124.30-124.38\000", const_p_s_2e_m__rready);
		static const value<3> const_p_s_2e_m__awid = value<3>{0u};
		items->add(path, "s m_awid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:126.30-126.36\000", const_p_s_2e_m__awid);
		items->add(path, "s m_awaddr", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:127.30-127.38\000", p_s_2e_m__awaddr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s m_awlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:128.30-128.37\000", p_s_2e_m__awlen, 0, debug_item::DRIVEN_SYNC);
		static const value<3> const_p_s_2e_m__awsize = value<3>{0x5u};
		items->add(path, "s m_awsize", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:129.30-129.38\000", const_p_s_2e_m__awsize);
		static const value<2> const_p_s_2e_m__awburst = value<2>{0x1u};
		items->add(path, "s m_awburst", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:130.30-130.39\000", const_p_s_2e_m__awburst);
		items->add(path, "s m_awvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:131.30-131.39\000", p_s_2e_m__awvalid, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s m_awready", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:132.30-132.39\000", debug_alias(), p_m__awready);
		items->add(path, "s m_wdata", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:133.30-133.37\000", debug_eval_outline, p_s_2e_m__wdata);
		static const value<32> const_p_s_2e_m__wstrb = value<32>{0xffffffffu};
		items->add(path, "s m_wstrb", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:134.31-134.38\000", const_p_s_2e_m__wstrb);
		items->add(path, "s m_wlast", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:135.30-135.37\000", debug_eval_outline, p_s_2e_m__wlast);
		items->add(path, "s m_wvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:136.30-136.38\000", debug_eval_outline, p_s_2e_m__wvalid);
		items->add(path, "s m_wready", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:137.30-137.38\000", debug_alias(), p_m__wready);
		items->add(path, "s m_bid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:138.30-138.35\000", debug_alias(), p_m__bid);
		items->add(path, "s m_bresp", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:139.30-139.37\000", debug_alias(), p_m__bresp);
		items->add(path, "s m_bvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:140.30-140.38\000", debug_alias(), p_m__bvalid);
		static const value<1> const_p_s_2e_m__bready = value<1>{0x1u};
		items->add(path, "s m_bready", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:141.30-141.38\000", const_p_s_2e_m__bready);
		items->add(path, "s err", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:143.30-143.33\000", debug_eval_outline, p_s_2e_err);
		items->add(path, "s max_rd_out", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:144.30-144.40\000", p_s_2e_max__rd__out, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s err_r", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:150.15-150.20\000", p_s_2e_err__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s err_w", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:150.22-150.27\000", p_s_2e_err__w, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rw_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:179.19-179.24\000", p_s_2e_rw__we, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rw_wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:180.19-180.24\000", p_s_2e_rw__wa, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rw_wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:181.19-181.24\000", p_s_2e_rw__wd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wb_re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:184.19-184.24\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wb_ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:185.19-185.24\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wb_rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:186.19-186.24\000", debug_eval_outline, p_s_2e_wbuf_2e_rd);
		items->add(path, "s cap", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:191.16-191.19\000", debug_eval_outline, p_s_2e_cap);
		items->add(path, "s r_tile", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:205.19-205.25\000", p_s_2e_r__tile, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_act", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:206.19-206.24\000", p_s_2e_r__act, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:206.26-206.29\000", p_s_2e_r__h, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:207.19-207.25\000", p_s_2e_r__addr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_rem", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:208.19-208.24\000", p_s_2e_r__rem, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_off", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:209.19-209.24\000", p_s_2e_r__off, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rbs", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:210.19-210.22\000", p_s_2e_rbs, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idbusy", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:213.19-213.25\000", p_s_2e_idbusy, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idh", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:214.19-214.22\000", p_s_2e_idh, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s w_tile", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:218.19-218.25\000", p_s_2e_w__tile, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s w_act", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:219.19-219.24\000", p_s_2e_w__act, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s aw_cnt", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:220.19-220.25\000", p_s_2e_aw__cnt, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s b_cnt", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:220.27-220.32\000", p_s_2e_b__cnt, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rti", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:222.19-222.22\000", debug_eval_outline, p_s_2e_rti);
		items->add(path, "s rhn", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:223.19-223.22\000", debug_eval_outline, p_s_2e_rhn);
		items->add(path, "s fence_ok", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:224.19-224.27\000", debug_eval_outline, p_s_2e_fence__ok);
		items->add(path, "s r_start", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:225.19-225.26\000", debug_eval_outline, p_s_2e_r__start);
		items->add(path, "s rlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:227.19-227.23\000", debug_eval_outline, p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_875_2e__24_result);
		items->add(path, "s fid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:229.19-229.22\000", debug_eval_outline, p_s_2e_fid);
		items->add(path, "s fany", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:230.19-230.23\000", debug_eval_outline, p_s_2e_fany);
		items->add(path, "s nbusy", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:231.19-231.24\000", debug_eval_outline, p_s_2e_nbusy);
		static const value<32> const_p_s_2e_i = value<32>{0x8u};
		items->add(path, "s i", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:232.13-232.14\000", const_p_s_2e_i);
		static const value<32> const_p_s_2e_iq = value<32>{0x8u};
		items->add(path, "s iq", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:232.16-232.18\000", const_p_s_2e_iq);
		items->add(path, "s ir", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:232.20-232.22\000", p_s_2e_ir, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s iw", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:232.24-232.26\000", p_s_2e_iw, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_issue", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:239.10-239.17\000", debug_eval_outline, p_s_2e_r__issue);
		items->add(path, "s rh", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:241.19-241.21\000", debug_eval_outline, p_s_2e_rh);
		items->add(path, "s roff", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:242.19-242.23\000", debug_eval_outline, p_s_2e_roff);
		items->add(path, "s w_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:300.19-300.22\000", p_s_2e_w__h, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s w_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:301.19-301.25\000", p_s_2e_w__addr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s w_rem", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:302.19-302.24\000", p_s_2e_w__rem, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s w_off", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:303.19-303.24\000", p_s_2e_w__off, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wbs", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:304.19-304.22\000", p_s_2e_wbs, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wq_wp", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:308.19-308.24\000", p_s_2e_wq__wp, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wq_rp", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:308.26-308.31\000", p_s_2e_wq__rp, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wq_n", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:309.19-309.23\000", p_s_2e_wq__n, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s cl", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:311.19-311.21\000", p_s_2e_cl, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s coff", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:312.19-312.23\000", p_s_2e_coff, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s ch", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:313.19-313.21\000", p_s_2e_ch, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s ctl", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:313.23-313.26\000", p_s_2e_ctl, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s v1", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:314.19-314.21\000", p_s_2e_v1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s v2", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:314.23-314.25\000", p_s_2e_v2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s l1", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:314.27-314.29\000", p_s_2e_l1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s l2", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:314.31-314.33\000", p_s_2e_l2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wf_wp", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:317.19-317.24\000", p_s_2e_wf__wp, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wf_rp", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:317.26-317.31\000", p_s_2e_wf__rp, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wf_n", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:318.19-318.23\000", p_s_2e_wf__n, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wti", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:320.19-320.22\000", debug_eval_outline, p_s_2e_wti);
		items->add(path, "s whn", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:321.19-321.22\000", debug_eval_outline, p_s_2e_whn);
		items->add(path, "s w_start", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:322.19-322.26\000", debug_eval_outline, p_s_2e_w__start);
		items->add(path, "s wlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323.19-323.23\000", debug_eval_outline, p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_876_2e__24_result);
		items->add(path, "s w_out", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:324.19-324.24\000", debug_eval_outline, p_s_2e_w__out);
		items->add(path, "s w_issue", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:325.19-325.26\000", debug_eval_outline, p_s_2e_w__issue);
		items->add(path, "s wq_pop", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:326.19-326.25\000", debug_eval_outline, p_s_2e_wq__pop);
		items->add(path, "s wf_pop", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:329.19-329.25\000", debug_eval_outline, p_s_2e_wf__pop);
		items->add(path, "s wq_head", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:330.19-330.26\000", debug_eval_outline, p_s_2e_wq__head);
		items->add(path, "s wf_head", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:388.17-388.24\000", debug_eval_outline, p_s_2e_wf__head);
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:227$875.$result", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:192.24-192.24\000", debug_eval_outline, p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_875_2e__24_result);
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323$876.$result", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:192.24-192.24\000", debug_eval_outline, p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_876_2e__24_result);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e__24_result = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:227$877.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:192.24-192.24\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e__24_result);
		static const value<12> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e_rem = value<12>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:227$877.rem", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:193.22-193.25\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e_rem);
		static const value<7> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e_line__beat = value<7>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:227$877.line_beat", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:194.25-194.34\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e_line__beat);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e_mx = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:227$877.mx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:195.21-195.23\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e_mx);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e_a = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:227$877.a", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:196.19-196.20\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e_a);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e_b = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:227$877.b", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:196.22-196.23\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_227_24_877_2e_b);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e__24_result = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323$878.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:192.24-192.24\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e__24_result);
		static const value<12> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e_rem = value<12>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323$878.rem", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:193.22-193.25\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e_rem);
		static const value<7> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e_line__beat = value<7>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323$878.line_beat", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:194.25-194.34\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e_line__beat);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e_mx = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323$878.mx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:195.21-195.23\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e_mx);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e_a = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323$878.a", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:196.19-196.20\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e_a);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e_b = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:323$878.b", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:196.22-196.23\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_323_24_878_2e_b);
		items->add(path, "s idoff[0]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24\000", p_s_2e_idoff_5b_0_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[1]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24\000", p_s_2e_idoff_5b_1_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[2]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24\000", p_s_2e_idoff_5b_2_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[3]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24\000", p_s_2e_idoff_5b_3_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[4]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24\000", p_s_2e_idoff_5b_4_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[5]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24\000", p_s_2e_idoff_5b_5_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[6]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24\000", p_s_2e_idoff_5b_6_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[7]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:215.19-215.24\000", p_s_2e_idoff_5b_7_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rneed[0]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:211.19-211.24\000", p_s_2e_rneed_5b_0_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rneed[1]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:211.19-211.24\000", p_s_2e_rneed_5b_1_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rgot[0]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:212.19-212.23\000", p_s_2e_rgot_5b_0_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rgot[1]", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:212.19-212.23\000", p_s_2e_rgot_5b_1_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_ra$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170$879_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.9-170.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_ra$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170$879_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.9-170.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_ra$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170$879_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.9-170.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_879__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_rn$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170$880_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.42-170.73\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_rn$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170$880_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.42-170.73\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_rn$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170$880_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:170.42-170.73\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_170_24_880__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wa$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171$881_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.9-171.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wa$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171$881_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.9-171.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wa$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171$881_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.9-171.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_881__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wn$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171$882_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.42-171.73\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wn$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171$882_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.42-171.73\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wn$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171$882_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:171.42-171.73\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_171_24_882__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_md$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172$883_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.9-172.36\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_md$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172$883_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.9-172.36\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_md$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172$883_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.9-172.36\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_883__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_fe$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172$884_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.42-172.70\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_fe$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172$884_DATA", "single_bit_vector\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.42-172.70\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_fe$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172$884_EN", "single_bit_vector\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:172.42-172.70\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_172_24_884__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wq$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349$885_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349.17-349.83\000", i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wq$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349$885_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349.17-349.83\000", i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wq$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349$885_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:349.17-349.83\000", i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_349_24_885__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wf$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367$886_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367.27-367.51\000", i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wf$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367$886_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367.27-367.51\000", i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wf$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367$886_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:367.27-367.51\000", i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_367_24_886__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[3].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s rbuf col[3].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28\000", debug_alias(), p_s_2e_rw__we);
		items->add(path, "s rbuf col[3].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:36.26-36.28\000", debug_alias(), p_s_2e_rw__wa);
		items->add(path, "s rbuf col[3].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28\000", debug_eval_outline, p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_wd);
		items->add(path, "s rbuf col[3].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:38.26-38.28\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s rbuf col[3].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:39.26-39.28\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s rbuf col[3].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28\000", p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[3].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18\000", p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[2].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s rbuf col[2].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28\000", debug_alias(), p_s_2e_rw__we);
		items->add(path, "s rbuf col[2].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:36.26-36.28\000", debug_alias(), p_s_2e_rw__wa);
		items->add(path, "s rbuf col[2].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28\000", debug_eval_outline, p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_wd);
		items->add(path, "s rbuf col[2].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:38.26-38.28\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s rbuf col[2].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:39.26-39.28\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s rbuf col[2].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28\000", p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[2].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18\000", p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[1].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s rbuf col[1].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28\000", debug_alias(), p_s_2e_rw__we);
		items->add(path, "s rbuf col[1].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:36.26-36.28\000", debug_alias(), p_s_2e_rw__wa);
		items->add(path, "s rbuf col[1].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28\000", debug_eval_outline, p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_wd);
		items->add(path, "s rbuf col[1].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:38.26-38.28\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s rbuf col[1].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:39.26-39.28\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s rbuf col[1].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28\000", p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[1].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18\000", p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[0].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s rbuf col[0].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28\000", debug_alias(), p_s_2e_rw__we);
		items->add(path, "s rbuf col[0].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:36.26-36.28\000", debug_alias(), p_s_2e_rw__wa);
		items->add(path, "s rbuf col[0].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28\000", debug_eval_outline, p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_wd);
		items->add(path, "s rbuf col[0].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:38.26-38.28\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s rbuf col[0].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:39.26-39.28\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s rbuf col[0].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28\000", p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[0].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18\000", p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:58.26-58.28\000", debug_eval_outline, p_s_2e_rbuf_2e_rd);
		items->add(path, "s rbuf ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:57.26-57.28\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s rbuf re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:56.26-56.28\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s rbuf wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:55.26-55.28\000", debug_alias(), p_s_2e_rw__wd);
		items->add(path, "s rbuf wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:54.26-54.28\000", debug_alias(), p_s_2e_rw__wa);
		items->add(path, "s rbuf we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:53.26-53.28\000", debug_alias(), p_s_2e_rw__we);
		items->add(path, "s rbuf clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:52.26-52.29\000", debug_alias(), p_clk);
		items->add(path, "s wbuf col[3].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s wbuf col[3].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s wbuf col[3].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:36.26-36.28\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s wbuf col[3].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28\000", debug_eval_outline, p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_wd);
		items->add(path, "s wbuf col[3].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:38.26-38.28\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wbuf col[3].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:39.26-39.28\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wbuf col[3].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28\000", p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[3].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18\000", p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[2].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s wbuf col[2].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s wbuf col[2].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:36.26-36.28\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s wbuf col[2].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28\000", debug_eval_outline, p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_wd);
		items->add(path, "s wbuf col[2].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:38.26-38.28\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wbuf col[2].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:39.26-39.28\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wbuf col[2].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28\000", p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[2].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18\000", p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[1].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s wbuf col[1].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s wbuf col[1].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:36.26-36.28\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s wbuf col[1].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28\000", debug_eval_outline, p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_wd);
		items->add(path, "s wbuf col[1].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:38.26-38.28\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wbuf col[1].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:39.26-39.28\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wbuf col[1].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28\000", p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[1].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18\000", p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[0].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s wbuf col[0].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:35.26-35.28\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s wbuf col[0].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:36.26-36.28\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s wbuf col[0].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:37.26-37.28\000", debug_eval_outline, p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_wd);
		items->add(path, "s wbuf col[0].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:38.26-38.28\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wbuf col[0].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:39.26-39.28\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wbuf col[0].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:40.26-40.28\000", p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[0].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:43.17-43.18\000", p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45$650_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:45.17-45.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f__2e_audit__before_2f_eml__hbm2__pingpong__streamer_2e_v_3a_45_24_650__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:58.26-58.28\000", debug_eval_outline, p_s_2e_wbuf_2e_rd);
		items->add(path, "s wbuf ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:57.26-57.28\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wbuf re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:56.26-56.28\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wbuf wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:55.26-55.28\000", debug_alias(), p_c_2e_c__wd);
		items->add(path, "s wbuf wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:54.26-54.28\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s wbuf we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:53.26-53.28\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s wbuf clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:52.26-52.29\000", debug_alias(), p_clk);
		items->add(path, "tiles_done", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:215.19-215.29\000", debug_alias(), p_c_2e_tiles__done);
		items->add(path, "c_wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:214.25-214.29\000", debug_alias(), p_c_2e_c__wd);
		items->add(path, "c_rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:214.19-214.23\000", debug_eval_outline, p_s_2e_rbuf_2e_rd);
		items->add(path, "flushed", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:213.74-213.81\000", debug_eval_outline, p_s_2e_flushed);
		items->add(path, "run", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:213.69-213.72\000", debug_alias(), p_s_2e_run);
		items->add(path, "c_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:213.63-213.67\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "c_re", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:213.57-213.61\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "c_done_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:213.47-213.55\000", debug_alias(), p_c_2e_c__done__h);
		items->add(path, "c_done", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:213.39-213.45\000", debug_alias(), p_c_2e_c__done);
		items->add(path, "c_start_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:213.28-213.37\000", debug_alias(), p_c_2e_c__start__h);
		items->add(path, "c_start", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:213.19-213.26\000", debug_alias(), p_c_2e_c__start);
		items->add(path, "c_wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:212.49-212.53\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "c_ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:212.43-212.47\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "c_wr_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:212.31-212.41\000", debug_eval_outline, p_s_2e_c__wr__beats);
		items->add(path, "c_rd_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:212.19-212.29\000", debug_eval_outline, p_s_2e_c__rd__beats);
		items->add(path, "wb_free", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:211.36-211.43\000", debug_eval_outline, p_s_2e_wb__free);
		items->add(path, "rb_full", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:211.27-211.34\000", debug_eval_outline, p_s_2e_rb__full);
		items->add(path, "c_mode", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:211.19-211.25\000", debug_eval_outline, p_s_2e_c__mode);
		items->add(path, "c_idx", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:210.19-210.24\000", debug_eval_outline, p_c_2e_c__idx);
		items->add(path, "n_warmup", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:208.30-208.38\000", p_n__warmup, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "n_stall_w", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:207.30-207.39\000", p_n__stall__w, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "n_stall_r", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:206.30-206.39\000", p_n__stall__r, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "n_switch", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:205.30-205.38\000", p_n__switch, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "n_busy", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:204.30-204.36\000", p_n__busy, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "max_rd_out", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:203.30-203.40\000", p_max__rd__out, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "err", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:202.30-202.33\000", p_err, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "obs_data", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:201.30-201.38\000", p_obs__data, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "obs_beat", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:200.30-200.38\000", p_obs__beat, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "obs_tile", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:199.30-199.38\000", p_obs__tile, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "obs_valid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:198.30-198.39\000", p_obs__valid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_bready", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:197.30-197.38\000", p_m__bready, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_bvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:196.30-196.38\000", p_m__bvalid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_bresp", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:195.30-195.37\000", p_m__bresp, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_bid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:194.30-194.35\000", p_m__bid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_wready", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:193.30-193.38\000", p_m__wready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_wvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:192.30-192.38\000", p_m__wvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_wlast", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:191.30-191.37\000", p_m__wlast, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_wstrb", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:190.31-190.38\000", p_m__wstrb, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_wdata", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:189.30-189.37\000", p_m__wdata, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awready", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:188.30-188.39\000", p_m__awready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_awvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:187.30-187.39\000", p_m__awvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awburst", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:186.30-186.39\000", p_m__awburst, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awsize", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:185.30-185.38\000", p_m__awsize, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:184.30-184.37\000", p_m__awlen, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awaddr", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:183.30-183.38\000", p_m__awaddr, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:182.30-182.36\000", p_m__awid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_rready", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:181.30-181.38\000", p_m__rready, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_rvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:180.30-180.38\000", p_m__rvalid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_rlast", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:179.30-179.37\000", p_m__rlast, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_rresp", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:178.30-178.37\000", p_m__rresp, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_rdata", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:177.30-177.37\000", p_m__rdata, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_rid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:176.30-176.35\000", p_m__rid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_arready", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:175.30-175.39\000", p_m__arready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_arvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:174.30-174.39\000", p_m__arvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_arburst", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:173.30-173.39\000", p_m__arburst, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_arsize", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:172.30-172.38\000", p_m__arsize, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_arlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:171.30-171.37\000", p_m__arlen, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_araddr", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:170.30-170.38\000", p_m__araddr, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_arid", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:169.30-169.36\000", p_m__arid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "done", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:168.30-168.34\000", p_done, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "cfg_cpb", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:167.30-167.37\000", p_cfg__cpb, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "cfg_max_len", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:166.30-166.41\000", p_cfg__max__len, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "n_tiles", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:165.30-165.37\000", p_n__tiles, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "start", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:164.30-164.35\000", p_start, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_fence", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:163.30-163.40\000", p_desc__fence, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_mode", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:162.30-162.39\000", p_desc__mode, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_wr_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:161.30-161.43\000", p_desc__wr__beats, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_wr_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:160.30-160.42\000", p_desc__wr__addr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_rd_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:159.30-159.43\000", p_desc__rd__beats, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_rd_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:158.30-158.42\000", p_desc__rd__addr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_idx", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:157.30-157.38\000", p_desc__idx, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:156.30-156.37\000", p_desc__we, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rst", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:155.30-155.33\000", p_rst, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_b2_channel.v:154.30-154.33\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "s d_ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:163.18-163.22\000", memory_p_s_2e_d__ra, 0);
		items->add(path, "s d_rn", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:164.18-164.22\000", memory_p_s_2e_d__rn, 0);
		items->add(path, "s d_wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:165.18-165.22\000", memory_p_s_2e_d__wa, 0);
		items->add(path, "s d_wn", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:166.18-166.22\000", memory_p_s_2e_d__wn, 0);
		items->add(path, "s d_md", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:167.18-167.22\000", memory_p_s_2e_d__md, 0);
		items->add(path, "s d_fe", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:168.18-168.22\000", memory_p_s_2e_d__fe, 0);
		items->add(path, "s wq", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:307.19-307.21\000", memory_p_s_2e_wq, 0);
		items->add(path, "s wf", "src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:316.19-316.21\000", memory_p_s_2e_wf, 0);
		items->add(path, "s rbuf col[3].u mem", "ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46\000", memory_p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_mem, 0);
		items->add(path, "s rbuf col[2].u mem", "ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46\000", memory_p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_mem, 0);
		items->add(path, "s rbuf col[1].u mem", "ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46\000", memory_p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_mem, 0);
		items->add(path, "s rbuf col[0].u mem", "ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46\000", memory_p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_mem, 0);
		items->add(path, "s wbuf col[3].u mem", "ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46\000", memory_p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_mem, 0);
		items->add(path, "s wbuf col[2].u mem", "ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46\000", memory_p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_mem, 0);
		items->add(path, "s wbuf col[1].u mem", "ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46\000", memory_p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_mem, 0);
		items->add(path, "s wbuf col[0].u mem", "ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/.audit_before/eml_hbm2_pingpong_streamer.v:42.43-42.46\000", memory_p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_mem, 0);
	}
}

} // namespace cxxrtl_design

extern "C"
cxxrtl_toplevel cxxrtl_design_create() {
	return new _cxxrtl_toplevel { std::unique_ptr<cxxrtl_design::p_eml__b2__channel>(new cxxrtl_design::p_eml__b2__channel) };
}
