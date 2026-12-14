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
// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:150.1-249.10
struct p_eml__b2__channel : public module {
	// \hdlname: c c_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:33.26-33.33
	wire<1> p_c_2e_c__start;
	// \hdlname: c c_start_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:34.26-34.35
	wire<1> p_c_2e_c__start__h;
	// \hdlname: c c_done
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:35.26-35.32
	wire<1> p_c_2e_c__done;
	// \hdlname: c c_done_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:36.26-36.34
	wire<1> p_c_2e_c__done__h;
	// \hdlname: c c_we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:40.26-40.30
	wire<1> p_c_2e_c__we;
	// \hdlname: c c_wa
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:41.26-41.30
	wire<12> p_c_2e_c__wa;
	// \hdlname: c c_wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:42.26-42.30
	wire<256> p_c_2e_c__wd;
	// \hdlname: c obs_valid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:43.26-43.35
	wire<1> p_c_2e_obs__valid;
	// \hdlname: c obs_tile
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:44.26-44.34
	wire<6> p_c_2e_obs__tile;
	// \hdlname: c obs_beat
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:45.26-45.34
	wire<11> p_c_2e_obs__beat;
	// \hdlname: c obs_data
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:46.26-46.34
	wire<256> p_c_2e_obs__data;
	// \hdlname: c tiles_done
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:47.26-47.36
	wire<7> p_c_2e_tiles__done;
	// \hdlname: c n_busy
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:48.26-48.32
	wire<32> p_c_2e_n__busy;
	// \hdlname: c n_switch
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:49.26-49.34
	wire<32> p_c_2e_n__switch;
	// \hdlname: c n_stall_r
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:50.26-50.35
	wire<32> p_c_2e_n__stall__r;
	// \hdlname: c n_stall_w
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:51.26-51.35
	wire<32> p_c_2e_n__stall__w;
	// \hdlname: c n_warmup
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:52.26-52.34
	wire<32> p_c_2e_n__warmup;
	// \hdlname: c running
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:54.18-54.25
	wire<1> p_c_2e_running;
	// \hdlname: c act
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:54.27-54.30
	wire<1> p_c_2e_act;
	// \hdlname: c h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:54.32-54.33
	wire<1> p_c_2e_h;
	// \hdlname: c warm
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:54.35-54.39
	wire<1> p_c_2e_warm;
	// \hdlname: c t
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:55.18-55.19
	wire<7> p_c_2e_t;
	// \hdlname: c ti
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:56.18-56.20
	wire<6> p_c_2e_ti;
	// \hdlname: c k
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:57.18-57.19
	wire<12> p_c_2e_k;
	// \hdlname: c n
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:57.21-57.22
	wire<12> p_c_2e_n;
	// \hdlname: c md
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:58.18-58.20
	wire<2> p_c_2e_md;
	// \hdlname: c cc
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:59.18-59.20
	wire<10> p_c_2e_cc;
	// \hdlname: c p1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.18-61.20
	wire<1> p_c_2e_p1;
	// \hdlname: c p2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.22-61.24
	wire<1> p_c_2e_p2;
	// \hdlname: c h1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.26-61.28
	wire<1> p_c_2e_h1;
	// \hdlname: c h2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.30-61.32
	wire<1> p_c_2e_h2;
	// \hdlname: c z1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.34-61.36
	wire<1> p_c_2e_z1;
	// \hdlname: c z2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.38-61.40
	wire<1> p_c_2e_z2;
	// \hdlname: c m1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:62.18-62.20
	wire<2> p_c_2e_m1;
	// \hdlname: c m2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:62.22-62.24
	wire<2> p_c_2e_m2;
	// \hdlname: c k1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:63.18-63.20
	wire<11> p_c_2e_k1;
	// \hdlname: c k2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:63.22-63.24
	wire<11> p_c_2e_k2;
	// \hdlname: c t1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:64.18-64.20
	wire<6> p_c_2e_t1;
	// \hdlname: c t2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:64.22-64.24
	wire<6> p_c_2e_t2;
	// \hdlname: c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$761.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:78.30-78.30
	wire<256> p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e__24_result;
	// \hdlname: c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$761.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:79.24-79.25
	wire<256> p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e_x;
	// \hdlname: c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$761.j
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:80.17-80.18
	wire<32> p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e_j;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:86.29-86.29
	wire<256> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e__24_result;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:87.24-87.25
	wire<256> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_x;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.j
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:88.17-88.18
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_j;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.w
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.20-89.21
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_w;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.m
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.23-89.24
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_m;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.v
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.26-89.27
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_v;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.g
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.29-89.30
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_g;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.ag
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.32-89.34
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_ag;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.m1_
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.36-89.39
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_m1__;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.v1_
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.41-89.44
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_v1__;
	// \hdlname: c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.w1_
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.46-89.49
	wire<32> p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_w1__;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$763.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_763_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$763.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_763_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$764.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_764_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$764.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_764_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$765.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_765_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$765.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_765_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$766.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_766_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$766.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_766_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$767.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_767_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$767.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_767_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$768.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_768_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$768.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_768_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$769.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_769_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$769.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_769_2e_x;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$770.$result
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_770_2e__24_result;
	// \hdlname: c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$770.x
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23
	wire<32> p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_770_2e_x;
	// \hdlname: s run
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:110.30-110.33
	wire<1> p_s_2e_run;
	// \hdlname: s m_arid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:130.30-130.36
	wire<3> p_s_2e_m__arid;
	// \hdlname: s m_araddr
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:131.30-131.38
	wire<34> p_s_2e_m__araddr;
	// \hdlname: s m_arlen
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:132.30-132.37
	wire<8> p_s_2e_m__arlen;
	// \hdlname: s m_arvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:135.30-135.39
	wire<1> p_s_2e_m__arvalid;
	// \hdlname: s m_awaddr
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:145.30-145.38
	wire<34> p_s_2e_m__awaddr;
	// \hdlname: s m_awlen
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:146.30-146.37
	wire<8> p_s_2e_m__awlen;
	// \hdlname: s m_awvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:149.30-149.39
	wire<1> p_s_2e_m__awvalid;
	// \hdlname: s max_rd_out
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:162.30-162.40
	wire<4> p_s_2e_max__rd__out;
	// \hdlname: s err_r
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:168.15-168.20
	wire<2> p_s_2e_err__r;
	// \hdlname: s err_w
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:168.22-168.27
	wire<2> p_s_2e_err__w;
	// \hdlname: s rw_we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:208.19-208.24
	wire<1> p_s_2e_rw__we;
	// \hdlname: s rw_wa
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:209.19-209.24
	wire<12> p_s_2e_rw__wa;
	// \hdlname: s rw_wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:210.19-210.24
	wire<256> p_s_2e_rw__wd;
	// \hdlname: s r_tile
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:234.19-234.25
	wire<7> p_s_2e_r__tile;
	// \hdlname: s r_act
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:235.19-235.24
	wire<1> p_s_2e_r__act;
	// \hdlname: s r_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:235.26-235.29
	wire<1> p_s_2e_r__h;
	// \hdlname: s r_addr
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:236.19-236.25
	wire<34> p_s_2e_r__addr;
	// \hdlname: s r_rem
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:237.19-237.24
	wire<12> p_s_2e_r__rem;
	// \hdlname: s r_off
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:238.19-238.24
	wire<11> p_s_2e_r__off;
	// \hdlname: s rbs
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:239.19-239.22
	wire<4> p_s_2e_rbs;
	// \hdlname: s idbusy
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:242.19-242.25
	wire<8> p_s_2e_idbusy;
	// \hdlname: s idh
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:243.19-243.22
	wire<8> p_s_2e_idh;
	// \hdlname: s w_tile
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:247.19-247.25
	wire<7> p_s_2e_w__tile;
	// \hdlname: s w_act
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:248.19-248.24
	wire<1> p_s_2e_w__act;
	// \hdlname: s aw_cnt
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:249.19-249.25
	wire<16> p_s_2e_aw__cnt;
	// \hdlname: s b_cnt
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:249.27-249.32
	wire<16> p_s_2e_b__cnt;
	// \hdlname: s aw_accepted
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:249.34-249.45
	wire<16> p_s_2e_aw__accepted;
	// \hdlname: s wlast_accepted
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:249.47-249.61
	wire<16> p_s_2e_wlast__accepted;
	// \hdlname: s ir
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:261.20-261.22
	wire<32> p_s_2e_ir;
	// \hdlname: s iw
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:261.24-261.26
	wire<32> p_s_2e_iw;
	// \hdlname: s w_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:333.19-333.22
	wire<1> p_s_2e_w__h;
	// \hdlname: s w_addr
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:334.19-334.25
	wire<34> p_s_2e_w__addr;
	// \hdlname: s w_rem
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:335.19-335.24
	wire<12> p_s_2e_w__rem;
	// \hdlname: s w_off
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:336.19-336.24
	wire<11> p_s_2e_w__off;
	// \hdlname: s wbs
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:337.19-337.22
	wire<4> p_s_2e_wbs;
	// \hdlname: s wq_wp
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:341.19-341.24
	wire<3> p_s_2e_wq__wp;
	// \hdlname: s wq_rp
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:341.26-341.31
	wire<3> p_s_2e_wq__rp;
	// \hdlname: s wq_n
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:342.19-342.23
	wire<4> p_s_2e_wq__n;
	// \hdlname: s cl
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:344.19-344.21
	wire<8> p_s_2e_cl;
	// \hdlname: s coff
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:345.19-345.23
	wire<11> p_s_2e_coff;
	// \hdlname: s ch
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:346.19-346.21
	wire<1> p_s_2e_ch;
	// \hdlname: s ctl
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:346.23-346.26
	wire<1> p_s_2e_ctl;
	// \hdlname: s v1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:347.19-347.21
	wire<1> p_s_2e_v1;
	// \hdlname: s v2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:347.23-347.25
	wire<1> p_s_2e_v2;
	// \hdlname: s l1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:347.27-347.29
	wire<1> p_s_2e_l1;
	// \hdlname: s l2
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:347.31-347.33
	wire<1> p_s_2e_l2;
	// \hdlname: s wf_wp
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:350.19-350.24
	wire<3> p_s_2e_wf__wp;
	// \hdlname: s wf_rp
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:350.26-350.31
	wire<3> p_s_2e_wf__rp;
	// \hdlname: s wf_n
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:351.19-351.23
	wire<4> p_s_2e_wf__n;
	// \hdlname: s beats_left[0]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25
	wire<8> p_s_2e_beats__left_5b_0_5d_;
	// \hdlname: s beats_left[1]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25
	wire<8> p_s_2e_beats__left_5b_1_5d_;
	// \hdlname: s beats_left[2]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25
	wire<8> p_s_2e_beats__left_5b_2_5d_;
	// \hdlname: s beats_left[3]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25
	wire<8> p_s_2e_beats__left_5b_3_5d_;
	// \hdlname: s beats_left[4]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25
	wire<8> p_s_2e_beats__left_5b_4_5d_;
	// \hdlname: s beats_left[5]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25
	wire<8> p_s_2e_beats__left_5b_5_5d_;
	// \hdlname: s beats_left[6]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25
	wire<8> p_s_2e_beats__left_5b_6_5d_;
	// \hdlname: s beats_left[7]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25
	wire<8> p_s_2e_beats__left_5b_7_5d_;
	// \hdlname: s idoff[0]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24
	wire<11> p_s_2e_idoff_5b_0_5d_;
	// \hdlname: s idoff[1]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24
	wire<11> p_s_2e_idoff_5b_1_5d_;
	// \hdlname: s idoff[2]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24
	wire<11> p_s_2e_idoff_5b_2_5d_;
	// \hdlname: s idoff[3]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24
	wire<11> p_s_2e_idoff_5b_3_5d_;
	// \hdlname: s idoff[4]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24
	wire<11> p_s_2e_idoff_5b_4_5d_;
	// \hdlname: s idoff[5]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24
	wire<11> p_s_2e_idoff_5b_5_5d_;
	// \hdlname: s idoff[6]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24
	wire<11> p_s_2e_idoff_5b_6_5d_;
	// \hdlname: s idoff[7]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24
	wire<11> p_s_2e_idoff_5b_7_5d_;
	// \hdlname: s rneed[0]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:240.19-240.24
	wire<12> p_s_2e_rneed_5b_0_5d_;
	// \hdlname: s rneed[1]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:240.19-240.24
	wire<12> p_s_2e_rneed_5b_1_5d_;
	// \hdlname: s rgot[0]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:241.19-241.23
	wire<12> p_s_2e_rgot_5b_0_5d_;
	// \hdlname: s rgot[1]
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:241.19-241.23
	wire<12> p_s_2e_rgot_5b_1_5d_;
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:314.48-314.58
	wire<3> i_flatten_5c_s_2e__24_mem2reg__rd_24__5c_beats__left_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_314_24_992__ADDR;
	// \nosync: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:314.48-314.58
	wire<8> i_flatten_5c_s_2e__24_mem2reg__rd_24__5c_beats__left_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_314_24_992__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.9-198.39
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.9-198.39
	wire<34> i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.9-198.39
	wire<34> i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.42-198.92
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.42-198.92
	wire<12> i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.42-198.92
	wire<12> i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.9-199.39
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.9-199.39
	wire<34> i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.9-199.39
	wire<34> i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.42-199.92
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.42-199.92
	wire<12> i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.42-199.92
	wire<12> i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:200.9-200.40
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__ADDR;
	// \single_bit_vector: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:200.9-200.40
	wire<1> i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__DATA;
	// \single_bit_vector: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:200.9-200.40
	wire<1> i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.9-201.36
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.9-201.36
	wire<2> i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.9-201.36
	wire<2> i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.42-201.70
	wire<6> i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__ADDR;
	// \single_bit_vector: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.42-201.70
	wire<1> i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__DATA;
	// \single_bit_vector: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.42-201.70
	wire<1> i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386.17-386.83
	wire<3> i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386.17-386.83
	wire<21> i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386.17-386.83
	wire<21> i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404.27-404.51
	wire<3> i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404.27-404.51
	wire<257> i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404.27-404.51
	wire<257> i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__EN;
	// \hdlname: s rbuf col[3].u rd_pipe
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24
	wire<64> p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe;
	// \hdlname: s rbuf col[3].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18
	wire<64> p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN;
	// \hdlname: s rbuf col[2].u rd_pipe
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24
	wire<64> p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe;
	// \hdlname: s rbuf col[2].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18
	wire<64> p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN;
	// \hdlname: s rbuf col[1].u rd_pipe
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24
	wire<64> p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe;
	// \hdlname: s rbuf col[1].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18
	wire<64> p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN;
	// \hdlname: s rbuf col[0].u rd_pipe
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24
	wire<64> p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe;
	// \hdlname: s rbuf col[0].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18
	wire<64> p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN;
	// \hdlname: s wbuf col[3].u rd_pipe
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24
	wire<64> p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe;
	// \hdlname: s wbuf col[3].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18
	wire<64> p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN;
	// \hdlname: s wbuf col[2].u rd_pipe
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24
	wire<64> p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe;
	// \hdlname: s wbuf col[2].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18
	wire<64> p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN;
	// \hdlname: s wbuf col[1].u rd_pipe
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24
	wire<64> p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe;
	// \hdlname: s wbuf col[1].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18
	wire<64> p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN;
	// \hdlname: s wbuf col[0].u rd_pipe
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24
	wire<64> p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe;
	// \hdlname: s wbuf col[0].u q
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18
	wire<64> p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	wire<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:218.16-218.29
	wire<7> p_command__tiles;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:208.30-208.38
	/*output*/ value<32> p_n__warmup;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:207.30-207.39
	/*output*/ value<32> p_n__stall__w;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:206.30-206.39
	/*output*/ value<32> p_n__stall__r;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:205.30-205.38
	/*output*/ value<32> p_n__switch;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:204.30-204.36
	/*output*/ value<32> p_n__busy;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:203.30-203.40
	/*output*/ value<4> p_max__rd__out;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:202.30-202.33
	/*output*/ value<4> p_err;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:201.30-201.38
	/*output*/ value<256> p_obs__data;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:200.30-200.38
	/*output*/ value<11> p_obs__beat;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:199.30-199.38
	/*output*/ value<6> p_obs__tile;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:198.30-198.39
	/*output*/ value<1> p_obs__valid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:197.30-197.38
	/*output*/ value<1> p_m__bready;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:196.30-196.38
	/*input*/ value<1> p_m__bvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:195.30-195.37
	/*input*/ value<2> p_m__bresp;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:194.30-194.35
	/*input*/ value<3> p_m__bid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:193.30-193.38
	/*input*/ value<1> p_m__wready;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:192.30-192.38
	/*output*/ value<1> p_m__wvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:191.30-191.37
	/*output*/ value<1> p_m__wlast;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:190.31-190.38
	/*output*/ value<32> p_m__wstrb;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:189.30-189.37
	/*output*/ value<256> p_m__wdata;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:188.30-188.39
	/*input*/ value<1> p_m__awready;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:187.30-187.39
	/*output*/ value<1> p_m__awvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:186.30-186.39
	/*output*/ value<2> p_m__awburst;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:185.30-185.38
	/*output*/ value<3> p_m__awsize;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:184.30-184.37
	/*output*/ value<8> p_m__awlen;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:183.30-183.38
	/*output*/ value<34> p_m__awaddr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:182.30-182.36
	/*output*/ value<3> p_m__awid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:181.30-181.38
	/*output*/ value<1> p_m__rready;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:180.30-180.38
	/*input*/ value<1> p_m__rvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:179.30-179.37
	/*input*/ value<1> p_m__rlast;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:178.30-178.37
	/*input*/ value<2> p_m__rresp;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:177.30-177.37
	/*input*/ value<256> p_m__rdata;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:176.30-176.35
	/*input*/ value<3> p_m__rid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:175.30-175.39
	/*input*/ value<1> p_m__arready;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:174.30-174.39
	/*output*/ value<1> p_m__arvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:173.30-173.39
	/*output*/ value<2> p_m__arburst;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:172.30-172.38
	/*output*/ value<3> p_m__arsize;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:171.30-171.37
	/*output*/ value<8> p_m__arlen;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:170.30-170.38
	/*output*/ value<34> p_m__araddr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:169.30-169.36
	/*output*/ value<3> p_m__arid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:168.30-168.34
	/*output*/ value<1> p_done;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:167.30-167.37
	/*input*/ value<10> p_cfg__cpb;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:166.30-166.41
	/*input*/ value<7> p_cfg__max__len;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:165.30-165.37
	/*input*/ value<7> p_n__tiles;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:164.30-164.35
	/*input*/ value<1> p_start;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:163.30-163.40
	/*input*/ value<1> p_desc__fence;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:162.30-162.39
	/*input*/ value<2> p_desc__mode;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:161.30-161.43
	/*input*/ value<12> p_desc__wr__beats;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:160.30-160.42
	/*input*/ value<34> p_desc__wr__addr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:159.30-159.43
	/*input*/ value<12> p_desc__rd__beats;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:158.30-158.42
	/*input*/ value<34> p_desc__rd__addr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:157.30-157.38
	/*input*/ value<6> p_desc__idx;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:156.30-156.37
	/*input*/ value<1> p_desc__we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:155.30-155.33
	/*input*/ value<1> p_rst;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:154.30-154.33
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \hdlname: c c_idx
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:27.26-27.31
	/*outline*/ value<6> p_c_2e_c__idx;
	// \hdlname: c c_re
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:37.26-37.30
	/*outline*/ value<1> p_c_2e_c__re;
	// \hdlname: c c_ra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:38.26-38.30
	/*outline*/ value<12> p_c_2e_c__ra;
	// \hdlname: c th
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:67.12-67.14
	/*outline*/ value<1> p_c_2e_th;
	// \hdlname: c can
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68.12-68.15
	/*outline*/ value<1> p_c_2e_can;
	// \hdlname: c empty
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:70.12-70.17
	/*outline*/ value<1> p_c_2e_empty;
	// \hdlname: s flushed
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:111.30-111.37
	/*outline*/ value<1> p_s_2e_flushed;
	// \hdlname: s c_mode
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:114.30-114.36
	/*outline*/ value<2> p_s_2e_c__mode;
	// \hdlname: s c_rd_beats
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:115.30-115.40
	/*outline*/ value<12> p_s_2e_c__rd__beats;
	// \hdlname: s c_wr_beats
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:116.30-116.40
	/*outline*/ value<12> p_s_2e_c__wr__beats;
	// \hdlname: s rb_full
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:117.30-117.37
	/*outline*/ value<2> p_s_2e_rb__full;
	// \hdlname: s wb_free
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:118.30-118.37
	/*outline*/ value<2> p_s_2e_wb__free;
	// \hdlname: s m_wdata
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:151.30-151.37
	/*outline*/ value<256> p_s_2e_m__wdata;
	// \hdlname: s m_wlast
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:153.30-153.37
	/*outline*/ value<1> p_s_2e_m__wlast;
	// \hdlname: s m_wvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:154.30-154.38
	/*outline*/ value<1> p_s_2e_m__wvalid;
	// \hdlname: s err
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:161.30-161.33
	/*outline*/ value<4> p_s_2e_err;
	// \hdlname: s read_end
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:189.17-189.25
	/*outline*/ value<35> p_s_2e_read__end;
	// \hdlname: s write_end
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:190.17-190.26
	/*outline*/ value<35> p_s_2e_write__end;
	// \hdlname: s invalid_desc
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191.10-191.22
	/*outline*/ value<1> p_s_2e_invalid__desc;
	// \hdlname: s wb_re
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:213.19-213.24
	/*outline*/ value<1> p_s_2e_wb__re;
	// \hdlname: s wb_ra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:214.19-214.24
	/*outline*/ value<12> p_s_2e_wb__ra;
	// \hdlname: s cap
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:220.16-220.19
	/*outline*/ value<8> p_s_2e_cap;
	// \hdlname: s rti
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:251.19-251.22
	/*outline*/ value<6> p_s_2e_rti;
	// \hdlname: s rhn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:252.19-252.22
	/*outline*/ value<1> p_s_2e_rhn;
	// \hdlname: s r_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254.19-254.26
	/*outline*/ value<1> p_s_2e_r__start;
	// \hdlname: s fid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:258.19-258.22
	/*outline*/ value<3> p_s_2e_fid;
	// \hdlname: s fany
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:259.19-259.23
	/*outline*/ value<1> p_s_2e_fany;
	// \hdlname: s nbusy
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:260.19-260.24
	/*outline*/ value<4> p_s_2e_nbusy;
	// \hdlname: s r_issue
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268.10-268.17
	/*outline*/ value<1> p_s_2e_r__issue;
	// \hdlname: s valid_rid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:269.10-269.19
	/*outline*/ value<1> p_s_2e_valid__rid;
	// \hdlname: s rh
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:272.19-272.21
	/*outline*/ value<1> p_s_2e_rh;
	// \hdlname: s roff
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:273.19-273.23
	/*outline*/ value<11> p_s_2e_roff;
	// \hdlname: s wti
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:353.19-353.22
	/*outline*/ value<6> p_s_2e_wti;
	// \hdlname: s whn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:354.19-354.22
	/*outline*/ value<1> p_s_2e_whn;
	// \hdlname: s w_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355.19-355.26
	/*outline*/ value<1> p_s_2e_w__start;
	// \hdlname: s w_out
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:357.19-357.24
	/*outline*/ value<16> p_s_2e_w__out;
	// \hdlname: s w_issue
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358.19-358.26
	/*outline*/ value<1> p_s_2e_w__issue;
	// \hdlname: s wq_pop
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:359.19-359.25
	/*outline*/ value<1> p_s_2e_wq__pop;
	// \hdlname: s wf_pop
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:362.19-362.25
	/*outline*/ value<1> p_s_2e_wf__pop;
	// \hdlname: s wq_head
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:363.19-363.26
	/*outline*/ value<21> p_s_2e_wq__head;
	// \hdlname: s wf_head
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:427.17-427.24
	/*outline*/ value<257> p_s_2e_wf__head;
	// \hdlname: s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256$988.$result
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:221.24-221.24
	/*outline*/ value<8> p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result;
	// \hdlname: s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356$989.$result
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:221.24-221.24
	/*outline*/ value<8> p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_989_2e__24_result;
	// \hdlname: s rbuf col[3].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_wd;
	// \hdlname: s rbuf col[2].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_wd;
	// \hdlname: s rbuf col[1].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_wd;
	// \hdlname: s rbuf col[0].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_wd;
	// \hdlname: s rbuf rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:76.26-76.28
	/*outline*/ value<256> p_s_2e_rbuf_2e_rd;
	// \hdlname: s wbuf col[3].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_wd;
	// \hdlname: s wbuf col[2].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_wd;
	// \hdlname: s wbuf col[1].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_wd;
	// \hdlname: s wbuf col[0].u wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28
	/*outline*/ value<64> p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_wd;
	// \hdlname: s wbuf rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:76.26-76.28
	/*outline*/ value<256> p_s_2e_wbuf_2e_rd;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:219.10-219.16
	/*outline*/ value<1> p_launch;
	// \hdlname: s d_ra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:181.18-181.22
	memory<34> memory_p_s_2e_d__ra { 64u };
	// \hdlname: s d_rn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:182.18-182.22
	memory<12> memory_p_s_2e_d__rn { 64u };
	// \hdlname: s d_wa
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:183.18-183.22
	memory<34> memory_p_s_2e_d__wa { 64u };
	// \hdlname: s d_wn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:184.18-184.22
	memory<12> memory_p_s_2e_d__wn { 64u };
	// \hdlname: s d_md
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:185.18-185.22
	memory<2> memory_p_s_2e_d__md { 64u };
	// \hdlname: s d_fe
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:186.18-186.22
	memory<1> memory_p_s_2e_d__fe { 64u };
	// \hdlname: s d_bad
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:188.18-188.23
	memory<1> memory_p_s_2e_d__bad { 64u };
	// \hdlname: s wq
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:340.19-340.21
	memory<21> memory_p_s_2e_wq { 8u };
	// \hdlname: s wf
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:349.19-349.21
	memory<257> memory_p_s_2e_wf { 8u };
	// \hdlname: s rbuf col[3].u mem
	// \cascade_height: 1
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66
	memory<64> memory_p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s rbuf col[2].u mem
	// \cascade_height: 1
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66
	memory<64> memory_p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s rbuf col[1].u mem
	// \cascade_height: 1
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66
	memory<64> memory_p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s rbuf col[0].u mem
	// \cascade_height: 1
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66
	memory<64> memory_p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s wbuf col[3].u mem
	// \cascade_height: 1
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66
	memory<64> memory_p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s wbuf col[2].u mem
	// \cascade_height: 1
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66
	memory<64> memory_p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s wbuf col[1].u mem
	// \cascade_height: 1
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66
	memory<64> memory_p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_mem { 4096u };
	// \hdlname: s wbuf col[0].u mem
	// \cascade_height: 1
	// \ram_style: ultra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66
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
		if (p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e_x.commit(observer)) changed = true;
		if (p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e_j.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_x.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_j.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_w.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_m.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_v.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_g.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_ag.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_m1__.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_v1__.commit(observer)) changed = true;
		if (p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_w1__.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_763_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_763_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_764_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_764_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_765_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_765_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_766_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_766_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_767_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_767_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_768_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_768_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_769_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_769_2e_x.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_770_2e__24_result.commit(observer)) changed = true;
		if (p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_770_2e_x.commit(observer)) changed = true;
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
		if (p_s_2e_aw__accepted.commit(observer)) changed = true;
		if (p_s_2e_wlast__accepted.commit(observer)) changed = true;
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
		if (p_s_2e_beats__left_5b_0_5d_.commit(observer)) changed = true;
		if (p_s_2e_beats__left_5b_1_5d_.commit(observer)) changed = true;
		if (p_s_2e_beats__left_5b_2_5d_.commit(observer)) changed = true;
		if (p_s_2e_beats__left_5b_3_5d_.commit(observer)) changed = true;
		if (p_s_2e_beats__left_5b_4_5d_.commit(observer)) changed = true;
		if (p_s_2e_beats__left_5b_5_5d_.commit(observer)) changed = true;
		if (p_s_2e_beats__left_5b_6_5d_.commit(observer)) changed = true;
		if (p_s_2e_beats__left_5b_7_5d_.commit(observer)) changed = true;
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
		if (i_flatten_5c_s_2e__24_mem2reg__rd_24__5c_beats__left_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_314_24_992__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_mem2reg__rd_24__5c_beats__left_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_314_24_992__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__EN.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__EN.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe.commit(observer)) changed = true;
		if (p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe.commit(observer)) changed = true;
		if (p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.commit(observer)) changed = true;
		if (i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.commit(observer)) changed = true;
		if (p_command__tiles.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		if (memory_p_s_2e_d__ra.commit(observer)) changed = true;
		if (memory_p_s_2e_d__rn.commit(observer)) changed = true;
		if (memory_p_s_2e_d__wa.commit(observer)) changed = true;
		if (memory_p_s_2e_d__wn.commit(observer)) changed = true;
		if (memory_p_s_2e_d__md.commit(observer)) changed = true;
		if (memory_p_s_2e_d__fe.commit(observer)) changed = true;
		if (memory_p_s_2e_d__bad.commit(observer)) changed = true;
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
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:22.26-22.29
	value<1> p_c_2e_clk;
	// \hdlname: c rst
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:23.26-23.29
	value<1> p_c_2e_rst;
	// \hdlname: c start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:24.26-24.31
	value<1> p_c_2e_start;
	// \hdlname: c n_tiles
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:25.26-25.33
	value<7> p_c_2e_n__tiles;
	// \hdlname: c c_rd_beats
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:29.26-29.36
	value<12> p_c_2e_c__rd__beats;
	// \hdlname: c rb_full
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:31.26-31.33
	value<2> p_c_2e_rb__full;
	// \hdlname: c c_rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:39.26-39.30
	value<256> p_c_2e_c__rd;
	// \hdlname: c th
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:67.12-67.14
	value<1> p_c_2e_th;
	// \hdlname: c can
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68.12-68.15
	value<1> p_c_2e_can;
	// \hdlname: c empty
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:70.12-70.17
	value<1> p_c_2e_empty;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:71.20-71.47
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_71_24_logic__and_24_791__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:104.13-104.25
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:110.22-110.44
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_858__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:113.34-113.38
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_113_24_shiftx_24_862__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:129.21-129.28
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_129_24_ne_24_868__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:140.21-140.31
	value<1> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_140_24_ne_24_906__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94.31-94.36
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_963__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94.23-94.40
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_add_24_965__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95.31-95.37
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_sub_24_966__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94.31-94.36
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_975__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94.23-94.40
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_add_24_977__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95.31-95.37
	value<32> i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_sub_24_978__Y;
	value<1> i_flatten_5c_c_2e__24_procmux_24_2063__Y;
	value<12> i_flatten_5c_c_2e__24_procmux_24_2140__Y;
	value<1> i_flatten_5c_c_2e__24_procmux_24_2179__Y;
	value<7> i_flatten_5c_c_2e__24_procmux_24_2262__Y;
	value<1> i_flatten_5c_c_2e__24_procmux_24_2311__Y;
	// \hdlname: s clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:96.30-96.33
	value<1> p_s_2e_clk;
	// \hdlname: s rst
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:97.30-97.33
	value<1> p_s_2e_rst;
	// \hdlname: s desc_we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:99.30-99.37
	value<1> p_s_2e_desc__we;
	// \hdlname: s desc_idx
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:100.30-100.38
	value<6> p_s_2e_desc__idx;
	// \hdlname: s desc_rd_addr
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:101.30-101.42
	value<34> p_s_2e_desc__rd__addr;
	// \hdlname: s desc_rd_beats
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:102.30-102.43
	value<12> p_s_2e_desc__rd__beats;
	// \hdlname: s desc_wr_addr
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:103.30-103.42
	value<34> p_s_2e_desc__wr__addr;
	// \hdlname: s desc_wr_beats
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:104.30-104.43
	value<12> p_s_2e_desc__wr__beats;
	// \hdlname: s desc_mode
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:105.30-105.39
	value<2> p_s_2e_desc__mode;
	// \hdlname: s start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:107.30-107.35
	value<1> p_s_2e_start;
	// \hdlname: s n_tiles
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:108.30-108.37
	value<7> p_s_2e_n__tiles;
	// \hdlname: s c_idx
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:113.30-113.35
	value<6> p_s_2e_c__idx;
	// \hdlname: s c_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:119.30-119.37
	value<1> p_s_2e_c__start;
	// \hdlname: s c_start_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:120.30-120.39
	value<1> p_s_2e_c__start__h;
	// \hdlname: s c_done
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:121.30-121.36
	value<1> p_s_2e_c__done;
	// \hdlname: s c_done_h
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:122.30-122.38
	value<1> p_s_2e_c__done__h;
	// \hdlname: s m_rid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:137.30-137.35
	value<3> p_s_2e_m__rid;
	// \hdlname: s m_rvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:141.30-141.38
	value<1> p_s_2e_m__rvalid;
	// \hdlname: s m_wlast
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:153.30-153.37
	value<1> p_s_2e_m__wlast;
	// \hdlname: s m_wvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:154.30-154.38
	value<1> p_s_2e_m__wvalid;
	// \hdlname: s m_bid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:156.30-156.35
	value<3> p_s_2e_m__bid;
	// \hdlname: s m_bvalid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:158.30-158.38
	value<1> p_s_2e_m__bvalid;
	// \hdlname: s read_end
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:189.17-189.25
	value<35> p_s_2e_read__end;
	// \hdlname: s write_end
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:190.17-190.26
	value<35> p_s_2e_write__end;
	// \hdlname: s invalid_desc
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191.10-191.22
	value<1> p_s_2e_invalid__desc;
	// \hdlname: s wb_re
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:213.19-213.24
	value<1> p_s_2e_wb__re;
	// \hdlname: s cap
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:220.16-220.19
	value<8> p_s_2e_cap;
	// \hdlname: s rti
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:251.19-251.22
	value<6> p_s_2e_rti;
	// \hdlname: s rhn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:252.19-252.22
	value<1> p_s_2e_rhn;
	// \hdlname: s r_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254.19-254.26
	value<1> p_s_2e_r__start;
	// \hdlname: s rlen
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256.19-256.23
	value<8> p_s_2e_rlen;
	// \hdlname: s fid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:258.19-258.22
	value<3> p_s_2e_fid;
	// \hdlname: s nbusy
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:260.19-260.24
	value<4> p_s_2e_nbusy;
	// \hdlname: s r_issue
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268.10-268.17
	value<1> p_s_2e_r__issue;
	// \hdlname: s valid_rid
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:269.10-269.19
	value<1> p_s_2e_valid__rid;
	// \hdlname: s rh
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:272.19-272.21
	value<1> p_s_2e_rh;
	// \hdlname: s wti
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:353.19-353.22
	value<6> p_s_2e_wti;
	// \hdlname: s whn
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:354.19-354.22
	value<1> p_s_2e_whn;
	// \hdlname: s w_start
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355.19-355.26
	value<1> p_s_2e_w__start;
	// \hdlname: s wlen
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356.19-356.23
	value<8> p_s_2e_wlen;
	// \hdlname: s w_issue
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358.19-358.26
	value<1> p_s_2e_w__issue;
	// \hdlname: s wq_pop
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:359.19-359.25
	value<1> p_s_2e_wq__pop;
	// \hdlname: s wf_pop
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:362.19-362.25
	value<1> p_s_2e_wf__pop;
	// \hdlname: s wf_head
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:427.17-427.24
	value<257> p_s_2e_wf__head;
	// \hdlname: s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256$988.$result
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:221.24-221.24
	value<8> p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result;
	// \hdlname: s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356$989.$result
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:221.24-221.24
	value<8> p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_989_2e__24_result;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191.25-196.79
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_191_24_logic__or_24_1032__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:203.25-203.29
	value<2> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_203_24_memrd_24_1080_24__5c_d__md__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:204.25-204.29
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_204_24_memrd_24_1081_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:269.22-269.70
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_269_24_logic__and_24_1122__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1124__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1125__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1126__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1127__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1128__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1129__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1130__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1131__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:290.21-290.26
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_290_24_memrd_24_1139_24__5c_d__bad__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:291.54-291.58
	value<34> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_291_24_memrd_24_1140_24__5c_d__ra__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:291.74-291.78
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_291_24_memrd_24_1141_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:293.26-293.61
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_293_24_logic__and_24_1146__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303.21-303.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1153__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305.30-305.66
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1156__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303.21-303.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1161__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305.30-305.66
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1164__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303.21-303.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1169__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305.30-305.66
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1172__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303.21-303.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1177__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305.30-305.66
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1180__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303.21-303.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1185__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305.30-305.66
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1188__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303.21-303.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1193__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305.30-305.66
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1196__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303.21-303.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1201__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305.30-305.66
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1204__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303.21-303.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1209__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305.30-305.66
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1212__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:318.21-318.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_318_24_logic__and_24_1225__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:319.61-319.65
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_319_24_memrd_24_1226_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:318.21-318.41
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_318_24_logic__and_24_1237__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:319.61-319.65
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_319_24_memrd_24_1238_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:360.27-360.71
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_360_24_logic__and_24_1274__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:363.29-363.31
	value<21> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:372.17-372.39
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_372_24_logic__and_24_1290__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:379.21-379.25
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_memrd_24_1298_24__5c_d__wn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:379.21-379.35
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_ne_24_1299__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:380.58-380.62
	value<34> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_380_24_memrd_24_1300_24__5c_d__wa__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:380.78-380.82
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_380_24_memrd_24_1301_24__5c_d__wn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:382.26-382.61
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:408.21-408.88
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_408_24_logic__and_24_1337__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:421.43-421.47
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_421_24_memrd_24_1347_24__5c_d__wn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:421.43-421.47
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_421_24_memrd_24_1361_24__5c_d__wn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:427.27-427.29
	value<257> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_427_24_memrd_24_1369_24__5c_wf__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227.17-227.61
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1408__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228.17-228.61
	value<9> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1409__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:229.20-229.35
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_229_24_ternary_24_1411__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227.17-227.61
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1421__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228.17-228.61
	value<9> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1422__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:229.20-229.35
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_229_24_ternary_24_1424__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_2369__Y;
	value<257> i_flatten_5c_s_2e__24_procmux_24_2478__Y;
	value<257> i_flatten_5c_s_2e__24_procmux_24_2481__Y;
	value<3> i_flatten_5c_s_2e__24_procmux_24_2484__Y;
	value<21> i_flatten_5c_s_2e__24_procmux_24_2487__Y;
	value<21> i_flatten_5c_s_2e__24_procmux_24_2490__Y;
	value<3> i_flatten_5c_s_2e__24_procmux_24_2493__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_2567__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_2659__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_2686__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_2885__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_3073__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_3078__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_3183__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_3326__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_3329__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3332__Y;
	value<2> i_flatten_5c_s_2e__24_procmux_24_3335__Y;
	value<2> i_flatten_5c_s_2e__24_procmux_24_3338__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3341__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_3344__Y;
	value<1> i_flatten_5c_s_2e__24_procmux_24_3347__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3350__Y;
	value<12> i_flatten_5c_s_2e__24_procmux_24_3353__Y;
	value<12> i_flatten_5c_s_2e__24_procmux_24_3356__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3359__Y;
	value<34> i_flatten_5c_s_2e__24_procmux_24_3362__Y;
	value<34> i_flatten_5c_s_2e__24_procmux_24_3365__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3368__Y;
	value<12> i_flatten_5c_s_2e__24_procmux_24_3371__Y;
	value<12> i_flatten_5c_s_2e__24_procmux_24_3374__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3377__Y;
	value<34> i_flatten_5c_s_2e__24_procmux_24_3380__Y;
	value<34> i_flatten_5c_s_2e__24_procmux_24_3383__Y;
	value<6> i_flatten_5c_s_2e__24_procmux_24_3386__Y;
	// \hdlname: s rbuf col[3].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29
	value<1> p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_clk;
	// \hdlname: s rbuf col[3].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28
	value<1> p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2327__Y;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2330__Y;
	value<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2333__Y;
	// \hdlname: s rbuf col[2].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29
	value<1> p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_clk;
	// \hdlname: s rbuf col[2].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28
	value<1> p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2327__Y;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2330__Y;
	value<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2333__Y;
	// \hdlname: s rbuf col[1].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29
	value<1> p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_clk;
	// \hdlname: s rbuf col[1].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28
	value<1> p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2327__Y;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2330__Y;
	value<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2333__Y;
	// \hdlname: s rbuf col[0].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29
	value<1> p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_clk;
	// \hdlname: s rbuf col[0].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28
	value<1> p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2327__Y;
	value<64> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2330__Y;
	value<12> i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2333__Y;
	// \hdlname: s rbuf rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:76.26-76.28
	value<256> p_s_2e_rbuf_2e_rd;
	// \hdlname: s rbuf ra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:75.26-75.28
	value<12> p_s_2e_rbuf_2e_ra;
	// \hdlname: s rbuf re
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:74.26-74.28
	value<1> p_s_2e_rbuf_2e_re;
	// \hdlname: s rbuf wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:73.26-73.28
	value<256> p_s_2e_rbuf_2e_wd;
	// \hdlname: s rbuf wa
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:72.26-72.28
	value<12> p_s_2e_rbuf_2e_wa;
	// \hdlname: s rbuf we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:71.26-71.28
	value<1> p_s_2e_rbuf_2e_we;
	// \hdlname: s rbuf clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:70.26-70.29
	value<1> p_s_2e_rbuf_2e_clk;
	// \hdlname: s wbuf col[3].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29
	value<1> p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_clk;
	// \hdlname: s wbuf col[3].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28
	value<1> p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2327__Y;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2330__Y;
	value<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2333__Y;
	// \hdlname: s wbuf col[2].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29
	value<1> p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_clk;
	// \hdlname: s wbuf col[2].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28
	value<1> p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2327__Y;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2330__Y;
	value<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2333__Y;
	// \hdlname: s wbuf col[1].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29
	value<1> p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_clk;
	// \hdlname: s wbuf col[1].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28
	value<1> p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2327__Y;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2330__Y;
	value<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2333__Y;
	// \hdlname: s wbuf col[0].u clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29
	value<1> p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_clk;
	// \hdlname: s wbuf col[0].u we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28
	value<1> p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_we;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2327__Y;
	value<64> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2330__Y;
	value<12> i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2333__Y;
	// \hdlname: s wbuf rd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:76.26-76.28
	value<256> p_s_2e_wbuf_2e_rd;
	// \hdlname: s wbuf ra
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:75.26-75.28
	value<12> p_s_2e_wbuf_2e_ra;
	// \hdlname: s wbuf re
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:74.26-74.28
	value<1> p_s_2e_wbuf_2e_re;
	// \hdlname: s wbuf wd
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:73.26-73.28
	value<256> p_s_2e_wbuf_2e_wd;
	// \hdlname: s wbuf wa
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:72.26-72.28
	value<12> p_s_2e_wbuf_2e_wa;
	// \hdlname: s wbuf we
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:71.26-71.28
	value<1> p_s_2e_wbuf_2e_we;
	// \hdlname: s wbuf clk
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:70.26-70.29
	value<1> p_s_2e_wbuf_2e_clk;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:219.10-219.16
	value<1> p_launch;
	// connection
	p_s_2e_n__tiles = p_command__tiles.curr;
	// connection
	p_s_2e_m__rid = p_m__rid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1124
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1124__Y = logic_not<1>(p_s_2e_m__rid);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:220.22-220.48
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:220$add$1083
	p_s_2e_cap = add_uu<8>(value<1>{0u}.concat(p_cfg__max__len).val(), value<8>{0x1u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1125
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1125__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x1u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228.17-228.61
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228$sub$1422
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1422__Y = sub_uu<9>(value<9>{0x80u}, value<2>{0u}.concat(p_s_2e_w__addr.curr.slice<11,5>()).val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227$ternary$1421 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227$gt$1420
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1421__Y = (gt_uu<1>(p_s_2e_w__rem.curr, value<4>{0u}.concat(p_s_2e_cap).val()) ? p_s_2e_cap : p_s_2e_w__rem.curr.slice<7,0>().val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1126
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1126__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x2u});
	// connection
	p_s_2e_whn = p_s_2e_w__tile.curr.slice<0>().val();
	// connection
	p_s_2e_rbuf_2e_rd.slice<255,192>() = p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<191,128>() = p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<127,64>() = p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<63,0>() = p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe.curr;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:229$ternary$1424 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:229$gt$1423
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_229_24_ternary_24_1424__Y = (gt_uu<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1421__Y, i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1422__Y.slice<7,0>().val()) ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1422__Y.slice<7,0>().val() : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1421__Y);
	// connection
	p_s_2e_desc__wr__beats = p_desc__wr__beats;
	// connection
	p_s_2e_desc__rd__beats = p_desc__rd__beats;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1127
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1127__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x3u});
	// connection
	p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_989_2e__24_result = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_229_24_ternary_24_1424__Y;
	// connection
	p_s_2e_desc__wr__addr = p_desc__wr__addr;
	// connection
	p_s_2e_desc__rd__addr = p_desc__rd__addr;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$logic_and$1266 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$lt$1265 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:357$sub$1258 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$logic_and$1264 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$ne$1263 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$logic_and$1262 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$ne$1261 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$logic_and$1260 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$logic_not$1259
	p_s_2e_w__issue = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_w__act.curr, logic_not<1>(p_s_2e_m__awvalid.curr)), reduce_bool<1>(p_s_2e_w__rem.curr)), ne_uu<1>(p_s_2e_wq__n.curr, value<4>{0x8u})), lt_uu<1>(sub_uu<16>(p_s_2e_aw__cnt.curr, p_s_2e_b__cnt.curr), value<32>{0x20u}));
	// connection
	p_s_2e_wlen = p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_989_2e__24_result;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1128
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1128__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x4u});
	// connection
	p_c_2e_c__rd = p_s_2e_rbuf_2e_rd;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:382$logic_and$1305 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:382$eq$1304 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:382$logic_and$1303 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:382$logic_not$1302
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y = logic_and<1>(logic_and<1>(p_s_2e_w__act.curr, logic_not<1>(p_s_2e_m__awvalid.curr)), logic_not<1>(p_s_2e_w__rem.curr));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:190.29-190.91
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:190$add$1005
	p_s_2e_write__end = add_uu<35>(value<1>{0u}.concat(p_s_2e_desc__wr__addr).val(), value<18>{0u}.concat(p_s_2e_desc__wr__beats).concat(value<5>{0u}).val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:189.28-189.90
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:189$add$1003
	p_s_2e_read__end = add_uu<35>(value<1>{0u}.concat(p_s_2e_desc__rd__addr).val(), value<18>{0u}.concat(p_s_2e_desc__rd__beats).concat(value<5>{0u}).val());
	// connection
	p_s_2e_c__idx = p_c_2e_t.curr.slice<5,0>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94.31-94.36
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$sub$963
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_963__Y = sub_uu<32>(p_c_2e_c__rd.slice<127,96>().val(), p_c_2e_c__rd.slice<63,32>().val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94.31-94.36
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$sub$975
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_975__Y = sub_uu<32>(p_c_2e_c__rd.slice<255,224>().val(), p_c_2e_c__rd.slice<191,160>().val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$logic_and$1257 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$eq$1256 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$shiftx$1255 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$add$1254 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$logic_and$1253 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$lt$1252 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$logic_and$1251 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$logic_not$1250
	p_s_2e_w__start = logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, logic_not<1>(p_s_2e_w__act.curr)), lt_uu<1>(p_s_2e_w__tile.curr, p_s_2e_n__tiles)), eq_uu<1>(shiftx_us<2>(p_s_2e_wbs.curr, add_uu<32>(value<30>{0u}.concat(p_s_2e_whn).concat(value<1>{0u}).val(), value<32>{0u})), value<2>{0x2u}));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1129
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1129__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x5u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:204.25-204.29
	// memory \s.d_rn read port 3
	auto tmp_0 = memory_index(p_s_2e_c__idx, 0, 64);
	CXXRTL_ASSERT(tmp_0.valid && "out of bounds read");
	if(tmp_0.valid) {
		value<12> tmp_1 = memory_p_s_2e_d__rn[tmp_0.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_204_24_memrd_24_1081_24__5c_d__rn__DATA = tmp_1;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_204_24_memrd_24_1081_24__5c_d__rn__DATA = value<12> {};
	}
	// cells $hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:248$logic_and$688 $hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:248$eq$687 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1398 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:435$logic_not$1397 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1396 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:435$logic_not$1395 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1394 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:435$eq$1393 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1392 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:435$logic_not$1391 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1390 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:435$logic_not$1389 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1388 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:434$eq$1387 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1386 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:434$eq$1385 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1384 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:434$eq$1383 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1382 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:434$eq$1381 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1380 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_not$1379 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1378 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$eq$1377 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1376 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_not$1375 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1374 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$eq$1373
	p_done = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, eq_uu<1>(p_s_2e_r__tile.curr, p_s_2e_n__tiles)), logic_not<1>(p_s_2e_r__act.curr)), eq_uu<1>(p_s_2e_w__tile.curr, p_s_2e_n__tiles)), logic_not<1>(p_s_2e_w__act.curr)), eq_uu<1>(p_s_2e_aw__cnt.curr, p_s_2e_b__cnt.curr)), logic_not<1>(p_s_2e_wq__n.curr)), logic_not<1>(p_s_2e_cl.curr)), logic_not<1>(p_s_2e_wf__n.curr)), logic_not<1>(p_s_2e_v1.curr)), logic_not<1>(p_s_2e_v2.curr)), logic_not<1>(p_s_2e_idbusy.curr)), logic_not<1>(p_s_2e_m__arvalid.curr)), logic_not<1>(p_s_2e_m__awvalid.curr)), eq_uu<1>(p_c_2e_tiles__done.curr, p_command__tiles.curr));
	// connection
	p_s_2e_rst = p_rst;
	// connection
	p_c_2e_n__tiles = p_command__tiles.curr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94.23-94.40
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$add$965
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_add_24_965__Y = add_uu<32>(p_c_2e_c__rd.slice<63,32>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_963__Y.slice<31>().val().repeat<3>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_963__Y.slice<31,3>()).val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94.23-94.40
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$add$977
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_add_24_977__Y = add_uu<32>(p_c_2e_c__rd.slice<191,160>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_975__Y.slice<31>().val().repeat<3>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_sub_24_975__Y.slice<31,3>()).val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1130
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1130__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x6u});
	// connection
	p_s_2e_rhn = p_s_2e_r__tile.curr.slice<0>().val();
	// connection
	p_s_2e_m__rvalid = p_m__rvalid;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:330$eq$1248 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:330$eq$1249
	p_c_2e_rb__full = eq_uu<1>(p_s_2e_rbs.curr.slice<3,2>().val(), value<2>{0x2u}).concat(eq_uu<1>(p_s_2e_rbs.curr.slice<1,0>().val(), value<2>{0x2u})).val();
	// connection
	p_c_2e_th = p_c_2e_t.curr.slice<0>().val();
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$sub$966 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:93$ternary$962 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:93$sub$961
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_sub_24_966__Y = sub_uu<32>((p_c_2e_c__rd.slice<127>().val() ? sub_uu<32>(value<32>{0u}, p_c_2e_c__rd.slice<127,96>().val()) : p_c_2e_c__rd.slice<127,96>().val()), p_c_2e_c__rd.slice<95,64>().val());
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$sub$978 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:93$ternary$974 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:93$sub$973
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_sub_24_978__Y = sub_uu<32>((p_c_2e_c__rd.slice<255>().val() ? sub_uu<32>(value<32>{0u}, p_c_2e_c__rd.slice<255,224>().val()) : p_c_2e_c__rd.slice<255,224>().val()), p_c_2e_c__rd.slice<223,192>().val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:360$logic_and$1274 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:360$lt$1273 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:360$add$1272 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:360$add$1271 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:360$ne$1270
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_360_24_logic__and_24_1274__Y = logic_and<1>(reduce_bool<1>(p_s_2e_cl.curr), lt_uu<1>(add_uu<5>(add_uu<5>(value<1>{0u}.concat(p_s_2e_wf__n.curr).val(), p_s_2e_v1.curr), p_s_2e_v2.curr), value<5>{0x8u}));
	// connection
	p_c_2e_c__rd__beats = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_204_24_memrd_24_1081_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:140.21-140.31
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:140$ne$906
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_140_24_ne_24_906__Y = reduce_bool<1>(p_c_2e_m2.curr);
	// cells $hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:219$logic_and$685 $hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:219$logic_or$684 $hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:219$logic_not$683
	p_launch = logic_and<1>(p_start, logic_or<1>(logic_not<1>(p_s_2e_run.curr), p_done));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1131
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1131__Y = eq_uu<1>(p_s_2e_m__rid, value<3>{0x7u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228.17-228.61
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228$sub$1409
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1409__Y = sub_uu<9>(value<9>{0x80u}, value<2>{0u}.concat(p_s_2e_r__addr.curr.slice<11,5>()).val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227$ternary$1408 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227$gt$1407
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1408__Y = (gt_uu<1>(p_s_2e_r__rem.curr, value<4>{0u}.concat(p_s_2e_cap).val()) ? p_s_2e_cap : p_s_2e_r__rem.curr.slice<7,0>().val());
	// connection
	p_s_2e_wb__re = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_360_24_logic__and_24_1274__Y;
	// connection
	p_c_2e_rst = p_rst;
	// connection
	p_c_2e_start = p_launch;
	// connection
	p_s_2e_desc__mode = p_desc__mode;
	// connection
	p_s_2e_m__bid = p_m__bid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:104.13-104.25
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:104$logic_or$823
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y = logic_or<1>(p_c_2e_rst, p_c_2e_start);
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:71$logic_and$791 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:71$lt$790 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:71$logic_and$789 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:71$eq$788
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_71_24_logic__and_24_791__Y = logic_and<1>(logic_and<1>(p_c_2e_act.curr, logic_not<1>(p_c_2e_cc.curr)), lt_uu<1>(p_c_2e_k.curr, p_c_2e_n.curr));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:269$logic_and$1122 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:269$logic_not$1121 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:269$logic_and$1120 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:269$eq$1119 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:269$shiftx$1118
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_269_24_logic__and_24_1122__Y = logic_and<1>(shiftx_uu<1>(p_s_2e_idbusy.curr, p_s_2e_m__rid), logic_not<1>(logic_and<1>(p_s_2e_m__arvalid.curr, eq_uu<1>(p_s_2e_m__arid.curr, p_s_2e_m__rid))));
	// connection
	p_s_2e_c__done__h = p_c_2e_c__done__h.curr;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:229$ternary$1411 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:229$gt$1410
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_229_24_ternary_24_1411__Y = (gt_uu<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1408__Y, i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1409__Y.slice<7,0>().val()) ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1409__Y.slice<7,0>().val() : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1408__Y);
	// connection
	p_s_2e_start = p_launch;
	// connection
	p_s_2e_rti = p_s_2e_r__tile.curr.slice<5,0>().val();
	// connection
	p_s_2e_wti = p_s_2e_w__tile.curr.slice<5,0>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:70.21-70.36
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:70$eq$787
	p_c_2e_empty = logic_not<1>(p_c_2e_c__rd__beats);
	// connection
	p_s_2e_wbuf_2e_rd.slice<255,192>() = p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<191,128>() = p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<127,64>() = p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<63,0>() = p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_valid__rid = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_269_24_logic__and_24_1122__Y;
	// cells $flatten\s.$procmux$3233 $flatten\s.$procmux$3239 $flatten\s.$procmux$3245 $flatten\s.$procmux$3251 $flatten\s.$procmux$3257 $flatten\s.$procmux$3263 $flatten\s.$procmux$3269 $flatten\s.$procmux$3275
	p_s_2e_rh = (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1131__Y ? p_s_2e_idh.curr.slice<7>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1130__Y ? p_s_2e_idh.curr.slice<6>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1129__Y ? p_s_2e_idh.curr.slice<5>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1128__Y ? p_s_2e_idh.curr.slice<4>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1127__Y ? p_s_2e_idh.curr.slice<3>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1126__Y ? p_s_2e_idh.curr.slice<2>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1125__Y ? p_s_2e_idh.curr.slice<1>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1124__Y ? p_s_2e_idh.curr.slice<0>().val() : value<1>{0u}))))))));
	// connection
	p_s_2e_c__done = p_c_2e_c__done.curr;
	// connection
	p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_229_24_ternary_24_1411__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:290.21-290.26
	// memory \s.d_bad read port 0
	auto tmp_2 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_2.valid && "out of bounds read");
	if(tmp_2.valid) {
		value<1> tmp_3 = memory_p_s_2e_d__bad[tmp_2.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_290_24_memrd_24_1139_24__5c_d__bad__DATA = tmp_3;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_290_24_memrd_24_1139_24__5c_d__bad__DATA = value<1> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:421.43-421.47
	// memory \s.d_wn read port 1
	auto tmp_4 = memory_index(p_s_2e_wti, 0, 64);
	CXXRTL_ASSERT(tmp_4.valid && "out of bounds read");
	if(tmp_4.valid) {
		value<12> tmp_5 = memory_p_s_2e_d__wn[tmp_4.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_421_24_memrd_24_1347_24__5c_d__wn__DATA = tmp_5;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_421_24_memrd_24_1347_24__5c_d__wn__DATA = value<12> {};
	}
	// connection
	p_s_2e_c__start__h = p_c_2e_c__start__h.curr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:421.43-421.47
	// memory \s.d_wn read port 0
	auto tmp_6 = memory_index(p_s_2e_wti, 0, 64);
	CXXRTL_ASSERT(tmp_6.valid && "out of bounds read");
	if(tmp_6.valid) {
		value<12> tmp_7 = memory_p_s_2e_d__wn[tmp_6.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_421_24_memrd_24_1361_24__5c_d__wn__DATA = tmp_7;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_421_24_memrd_24_1361_24__5c_d__wn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:427.27-427.29
	// memory \s.wf read port 0
	auto tmp_8 = memory_index(p_s_2e_wf__rp.curr, 0, 8);
	CXXRTL_ASSERT(tmp_8.valid && "out of bounds read");
	if(tmp_8.valid) {
		value<257> tmp_9 = memory_p_s_2e_wf[tmp_8.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_427_24_memrd_24_1369_24__5c_wf__DATA = tmp_9;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_427_24_memrd_24_1369_24__5c_wf__DATA = value<257> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:428.24-428.33
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:428$ne$1370
	p_s_2e_m__wvalid = reduce_bool<1>(p_s_2e_wf__n.curr);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:372.17-372.39
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:372$logic_and$1290
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_372_24_logic__and_24_1290__Y = logic_and<1>(p_s_2e_m__awvalid.curr, p_m__awready);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:203.25-203.29
	// memory \s.d_md read port 0
	auto tmp_10 = memory_index(p_s_2e_c__idx, 0, 64);
	CXXRTL_ASSERT(tmp_10.valid && "out of bounds read");
	if(tmp_10.valid) {
		value<2> tmp_11 = memory_p_s_2e_d__md[tmp_10.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_203_24_memrd_24_1080_24__5c_d__md__DATA = tmp_11;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_203_24_memrd_24_1080_24__5c_d__md__DATA = value<2> {};
	}
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_and$786 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_or$785 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_and$784 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_not$783 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_and$782 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_not$781 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_not$780 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$ne$779 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_and$778 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$shiftx$777 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:431$eq$1371 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:431$eq$1372 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_and$776 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$shiftx$775 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_and$774 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$lt$773 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_and$772 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_not$771
	p_c_2e_can = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_c_2e_running.curr, logic_not<1>(p_c_2e_act.curr)), lt_uu<1>(p_c_2e_t.curr, p_c_2e_n__tiles)), shiftx_uu<1>(p_c_2e_rb__full, p_c_2e_th)), shiftx_uu<1>(logic_not<1>(p_s_2e_wbs.curr.slice<3,2>().val()).concat(logic_not<1>(p_s_2e_wbs.curr.slice<1,0>().val())).val(), p_c_2e_th)), logic_or<1>(reduce_bool<1>(p_c_2e_c__rd__beats), logic_and<1>(logic_and<1>(logic_not<1>(p_c_2e_p1.curr), logic_not<1>(p_c_2e_p2.curr)), logic_not<1>(p_c_2e_c__done.curr))));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:113.34-113.38
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:113$shiftx$862
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_113_24_shiftx_24_862__Y = shiftx_uu<1>(p_c_2e_rb__full, p_c_2e_th);
	// cells $flatten\s.$procmux$3278 $flatten\s.$procmux$3284 $flatten\s.$procmux$3290 $flatten\s.$procmux$3296 $flatten\s.$procmux$3302 $flatten\s.$procmux$3308 $flatten\s.$procmux$3314 $flatten\s.$procmux$3320
	p_s_2e_fid = (p_s_2e_idbusy.curr.slice<0>().val() ? (p_s_2e_idbusy.curr.slice<1>().val() ? (p_s_2e_idbusy.curr.slice<2>().val() ? (p_s_2e_idbusy.curr.slice<3>().val() ? (p_s_2e_idbusy.curr.slice<4>().val() ? (p_s_2e_idbusy.curr.slice<5>().val() ? (p_s_2e_idbusy.curr.slice<6>().val() ? (p_s_2e_idbusy.curr.slice<7>().val() ? value<3>{0u} : value<3>{0x7u}) : value<3>{0x6u}) : value<3>{0x5u}) : value<3>{0x4u}) : value<3>{0x3u}) : value<3>{0x2u}) : value<3>{0x1u}) : value<3>{0u});
	// connection
	p_s_2e_rlen = p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268$logic_and$1117 $flatten\s.$procmux$3281 $flatten\s.$procmux$3287 $flatten\s.$procmux$3293 $flatten\s.$procmux$3299 $flatten\s.$procmux$3305 $flatten\s.$procmux$3311 $flatten\s.$procmux$3317 $flatten\s.$procmux$3323 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268$logic_and$1116 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268$ne$1115 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268$logic_and$1114 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268$logic_not$1113
	p_s_2e_r__issue = logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_r__act.curr, logic_not<1>(p_s_2e_m__arvalid.curr)), reduce_bool<1>(p_s_2e_r__rem.curr)), (p_s_2e_idbusy.curr.slice<0>().val() ? (p_s_2e_idbusy.curr.slice<1>().val() ? (p_s_2e_idbusy.curr.slice<2>().val() ? (p_s_2e_idbusy.curr.slice<3>().val() ? (p_s_2e_idbusy.curr.slice<4>().val() ? (p_s_2e_idbusy.curr.slice<5>().val() ? (p_s_2e_idbusy.curr.slice<6>().val() ? (p_s_2e_idbusy.curr.slice<7>().val() ? value<1>{0u} : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:286.17-286.22|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:286.13-286.100
	// cell $flatten\s.$procmux$3073
	i_flatten_5c_s_2e__24_procmux_24_3073__Y = (p_s_2e_start ? value<1>{0u} : p_s_2e_err__r.curr.slice<1>().val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$logic_and$1091 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$eq$1090 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$shiftx$1089 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$add$1088 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$logic_and$1087 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$lt$1086 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$logic_and$1085 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$logic_not$1084
	p_s_2e_r__start = logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, logic_not<1>(p_s_2e_r__act.curr)), lt_uu<1>(p_s_2e_r__tile.curr, p_s_2e_n__tiles)), logic_not<1>(shiftx_us<2>(p_s_2e_rbs.curr, add_uu<32>(value<30>{0u}.concat(p_s_2e_rhn).concat(value<1>{0u}).val(), value<32>{0u}))));
	// connection
	p_s_2e_c__start = p_c_2e_c__start.curr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:379.21-379.25
	// memory \s.d_wn read port 3
	auto tmp_12 = memory_index(p_s_2e_wti, 0, 64);
	CXXRTL_ASSERT(tmp_12.valid && "out of bounds read");
	if(tmp_12.valid) {
		value<12> tmp_13 = memory_p_s_2e_d__wn[tmp_12.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_memrd_24_1298_24__5c_d__wn__DATA = tmp_13;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_memrd_24_1298_24__5c_d__wn__DATA = value<12> {};
	}
	// connection
	p_s_2e_wf__head = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_427_24_memrd_24_1369_24__5c_wf__DATA;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:408$logic_and$1337 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:408$ne$1336 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:408$logic_and$1335 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:408$ne$1334 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:408$eq$1333
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_408_24_logic__and_24_1337__Y = logic_and<1>(logic_and<1>(logic_not<1>(p_s_2e_m__bid), ne_uu<1>(p_s_2e_b__cnt.curr, p_s_2e_aw__accepted.curr)), ne_uu<1>(p_s_2e_b__cnt.curr, p_s_2e_wlast__accepted.curr));
	// connection
	p_s_2e_wbuf_2e_we = p_c_2e_c__we.curr;
	// connection
	p_s_2e_rbuf_2e_we = p_s_2e_rw__we.curr;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191$logic_or$1032 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:196$logic_and$1031 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:196$ne$1030 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:196$ne$1029 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191$logic_or$1028 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:195$logic_and$1027 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:195$ne$1026 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:195$eq$1025 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191$logic_or$1024 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:195$eq$1023 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191$logic_or$1022 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:194$gt$1021 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191$logic_or$1020 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:194$gt$1019 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191$logic_or$1018 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:193$logic_and$1017 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:193$reduce_or$1016 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:193$ne$1015 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191$logic_or$1014 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:192$logic_and$1013 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:192$reduce_or$1012 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:192$ne$1011 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191$logic_or$1010 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:192$logic_and$1009 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:192$reduce_or$1008 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191$logic_and$1007 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191$reduce_or$1006
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_191_24_logic__or_24_1032__Y = logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_and<1>(p_s_2e_read__end.slice<34>().val(), reduce_or<1>(p_s_2e_read__end.slice<33,0>().val())), logic_and<1>(p_s_2e_write__end.slice<34>().val(), reduce_or<1>(p_s_2e_write__end.slice<33,0>().val()))), logic_and<1>(reduce_bool<1>(p_s_2e_desc__rd__beats), reduce_or<1>(p_s_2e_desc__rd__addr.slice<4,0>().val()))), logic_and<1>(reduce_bool<1>(p_s_2e_desc__wr__beats), reduce_or<1>(p_s_2e_desc__wr__addr.slice<4,0>().val()))), gt_uu<1>(p_s_2e_desc__rd__beats, value<32>{0x800u})), gt_uu<1>(p_s_2e_desc__wr__beats, value<32>{0x800u})), eq_uu<1>(p_s_2e_desc__mode, value<2>{0x3u})), logic_and<1>(logic_not<1>(p_s_2e_desc__mode), reduce_bool<1>(p_s_2e_desc__wr__beats))), logic_and<1>(reduce_bool<1>(p_s_2e_desc__mode), ne_uu<1>(p_s_2e_desc__wr__beats, p_s_2e_desc__rd__beats)));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1212 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$eq$1211 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1210
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1212__Y = logic_and<1>(logic_and<1>(p_s_2e_m__rvalid, p_s_2e_valid__rid), eq_uu<1>(p_s_2e_m__rid, value<3>{0x7u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1204 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$eq$1203 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1202
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1204__Y = logic_and<1>(logic_and<1>(p_s_2e_m__rvalid, p_s_2e_valid__rid), eq_uu<1>(p_s_2e_m__rid, value<3>{0x6u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1196 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$eq$1195 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1194
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1196__Y = logic_and<1>(logic_and<1>(p_s_2e_m__rvalid, p_s_2e_valid__rid), eq_uu<1>(p_s_2e_m__rid, value<3>{0x5u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1188 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$eq$1187 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1186
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1188__Y = logic_and<1>(logic_and<1>(p_s_2e_m__rvalid, p_s_2e_valid__rid), eq_uu<1>(p_s_2e_m__rid, value<3>{0x4u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1180 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$eq$1179 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1178
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1180__Y = logic_and<1>(logic_and<1>(p_s_2e_m__rvalid, p_s_2e_valid__rid), eq_uu<1>(p_s_2e_m__rid, value<3>{0x3u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1172 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$eq$1171 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1170
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1172__Y = logic_and<1>(logic_and<1>(p_s_2e_m__rvalid, p_s_2e_valid__rid), eq_uu<1>(p_s_2e_m__rid, value<3>{0x2u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1164 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$eq$1163 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1162
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1164__Y = logic_and<1>(logic_and<1>(p_s_2e_m__rvalid, p_s_2e_valid__rid), eq_uu<1>(p_s_2e_m__rid, value<3>{0x1u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1156 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$eq$1155 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:305$logic_and$1154
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1156__Y = logic_and<1>(logic_and<1>(p_s_2e_m__rvalid, p_s_2e_valid__rid), logic_not<1>(p_s_2e_m__rid));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:293$logic_and$1146 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:293$eq$1145 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:293$logic_and$1144 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:293$logic_not$1143
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_293_24_logic__and_24_1146__Y = logic_and<1>(logic_and<1>(p_s_2e_r__act.curr, logic_not<1>(p_s_2e_m__arvalid.curr)), logic_not<1>(p_s_2e_r__rem.curr));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1112 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1111 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1110 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1109 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1108 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1107 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1106 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1105
	p_s_2e_nbusy = add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(value<4>{0u}, p_s_2e_idbusy.curr.slice<0>().val()), p_s_2e_idbusy.curr.slice<1>().val()), p_s_2e_idbusy.curr.slice<2>().val()), p_s_2e_idbusy.curr.slice<3>().val()), p_s_2e_idbusy.curr.slice<4>().val()), p_s_2e_idbusy.curr.slice<5>().val()), p_s_2e_idbusy.curr.slice<6>().val()), p_s_2e_idbusy.curr.slice<7>().val());
	// cells $flatten\s.$procmux$3183 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:288$logic_and$1138
	i_flatten_5c_s_2e__24_procmux_24_3183__Y = (logic_and<1>(p_s_2e_m__arvalid.curr, p_m__arready) ? value<1>{0u} : p_s_2e_m__arvalid.curr);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:379.21-379.35
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:379$ne$1299
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_ne_24_1299__Y = reduce_bool<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_memrd_24_1298_24__5c_d__wn__DATA);
	// connection
	p_s_2e_m__wlast = p_s_2e_wf__head.slice<256>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:362.28-362.48
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:362$logic_and$1275
	p_s_2e_wf__pop = logic_and<1>(p_s_2e_m__wvalid, p_m__wready);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:371.17-371.22|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:371.13-371.96
	// cell $flatten\s.$procmux$2567
	i_flatten_5c_s_2e__24_procmux_24_2567__Y = (p_s_2e_start ? value<1>{0u} : p_s_2e_err__w.curr.slice<1>().val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:372.17-372.39|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:372.13-375.16
	// cell $flatten\s.$procmux$2686
	i_flatten_5c_s_2e__24_procmux_24_2686__Y = (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_372_24_logic__and_24_1290__Y ? value<1>{0u} : p_s_2e_m__awvalid.curr);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:129.21-129.28
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:129$ne$868
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_129_24_ne_24_868__Y = reduce_bool<1>(p_c_2e_cc.curr);
	// cells $flatten\c.$procmux$2179 $flatten\c.$procmux$2177
	i_flatten_5c_c_2e__24_procmux_24_2179__Y = (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_act.curr : value<1>{0x1u}) : p_c_2e_act.curr);
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:110$logic_and$858 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:110$lt$857
	i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_858__Y = logic_and<1>(p_c_2e_running.curr, lt_uu<1>(p_c_2e_t.curr, p_c_2e_n__tiles));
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
	p_s_2e_invalid__desc = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_191_24_logic__or_24_1032__Y;
	// connection
	p_s_2e_wbuf_2e_ra = p_s_2e_ch.curr.concat(p_s_2e_coff.curr).val();
	// connection
	p_s_2e_wbuf_2e_re = p_s_2e_wb__re;
	// connection
	p_s_2e_rbuf_2e_ra = p_c_2e_h.curr.concat(p_c_2e_k.curr.slice<10,0>()).val();
	// connection
	p_s_2e_rbuf_2e_re = i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_71_24_logic__and_24_791__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:318.21-318.41
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:318$logic_and$1237
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_318_24_logic__and_24_1237__Y = logic_and<1>(p_s_2e_r__start, p_s_2e_rhn);
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:318$logic_and$1225 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:318$eq$1224
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_318_24_logic__and_24_1225__Y = logic_and<1>(p_s_2e_r__start, not_u<1>(p_s_2e_rhn));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$logic_and$1209 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$eq$1208
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1209__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x7u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$logic_and$1201 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$eq$1200
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1201__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x6u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$logic_and$1193 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$eq$1192
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1193__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x5u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$logic_and$1185 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$eq$1184
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1185__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x4u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$logic_and$1177 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$eq$1176
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1177__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x3u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$logic_and$1169 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$eq$1168
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1169__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x2u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$logic_and$1161 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$eq$1160
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1161__Y = logic_and<1>(p_s_2e_r__issue, eq_uu<1>(p_s_2e_fid, value<3>{0x1u}));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$logic_and$1153 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:303$eq$1152
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1153__Y = logic_and<1>(p_s_2e_r__issue, logic_not<1>(p_s_2e_fid));
	// cells $flatten\s.$procmux$3078 $flatten\s.$procmux$3076
	i_flatten_5c_s_2e__24_procmux_24_3078__Y = (p_s_2e_r__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_290_24_memrd_24_1139_24__5c_d__bad__DATA ? value<1>{0x1u} : i_flatten_5c_s_2e__24_procmux_24_3073__Y) : i_flatten_5c_s_2e__24_procmux_24_3073__Y);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:286.17-286.22|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:286.13-286.100
	// cell $flatten\s.$procmux$2885
	i_flatten_5c_s_2e__24_procmux_24_2885__Y = (p_s_2e_start ? value<1>{0u} : p_s_2e_err__r.curr.slice<0>().val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:359$logic_and$1269 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:359$ne$1268 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:359$eq$1267
	p_s_2e_wq__pop = logic_and<1>(logic_not<1>(p_s_2e_cl.curr), reduce_bool<1>(p_s_2e_wq__n.curr));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:380.78-380.82
	// memory \s.d_wn read port 2
	auto tmp_14 = memory_index(p_s_2e_wti, 0, 64);
	CXXRTL_ASSERT(tmp_14.valid && "out of bounds read");
	if(tmp_14.valid) {
		value<12> tmp_15 = memory_p_s_2e_d__wn[tmp_14.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_380_24_memrd_24_1301_24__5c_d__wn__DATA = tmp_15;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_380_24_memrd_24_1301_24__5c_d__wn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:380.58-380.62
	// memory \s.d_wa read port 0
	auto tmp_16 = memory_index(p_s_2e_wti, 0, 64);
	CXXRTL_ASSERT(tmp_16.valid && "out of bounds read");
	if(tmp_16.valid) {
		value<34> tmp_17 = memory_p_s_2e_d__wa[tmp_16.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_380_24_memrd_24_1300_24__5c_d__wa__DATA = tmp_17;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_380_24_memrd_24_1300_24__5c_d__wa__DATA = value<34> {};
	}
	// connection
	p_s_2e_m__bvalid = p_m__bvalid;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:371.17-371.22|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:371.13-371.96
	// cell $flatten\s.$procmux$2659
	i_flatten_5c_s_2e__24_procmux_24_2659__Y = (p_s_2e_start ? value<1>{0u} : p_s_2e_w__act.curr);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:371.17-371.22|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:371.13-371.96
	// cell $flatten\s.$procmux$2369
	i_flatten_5c_s_2e__24_procmux_24_2369__Y = (p_s_2e_start ? value<1>{0u} : p_s_2e_err__w.curr.slice<0>().val());
	// cells $flatten\c.$procmux$2140 $flatten\c.$procmux$2138
	i_flatten_5c_c_2e__24_procmux_24_2140__Y = (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_k.curr : value<12>{0u}) : p_c_2e_k.curr);
	// cells $flatten\c.$procmux$2262 $flatten\c.$procmux$2260 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:122$add$867
	i_flatten_5c_c_2e__24_procmux_24_2262__Y = (p_c_2e_can ? (p_c_2e_empty ? add_uu<7>(p_c_2e_tiles__done.curr, value<1>{0x1u}) : p_c_2e_tiles__done.curr) : p_c_2e_tiles__done.curr);
	// cells $flatten\c.$procmux$2311 $flatten\c.$procmux$2309
	i_flatten_5c_c_2e__24_procmux_24_2311__Y = (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_t.curr.slice<0>().val() : p_c_2e_c__done__h.curr) : p_c_2e_c__done__h.curr);
	// cells $flatten\c.$procmux$2063 $flatten\c.$procmux$2061
	i_flatten_5c_c_2e__24_procmux_24_2063__Y = (p_c_2e_can ? (p_c_2e_empty ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u});
	// connection
	p_s_2e_clk = p_clk;
	// connection
	p_s_2e_desc__idx = p_desc__idx;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:319.61-319.65
	// memory \s.d_rn read port 0
	auto tmp_18 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_18.valid && "out of bounds read");
	if(tmp_18.valid) {
		value<12> tmp_19 = memory_p_s_2e_d__rn[tmp_18.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_319_24_memrd_24_1238_24__5c_d__rn__DATA = tmp_19;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_319_24_memrd_24_1238_24__5c_d__rn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:319.61-319.65
	// memory \s.d_rn read port 1
	auto tmp_20 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_20.valid && "out of bounds read");
	if(tmp_20.valid) {
		value<12> tmp_21 = memory_p_s_2e_d__rn[tmp_20.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_319_24_memrd_24_1226_24__5c_d__rn__DATA = tmp_21;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_319_24_memrd_24_1226_24__5c_d__rn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:291.74-291.78
	// memory \s.d_rn read port 2
	auto tmp_22 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_22.valid && "out of bounds read");
	if(tmp_22.valid) {
		value<12> tmp_23 = memory_p_s_2e_d__rn[tmp_22.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_291_24_memrd_24_1141_24__5c_d__rn__DATA = tmp_23;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_291_24_memrd_24_1141_24__5c_d__rn__DATA = value<12> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:291.54-291.58
	// memory \s.d_ra read port 0
	auto tmp_24 = memory_index(p_s_2e_rti, 0, 64);
	CXXRTL_ASSERT(tmp_24.valid && "out of bounds read");
	if(tmp_24.valid) {
		value<34> tmp_25 = memory_p_s_2e_d__ra[tmp_24.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_291_24_memrd_24_1140_24__5c_d__ra__DATA = tmp_25;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_291_24_memrd_24_1140_24__5c_d__ra__DATA = value<34> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:363.29-363.31
	// memory \s.wq read port 0
	auto tmp_26 = memory_index(p_s_2e_wq__rp.curr, 0, 8);
	CXXRTL_ASSERT(tmp_26.valid && "out of bounds read");
	if(tmp_26.valid) {
		value<21> tmp_27 = memory_p_s_2e_wq[tmp_26.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA = tmp_27;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA = value<21> {};
	}
	// connection
	p_s_2e_wbuf_2e_clk = p_s_2e_clk;
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[0].u.$procmux$2333
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2333__Y = (p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[0].u.$procmux$2330
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2330__Y = (p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wd.slice<63,0>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[0].u.$procmux$2327
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2327__Y = (p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[1].u.$procmux$2333
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2333__Y = (p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[1].u.$procmux$2330
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2330__Y = (p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wd.slice<127,64>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[1].u.$procmux$2327
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2327__Y = (p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[2].u.$procmux$2333
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2333__Y = (p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[2].u.$procmux$2330
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2330__Y = (p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wd.slice<191,128>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[2].u.$procmux$2327
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2327__Y = (p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[3].u.$procmux$2333
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2333__Y = (p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[3].u.$procmux$2330
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2330__Y = (p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_we ? p_s_2e_wbuf_2e_wd.slice<255,192>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\wbuf.\col[3].u.$procmux$2327
	i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2327__Y = (p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// connection
	p_s_2e_rbuf_2e_clk = p_s_2e_clk;
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[0].u.$procmux$2333
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2333__Y = (p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[0].u.$procmux$2330
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2330__Y = (p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wd.slice<63,0>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[0].u.$procmux$2327
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2327__Y = (p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[1].u.$procmux$2333
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2333__Y = (p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[1].u.$procmux$2330
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2330__Y = (p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wd.slice<127,64>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[1].u.$procmux$2327
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2327__Y = (p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[2].u.$procmux$2333
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2333__Y = (p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[2].u.$procmux$2330
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2330__Y = (p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wd.slice<191,128>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[2].u.$procmux$2327
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2327__Y = (p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[3].u.$procmux$2333
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2333__Y = (p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[3].u.$procmux$2330
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2330__Y = (p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_we ? p_s_2e_rbuf_2e_wd.slice<255,192>().val() : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.13-62.15|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.9-62.31
	// cell $flatten\s.\rbuf.\col[3].u.$procmux$2327
	i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2327__Y = (p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// cells $flatten\s.$procmux$2484 $flatten\s.$procmux$2388 $flatten\s.$procmux$2385
	i_flatten_5c_s_2e__24_procmux_24_2484__Y = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_rst ? value<3>{0u} : (p_s_2e_v2.curr ? p_s_2e_wf__wp.curr : value<3>{0u})));
	// cells $flatten\s.$procmux$2481 $flatten\s.$procmux$2382 $flatten\s.$procmux$2379
	i_flatten_5c_s_2e__24_procmux_24_2481__Y = (p_s_2e_rst ? value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u} : (p_s_2e_rst ? value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u} : (p_s_2e_v2.curr ? p_s_2e_l2.curr.concat(p_s_2e_wbuf_2e_rd).val() : value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u})));
	// cells $flatten\s.$procmux$2478 $flatten\s.$procmux$2684 $flatten\s.$procmux$2681
	i_flatten_5c_s_2e__24_procmux_24_2478__Y = (p_s_2e_rst ? value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u} : (p_s_2e_rst ? value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u} : (p_s_2e_v2.curr ? value<257>{0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu,0xffffffffu,0x1u} : value<257>{0u,0u,0u,0u,0u,0u,0u,0u,0u})));
	// cells $flatten\s.$procmux$2493 $flatten\s.$procmux$2463 $flatten\s.$procmux$2460 $flatten\s.$procmux$2445 $flatten\s.$procmux$2442 $flatten\s.$procmux$2439 $flatten\s.$procmux$2418 $flatten\s.$procmux$2415 $flatten\s.$procmux$2412 $flatten\s.$procmux$2409
	i_flatten_5c_s_2e__24_procmux_24_2493__Y = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_rst ? value<3>{0u} : (p_s_2e_w__start ? value<3>{0u} : (p_s_2e_rst ? value<3>{0u} : (p_s_2e_w__start ? value<3>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? value<3>{0u} : (p_s_2e_rst ? value<3>{0u} : (p_s_2e_w__start ? value<3>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? value<3>{0u} : (p_s_2e_w__issue ? p_s_2e_wq__wp.curr : value<3>{0u}))))))))));
	// cells $flatten\s.$procmux$2490 $flatten\s.$procmux$2457 $flatten\s.$procmux$2454 $flatten\s.$procmux$2436 $flatten\s.$procmux$2433 $flatten\s.$procmux$2430 $flatten\s.$procmux$2406 $flatten\s.$procmux$2403 $flatten\s.$procmux$2400 $flatten\s.$procmux$2397 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386$eq$1313
	i_flatten_5c_s_2e__24_procmux_24_2490__Y = (p_s_2e_rst ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? value<21>{0u} : (p_s_2e_w__issue ? eq_uu<1>(p_s_2e_w__rem.curr, value<4>{0u}.concat(p_s_2e_wlen).val()).concat(p_s_2e_w__h.curr).concat(p_s_2e_w__off.curr).concat(p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_989_2e__24_result).val() : value<21>{0u}))))))))));
	// cells $flatten\s.$procmux$2487 $flatten\s.$procmux$2451 $flatten\s.$procmux$2448 $flatten\s.$procmux$2427 $flatten\s.$procmux$2424 $flatten\s.$procmux$2421 $flatten\s.$procmux$2547 $flatten\s.$procmux$2544 $flatten\s.$procmux$2541 $flatten\s.$procmux$2538
	i_flatten_5c_s_2e__24_procmux_24_2487__Y = (p_s_2e_rst ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? value<21>{0u} : (p_s_2e_rst ? value<21>{0u} : (p_s_2e_w__start ? value<21>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? value<21>{0u} : (p_s_2e_w__issue ? value<21>{0x1fffffu} : value<21>{0u}))))))))));
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3350
	i_flatten_5c_s_2e__24_procmux_24_3350__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3347
	i_flatten_5c_s_2e__24_procmux_24_3347__Y = (p_s_2e_desc__we ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_191_24_logic__or_24_1032__Y : value<1>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3344
	i_flatten_5c_s_2e__24_procmux_24_3344__Y = (p_s_2e_desc__we ? value<1>{0x1u} : value<1>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3332
	i_flatten_5c_s_2e__24_procmux_24_3332__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3329
	i_flatten_5c_s_2e__24_procmux_24_3329__Y = (p_s_2e_desc__we ? p_desc__fence : value<1>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3326
	i_flatten_5c_s_2e__24_procmux_24_3326__Y = (p_s_2e_desc__we ? value<1>{0x1u} : value<1>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3341
	i_flatten_5c_s_2e__24_procmux_24_3341__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3338
	i_flatten_5c_s_2e__24_procmux_24_3338__Y = (p_s_2e_desc__we ? p_s_2e_desc__mode : value<2>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3335
	i_flatten_5c_s_2e__24_procmux_24_3335__Y = (p_s_2e_desc__we ? value<2>{0x3u} : value<2>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3359
	i_flatten_5c_s_2e__24_procmux_24_3359__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// cells $flatten\s.$procmux$3356 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199$ternary$1079 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199$extend$1078
	i_flatten_5c_s_2e__24_procmux_24_3356__Y = (p_s_2e_desc__we ? (p_s_2e_invalid__desc ? value<32>{0u} : pos_u<32>(p_s_2e_desc__wr__beats)).slice<11,0>().val() : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3353
	i_flatten_5c_s_2e__24_procmux_24_3353__Y = (p_s_2e_desc__we ? value<12>{0xfffu} : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3368
	i_flatten_5c_s_2e__24_procmux_24_3368__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3365
	i_flatten_5c_s_2e__24_procmux_24_3365__Y = (p_s_2e_desc__we ? p_s_2e_desc__wr__addr : value<34>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3362
	i_flatten_5c_s_2e__24_procmux_24_3362__Y = (p_s_2e_desc__we ? value<34>{0xffffffffu,0x3u} : value<34>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3377
	i_flatten_5c_s_2e__24_procmux_24_3377__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// cells $flatten\s.$procmux$3374 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198$ternary$1077 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198$extend$1076
	i_flatten_5c_s_2e__24_procmux_24_3374__Y = (p_s_2e_desc__we ? (p_s_2e_invalid__desc ? value<32>{0u} : pos_u<32>(p_s_2e_desc__rd__beats)).slice<11,0>().val() : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3371
	i_flatten_5c_s_2e__24_procmux_24_3371__Y = (p_s_2e_desc__we ? value<12>{0xfffu} : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3386
	i_flatten_5c_s_2e__24_procmux_24_3386__Y = (p_s_2e_desc__we ? p_s_2e_desc__idx : value<6>{0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3383
	i_flatten_5c_s_2e__24_procmux_24_3383__Y = (p_s_2e_desc__we ? p_s_2e_desc__rd__addr : value<34>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.31-197.38|hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.27-202.8
	// cell $flatten\s.$procmux$3380
	i_flatten_5c_s_2e__24_procmux_24_3380__Y = (p_s_2e_desc__we ? value<34>{0xffffffffu,0x3u} : value<34>{0u,0u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	// memory \s.wbuf.col[0].u.mem read port 0
	auto tmp_28 = memory_index(p_s_2e_wbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_28.valid && "out of bounds read");
	if(tmp_28.valid) {
		value<64> tmp_29 = memory_p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_mem[tmp_28.index];
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = tmp_29;
	} else {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	// memory \s.wbuf.col[1].u.mem read port 0
	auto tmp_30 = memory_index(p_s_2e_wbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_30.valid && "out of bounds read");
	if(tmp_30.valid) {
		value<64> tmp_31 = memory_p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_mem[tmp_30.index];
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = tmp_31;
	} else {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	// memory \s.wbuf.col[2].u.mem read port 0
	auto tmp_32 = memory_index(p_s_2e_wbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_32.valid && "out of bounds read");
	if(tmp_32.valid) {
		value<64> tmp_33 = memory_p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_mem[tmp_32.index];
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = tmp_33;
	} else {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	// memory \s.wbuf.col[3].u.mem read port 0
	auto tmp_34 = memory_index(p_s_2e_wbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_34.valid && "out of bounds read");
	if(tmp_34.valid) {
		value<64> tmp_35 = memory_p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_mem[tmp_34.index];
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = tmp_35;
	} else {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	// memory \s.rbuf.col[0].u.mem read port 0
	auto tmp_36 = memory_index(p_s_2e_rbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_36.valid && "out of bounds read");
	if(tmp_36.valid) {
		value<64> tmp_37 = memory_p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_mem[tmp_36.index];
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = tmp_37;
	} else {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	// memory \s.rbuf.col[1].u.mem read port 0
	auto tmp_38 = memory_index(p_s_2e_rbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_38.valid && "out of bounds read");
	if(tmp_38.valid) {
		value<64> tmp_39 = memory_p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_mem[tmp_38.index];
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = tmp_39;
	} else {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	// memory \s.rbuf.col[2].u.mem read port 0
	auto tmp_40 = memory_index(p_s_2e_rbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_40.valid && "out of bounds read");
	if(tmp_40.valid) {
		value<64> tmp_41 = memory_p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_mem[tmp_40.index];
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = tmp_41;
	} else {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:63.22-63.25
	// memory \s.rbuf.col[3].u.mem read port 0
	auto tmp_42 = memory_index(p_s_2e_rbuf_2e_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_42.valid && "out of bounds read");
	if(tmp_42.valid) {
		value<64> tmp_43 = memory_p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_mem[tmp_42.index];
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = tmp_43;
	} else {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA = value<64> {};
	}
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
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	// memory \s.wbuf.col[0].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_44 = memory_index(i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2333__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_44.valid && "out of bounds write");
		if (tmp_44.valid) {
			memory_p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_mem.update(tmp_44.index, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2330__Y, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2327__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	// memory \s.wbuf.col[1].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_45 = memory_index(i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2333__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_45.valid && "out of bounds write");
		if (tmp_45.valid) {
			memory_p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_mem.update(tmp_45.index, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2330__Y, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2327__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	// memory \s.wbuf.col[2].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_46 = memory_index(i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2333__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_46.valid && "out of bounds write");
		if (tmp_46.valid) {
			memory_p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_mem.update(tmp_46.index, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2330__Y, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2327__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	// memory \s.wbuf.col[3].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_47 = memory_index(i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2333__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_47.valid && "out of bounds write");
		if (tmp_47.valid) {
			memory_p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_mem.update(tmp_47.index, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2330__Y, i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2327__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	// memory \s.rbuf.col[0].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_48 = memory_index(i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2333__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_48.valid && "out of bounds write");
		if (tmp_48.valid) {
			memory_p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_mem.update(tmp_48.index, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2330__Y, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2327__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	// memory \s.rbuf.col[1].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_49 = memory_index(i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2333__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_49.valid && "out of bounds write");
		if (tmp_49.valid) {
			memory_p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_mem.update(tmp_49.index, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2330__Y, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2327__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	// memory \s.rbuf.col[2].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_50 = memory_index(i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2333__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_50.valid && "out of bounds write");
		if (tmp_50.valid) {
			memory_p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_mem.update(tmp_50.index, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2330__Y, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2327__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30
	// memory \s.rbuf.col[3].u.mem write port 0
	if (posedge_p_clk) {
		auto tmp_51 = memory_index(i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2333__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_51.valid && "out of bounds write");
		if (tmp_51.valid) {
			memory_p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_mem.update(tmp_51.index, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2330__Y, i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2327__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404.27-404.51
	// memory \s.wf write port 0
	if (posedge_p_clk) {
		auto tmp_52 = memory_index(i_flatten_5c_s_2e__24_procmux_24_2484__Y, 0, 8);
		CXXRTL_ASSERT(tmp_52.valid && "out of bounds write");
		if (tmp_52.valid) {
			memory_p_s_2e_wf.update(tmp_52.index, i_flatten_5c_s_2e__24_procmux_24_2481__Y, i_flatten_5c_s_2e__24_procmux_24_2478__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386.17-386.83
	// memory \s.wq write port 0
	if (posedge_p_clk) {
		auto tmp_53 = memory_index(i_flatten_5c_s_2e__24_procmux_24_2493__Y, 0, 8);
		CXXRTL_ASSERT(tmp_53.valid && "out of bounds write");
		if (tmp_53.valid) {
			memory_p_s_2e_wq.update(tmp_53.index, i_flatten_5c_s_2e__24_procmux_24_2490__Y, i_flatten_5c_s_2e__24_procmux_24_2487__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:200.9-200.40
	// memory \s.d_bad write port 0
	if (posedge_p_clk) {
		auto tmp_54 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3350__Y, 0, 64);
		CXXRTL_ASSERT(tmp_54.valid && "out of bounds write");
		if (tmp_54.valid) {
			memory_p_s_2e_d__bad.update(tmp_54.index, i_flatten_5c_s_2e__24_procmux_24_3347__Y, i_flatten_5c_s_2e__24_procmux_24_3344__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.42-201.70
	// memory \s.d_fe write port 0
	if (posedge_p_clk) {
		auto tmp_55 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3332__Y, 0, 64);
		CXXRTL_ASSERT(tmp_55.valid && "out of bounds write");
		if (tmp_55.valid) {
			memory_p_s_2e_d__fe.update(tmp_55.index, i_flatten_5c_s_2e__24_procmux_24_3329__Y, i_flatten_5c_s_2e__24_procmux_24_3326__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.9-201.36
	// memory \s.d_md write port 0
	if (posedge_p_clk) {
		auto tmp_56 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3341__Y, 0, 64);
		CXXRTL_ASSERT(tmp_56.valid && "out of bounds write");
		if (tmp_56.valid) {
			memory_p_s_2e_d__md.update(tmp_56.index, i_flatten_5c_s_2e__24_procmux_24_3338__Y, i_flatten_5c_s_2e__24_procmux_24_3335__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.42-199.92
	// memory \s.d_wn write port 0
	if (posedge_p_clk) {
		auto tmp_57 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3359__Y, 0, 64);
		CXXRTL_ASSERT(tmp_57.valid && "out of bounds write");
		if (tmp_57.valid) {
			memory_p_s_2e_d__wn.update(tmp_57.index, i_flatten_5c_s_2e__24_procmux_24_3356__Y, i_flatten_5c_s_2e__24_procmux_24_3353__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.9-199.39
	// memory \s.d_wa write port 0
	if (posedge_p_clk) {
		auto tmp_58 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3368__Y, 0, 64);
		CXXRTL_ASSERT(tmp_58.valid && "out of bounds write");
		if (tmp_58.valid) {
			memory_p_s_2e_d__wa.update(tmp_58.index, i_flatten_5c_s_2e__24_procmux_24_3365__Y, i_flatten_5c_s_2e__24_procmux_24_3362__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.42-198.92
	// memory \s.d_rn write port 0
	if (posedge_p_clk) {
		auto tmp_59 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3377__Y, 0, 64);
		CXXRTL_ASSERT(tmp_59.valid && "out of bounds write");
		if (tmp_59.valid) {
			memory_p_s_2e_d__rn.update(tmp_59.index, i_flatten_5c_s_2e__24_procmux_24_3374__Y, i_flatten_5c_s_2e__24_procmux_24_3371__Y, 0);
		}
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.9-198.39
	// memory \s.d_ra write port 0
	if (posedge_p_clk) {
		auto tmp_60 = memory_index(i_flatten_5c_s_2e__24_procmux_24_3386__Y, 0, 64);
		CXXRTL_ASSERT(tmp_60.valid && "out of bounds write");
		if (tmp_60.valid) {
			memory_p_s_2e_d__ra.update(tmp_60.index, i_flatten_5c_s_2e__24_procmux_24_3383__Y, i_flatten_5c_s_2e__24_procmux_24_3380__Y, 0);
		}
	}
	// cells $procdff$3388 $procmux$1425
	if (posedge_p_clk) {
		p_command__tiles.next = (p_launch ? p_n__tiles : p_command__tiles.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[0].u.$procdff$3462
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2327__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[0].u.$procdff$3461
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2330__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[0].u.$procdff$3460
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2333__Y;
	}
	// cells $flatten\s.\wbuf.\col[0].u.$procdff$3459 $flatten\s.\wbuf.\col[0].u.$procmux$2335
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q.next = (p_s_2e_wbuf_2e_re ? i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA : p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[0].u.$procdff$3458
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe.next = p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[1].u.$procdff$3462
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2327__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[1].u.$procdff$3461
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2330__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[1].u.$procdff$3460
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2333__Y;
	}
	// cells $flatten\s.\wbuf.\col[1].u.$procdff$3459 $flatten\s.\wbuf.\col[1].u.$procmux$2335
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q.next = (p_s_2e_wbuf_2e_re ? i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA : p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[1].u.$procdff$3458
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe.next = p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[2].u.$procdff$3462
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2327__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[2].u.$procdff$3461
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2330__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[2].u.$procdff$3460
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2333__Y;
	}
	// cells $flatten\s.\wbuf.\col[2].u.$procdff$3459 $flatten\s.\wbuf.\col[2].u.$procmux$2335
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q.next = (p_s_2e_wbuf_2e_re ? i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA : p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[2].u.$procdff$3458
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe.next = p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[3].u.$procdff$3462
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2327__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[3].u.$procdff$3461
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2330__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[3].u.$procdff$3460
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.next = i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2333__Y;
	}
	// cells $flatten\s.\wbuf.\col[3].u.$procdff$3459 $flatten\s.\wbuf.\col[3].u.$procmux$2335
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q.next = (p_s_2e_wbuf_2e_re ? i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA : p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\wbuf.\col[3].u.$procdff$3458
	if (posedge_p_clk) {
		p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe.next = p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[0].u.$procdff$3462
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2327__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[0].u.$procdff$3461
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2330__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[0].u.$procdff$3460
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_procmux_24_2333__Y;
	}
	// cells $flatten\s.\rbuf.\col[0].u.$procdff$3459 $flatten\s.\rbuf.\col[0].u.$procmux$2335
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q.next = (p_s_2e_rbuf_2e_re ? i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA : p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[0].u.$procdff$3458
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe.next = p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[1].u.$procdff$3462
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2327__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[1].u.$procdff$3461
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2330__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[1].u.$procdff$3460
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_procmux_24_2333__Y;
	}
	// cells $flatten\s.\rbuf.\col[1].u.$procdff$3459 $flatten\s.\rbuf.\col[1].u.$procmux$2335
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q.next = (p_s_2e_rbuf_2e_re ? i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA : p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[1].u.$procdff$3458
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe.next = p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[2].u.$procdff$3462
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2327__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[2].u.$procdff$3461
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2330__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[2].u.$procdff$3460
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_procmux_24_2333__Y;
	}
	// cells $flatten\s.\rbuf.\col[2].u.$procdff$3459 $flatten\s.\rbuf.\col[2].u.$procmux$2335
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q.next = (p_s_2e_rbuf_2e_re ? i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA : p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[2].u.$procdff$3458
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe.next = p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[3].u.$procdff$3462
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2327__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[3].u.$procdff$3461
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2330__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[3].u.$procdff$3460
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR.next = i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_procmux_24_2333__Y;
	}
	// cells $flatten\s.\rbuf.\col[3].u.$procdff$3459 $flatten\s.\rbuf.\col[3].u.$procmux$2335
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q.next = (p_s_2e_rbuf_2e_re ? i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_63_24_memrd_24_760_24__5c_mem__DATA : p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q.curr);
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:61.5-65.8
	// cell $flatten\s.\rbuf.\col[3].u.$procdff$3458
	if (posedge_p_clk) {
		p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe.next = p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q.curr;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3557
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3338__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3556
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3341__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3555
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__EN.next = i_flatten_5c_s_2e__24_procmux_24_3344__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3554
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3347__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3553
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3350__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3552
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__EN.next = i_flatten_5c_s_2e__24_procmux_24_3353__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3551
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3356__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3550
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3359__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3549
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__EN.next = i_flatten_5c_s_2e__24_procmux_24_3362__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3548
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3365__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3547
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3368__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3546
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__EN.next = i_flatten_5c_s_2e__24_procmux_24_3371__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3545
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3374__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3544
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3377__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3543
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__EN.next = i_flatten_5c_s_2e__24_procmux_24_3380__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3542
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3383__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3541
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3386__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:280.5-329.8
	// cell $flatten\s.$procdff$3540
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_mem2reg__rd_24__5c_beats__left_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_314_24_992__DATA.next = value<8>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:280.5-329.8
	// cell $flatten\s.$procdff$3539
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_mem2reg__rd_24__5c_beats__left_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_314_24_992__ADDR.next = value<3>{0u};
	}
	// cells $flatten\s.$procdff$3538 $flatten\s.$procmux$2913 $flatten\s.$procmux$2910 $flatten\s.$procmux$2907 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:321$logic_and$1241 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:321$logic_and$1239 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:321$add$1242
	if (posedge_p_clk) {
		p_s_2e_rgot_5b_1_5d_.next = (p_s_2e_rst ? p_s_2e_rgot_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_318_24_logic__and_24_1237__Y ? value<12>{0u} : (logic_and<1>(logic_and<1>(p_s_2e_m__rvalid, p_s_2e_valid__rid), p_s_2e_rh) ? add_uu<12>(p_s_2e_rgot_5b_1_5d_.curr, value<1>{0x1u}) : p_s_2e_rgot_5b_1_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3537 $flatten\s.$procmux$2921 $flatten\s.$procmux$2918 $flatten\s.$procmux$2915 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:321$logic_and$1229 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:321$eq$1228 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:321$logic_and$1227 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:321$add$1230
	if (posedge_p_clk) {
		p_s_2e_rgot_5b_0_5d_.next = (p_s_2e_rst ? p_s_2e_rgot_5b_0_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_318_24_logic__and_24_1225__Y ? value<12>{0u} : (logic_and<1>(logic_and<1>(p_s_2e_m__rvalid, p_s_2e_valid__rid), not_u<1>(p_s_2e_rh)) ? add_uu<12>(p_s_2e_rgot_5b_0_5d_.curr, value<1>{0x1u}) : p_s_2e_rgot_5b_0_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3536 $flatten\s.$procmux$2927 $flatten\s.$procmux$2924
	if (posedge_p_clk) {
		p_s_2e_rneed_5b_1_5d_.next = (p_s_2e_rst ? p_s_2e_rneed_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_318_24_logic__and_24_1237__Y ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_319_24_memrd_24_1238_24__5c_d__rn__DATA : p_s_2e_rneed_5b_1_5d_.curr));
	}
	// cells $flatten\s.$procdff$3535 $flatten\s.$procmux$2933 $flatten\s.$procmux$2930
	if (posedge_p_clk) {
		p_s_2e_rneed_5b_0_5d_.next = (p_s_2e_rst ? p_s_2e_rneed_5b_0_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_318_24_logic__and_24_1225__Y ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_319_24_memrd_24_1226_24__5c_d__rn__DATA : p_s_2e_rneed_5b_0_5d_.curr));
	}
	// cells $flatten\s.$procdff$3534 $flatten\s.$procmux$2941 $flatten\s.$procmux$2938 $flatten\s.$procmux$2935 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:306$add$1213
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_7_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_7_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1209__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1212__Y ? add_uu<11>(p_s_2e_idoff_5b_7_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_7_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3533 $flatten\s.$procmux$2949 $flatten\s.$procmux$2946 $flatten\s.$procmux$2943 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:306$add$1205
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_6_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_6_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1201__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1204__Y ? add_uu<11>(p_s_2e_idoff_5b_6_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_6_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3532 $flatten\s.$procmux$2957 $flatten\s.$procmux$2954 $flatten\s.$procmux$2951 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:306$add$1197
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_5_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_5_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1193__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1196__Y ? add_uu<11>(p_s_2e_idoff_5b_5_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_5_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3531 $flatten\s.$procmux$2965 $flatten\s.$procmux$2962 $flatten\s.$procmux$2959 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:306$add$1189
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_4_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_4_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1185__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1188__Y ? add_uu<11>(p_s_2e_idoff_5b_4_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_4_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3530 $flatten\s.$procmux$2973 $flatten\s.$procmux$2970 $flatten\s.$procmux$2967 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:306$add$1181
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_3_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_3_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1177__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1180__Y ? add_uu<11>(p_s_2e_idoff_5b_3_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_3_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3529 $flatten\s.$procmux$2981 $flatten\s.$procmux$2978 $flatten\s.$procmux$2975 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:306$add$1173
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_2_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_2_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1169__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1172__Y ? add_uu<11>(p_s_2e_idoff_5b_2_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_2_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3528 $flatten\s.$procmux$2989 $flatten\s.$procmux$2986 $flatten\s.$procmux$2983 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:306$add$1165
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_1_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1161__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1164__Y ? add_uu<11>(p_s_2e_idoff_5b_1_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_1_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3527 $flatten\s.$procmux$2997 $flatten\s.$procmux$2994 $flatten\s.$procmux$2991 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:306$add$1157
	if (posedge_p_clk) {
		p_s_2e_idoff_5b_0_5d_.next = (p_s_2e_rst ? p_s_2e_idoff_5b_0_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1153__Y ? p_s_2e_r__off.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1156__Y ? add_uu<11>(p_s_2e_idoff_5b_0_5d_.curr, value<1>{0x1u}) : p_s_2e_idoff_5b_0_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3526 $flatten\s.$procmux$3005 $flatten\s.$procmux$3002 $flatten\s.$procmux$2999 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:307$sub$1214
	if (posedge_p_clk) {
		p_s_2e_beats__left_5b_7_5d_.next = (p_s_2e_rst ? p_s_2e_beats__left_5b_7_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1209__Y ? p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1212__Y ? sub_uu<8>(p_s_2e_beats__left_5b_7_5d_.curr, value<1>{0x1u}) : p_s_2e_beats__left_5b_7_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3525 $flatten\s.$procmux$3013 $flatten\s.$procmux$3010 $flatten\s.$procmux$3007 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:307$sub$1206
	if (posedge_p_clk) {
		p_s_2e_beats__left_5b_6_5d_.next = (p_s_2e_rst ? p_s_2e_beats__left_5b_6_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1201__Y ? p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1204__Y ? sub_uu<8>(p_s_2e_beats__left_5b_6_5d_.curr, value<1>{0x1u}) : p_s_2e_beats__left_5b_6_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3524 $flatten\s.$procmux$3021 $flatten\s.$procmux$3018 $flatten\s.$procmux$3015 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:307$sub$1198
	if (posedge_p_clk) {
		p_s_2e_beats__left_5b_5_5d_.next = (p_s_2e_rst ? p_s_2e_beats__left_5b_5_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1193__Y ? p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1196__Y ? sub_uu<8>(p_s_2e_beats__left_5b_5_5d_.curr, value<1>{0x1u}) : p_s_2e_beats__left_5b_5_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3523 $flatten\s.$procmux$3029 $flatten\s.$procmux$3026 $flatten\s.$procmux$3023 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:307$sub$1190
	if (posedge_p_clk) {
		p_s_2e_beats__left_5b_4_5d_.next = (p_s_2e_rst ? p_s_2e_beats__left_5b_4_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1185__Y ? p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1188__Y ? sub_uu<8>(p_s_2e_beats__left_5b_4_5d_.curr, value<1>{0x1u}) : p_s_2e_beats__left_5b_4_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3522 $flatten\s.$procmux$3037 $flatten\s.$procmux$3034 $flatten\s.$procmux$3031 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:307$sub$1182
	if (posedge_p_clk) {
		p_s_2e_beats__left_5b_3_5d_.next = (p_s_2e_rst ? p_s_2e_beats__left_5b_3_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1177__Y ? p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1180__Y ? sub_uu<8>(p_s_2e_beats__left_5b_3_5d_.curr, value<1>{0x1u}) : p_s_2e_beats__left_5b_3_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3521 $flatten\s.$procmux$3045 $flatten\s.$procmux$3042 $flatten\s.$procmux$3039 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:307$sub$1174
	if (posedge_p_clk) {
		p_s_2e_beats__left_5b_2_5d_.next = (p_s_2e_rst ? p_s_2e_beats__left_5b_2_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1169__Y ? p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1172__Y ? sub_uu<8>(p_s_2e_beats__left_5b_2_5d_.curr, value<1>{0x1u}) : p_s_2e_beats__left_5b_2_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3520 $flatten\s.$procmux$3053 $flatten\s.$procmux$3050 $flatten\s.$procmux$3047 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:307$sub$1166
	if (posedge_p_clk) {
		p_s_2e_beats__left_5b_1_5d_.next = (p_s_2e_rst ? p_s_2e_beats__left_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1161__Y ? p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1164__Y ? sub_uu<8>(p_s_2e_beats__left_5b_1_5d_.curr, value<1>{0x1u}) : p_s_2e_beats__left_5b_1_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3519 $flatten\s.$procmux$3061 $flatten\s.$procmux$3058 $flatten\s.$procmux$3055 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:307$sub$1158
	if (posedge_p_clk) {
		p_s_2e_beats__left_5b_0_5d_.next = (p_s_2e_rst ? p_s_2e_beats__left_5b_0_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1153__Y ? p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1156__Y ? sub_uu<8>(p_s_2e_beats__left_5b_0_5d_.curr, value<1>{0x1u}) : p_s_2e_beats__left_5b_0_5d_.curr)));
	}
	// cells $flatten\s.$procdff$3518 $flatten\s.$procmux$2899
	if (posedge_p_clk) {
		p_s_2e_ir.next = (p_s_2e_rst ? p_s_2e_ir.curr : value<32>{0x2u});
	}
	// cells $flatten\s.$procdff$3517 $flatten\s.$procmux$2873 $flatten\s.$procmux$2870 $flatten\s.$procmux$2857 $flatten\s.$procmux$2854 $flatten\s.$procmux$2841 $flatten\s.$procmux$2838 $flatten\s.$procmux$2825 $flatten\s.$procmux$2822 $flatten\s.$procmux$2809 $flatten\s.$procmux$2806 $flatten\s.$procmux$2793 $flatten\s.$procmux$2790 $flatten\s.$procmux$2777 $flatten\s.$procmux$2774 $flatten\s.$procmux$2771 $flatten\s.$procmux$2768
	if (posedge_p_clk) {
		p_s_2e_idh.next = (p_s_2e_rst ? p_s_2e_idh.curr.slice<7>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1209__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<7>().val())).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<6>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1201__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<6>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<5>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1193__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<5>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<4>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1185__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<4>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<3>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1177__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<3>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<2>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1169__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<2>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<1>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1161__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<1>().val()))).concat((p_s_2e_rst ? p_s_2e_idh.curr.slice<0>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1153__Y ? p_s_2e_r__h.curr : p_s_2e_idh.curr.slice<0>().val()))).val();
	}
	// cells $flatten\s.$procdff$3516 $flatten\s.$procmux$2883 $flatten\s.$procmux$2880 $flatten\s.$procmux$2877 $flatten\s.$procmux$2875 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:308$eq$1159 $flatten\s.$procmux$2867 $flatten\s.$procmux$2864 $flatten\s.$procmux$2861 $flatten\s.$procmux$2859 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:308$eq$1167 $flatten\s.$procmux$2851 $flatten\s.$procmux$2848 $flatten\s.$procmux$2845 $flatten\s.$procmux$2843 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:308$eq$1175 $flatten\s.$procmux$2835 $flatten\s.$procmux$2832 $flatten\s.$procmux$2829 $flatten\s.$procmux$2827 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:308$eq$1183 $flatten\s.$procmux$2819 $flatten\s.$procmux$2816 $flatten\s.$procmux$2813 $flatten\s.$procmux$2811 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:308$eq$1191 $flatten\s.$procmux$2803 $flatten\s.$procmux$2800 $flatten\s.$procmux$2797 $flatten\s.$procmux$2795 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:308$eq$1199 $flatten\s.$procmux$2787 $flatten\s.$procmux$2784 $flatten\s.$procmux$2781 $flatten\s.$procmux$2779 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:308$eq$1207 $flatten\s.$procmux$3071 $flatten\s.$procmux$3068 $flatten\s.$procmux$3065 $flatten\s.$procmux$3063 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:308$eq$1215
	if (posedge_p_clk) {
		p_s_2e_idbusy.next = (p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1209__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1212__Y ? (eq_uu<1>(p_s_2e_beats__left_5b_7_5d_.curr, value<8>{0x1u}) ? value<1>{0u} : p_s_2e_idbusy.curr.slice<7>().val()) : p_s_2e_idbusy.curr.slice<7>().val()))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1201__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1204__Y ? (eq_uu<1>(p_s_2e_beats__left_5b_6_5d_.curr, value<8>{0x1u}) ? value<1>{0u} : p_s_2e_idbusy.curr.slice<6>().val()) : p_s_2e_idbusy.curr.slice<6>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1193__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1196__Y ? (eq_uu<1>(p_s_2e_beats__left_5b_5_5d_.curr, value<8>{0x1u}) ? value<1>{0u} : p_s_2e_idbusy.curr.slice<5>().val()) : p_s_2e_idbusy.curr.slice<5>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1185__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1188__Y ? (eq_uu<1>(p_s_2e_beats__left_5b_4_5d_.curr, value<8>{0x1u}) ? value<1>{0u} : p_s_2e_idbusy.curr.slice<4>().val()) : p_s_2e_idbusy.curr.slice<4>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1177__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1180__Y ? (eq_uu<1>(p_s_2e_beats__left_5b_3_5d_.curr, value<8>{0x1u}) ? value<1>{0u} : p_s_2e_idbusy.curr.slice<3>().val()) : p_s_2e_idbusy.curr.slice<3>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1169__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1172__Y ? (eq_uu<1>(p_s_2e_beats__left_5b_2_5d_.curr, value<8>{0x1u}) ? value<1>{0u} : p_s_2e_idbusy.curr.slice<2>().val()) : p_s_2e_idbusy.curr.slice<2>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1161__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1164__Y ? (eq_uu<1>(p_s_2e_beats__left_5b_1_5d_.curr, value<8>{0x1u}) ? value<1>{0u} : p_s_2e_idbusy.curr.slice<1>().val()) : p_s_2e_idbusy.curr.slice<1>().val())))).concat((p_s_2e_rst ? value<1>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_303_24_logic__and_24_1153__Y ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_305_24_logic__and_24_1156__Y ? (eq_uu<1>(p_s_2e_beats__left_5b_0_5d_.curr, value<8>{0x1u}) ? value<1>{0u} : p_s_2e_idbusy.curr.slice<0>().val()) : p_s_2e_idbusy.curr.slice<0>().val())))).val();
	}
	// cells $flatten\s.$procdff$3515 $flatten\s.$procmux$2753 $flatten\s.$procmux$2750 $flatten\s.$procmux$2747 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:322$logic_and$1233 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:322$eq$1232 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:322$eq$1231 $flatten\s.$procmux$2744 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:324$logic_and$1235 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:324$eq$1234 $flatten\s.$procmux$2742 $flatten\s.$procmux$2740 $flatten\s.$procmux$2737 $flatten\s.$procmux$2734 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:322$logic_and$1245 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:322$eq$1244 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:322$eq$1243 $flatten\s.$procmux$2731 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:324$logic_and$1247 $flatten\s.$procmux$2729
	if (posedge_p_clk) {
		p_s_2e_rbs.next = (p_s_2e_rst ? value<2>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_318_24_logic__and_24_1237__Y ? value<2>{0x1u} : (logic_and<1>(eq_uu<1>(p_s_2e_rbs.curr.slice<3,2>().val(), value<2>{0x1u}), eq_uu<1>(p_s_2e_rgot_5b_1_5d_.curr, p_s_2e_rneed_5b_1_5d_.curr)) ? value<2>{0x2u} : (logic_and<1>(p_s_2e_c__done, p_s_2e_c__done__h) ? value<2>{0u} : (p_s_2e_start ? value<2>{0u} : p_s_2e_rbs.curr.slice<3,2>().val()))))).concat((p_s_2e_rst ? value<2>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_318_24_logic__and_24_1225__Y ? value<2>{0x1u} : (logic_and<1>(eq_uu<1>(p_s_2e_rbs.curr.slice<1,0>().val(), value<2>{0x1u}), eq_uu<1>(p_s_2e_rgot_5b_0_5d_.curr, p_s_2e_rneed_5b_0_5d_.curr)) ? value<2>{0x2u} : (logic_and<1>(p_s_2e_c__done, not_u<1>(p_s_2e_c__done__h)) ? value<2>{0u} : (p_s_2e_start ? value<2>{0u} : p_s_2e_rbs.curr.slice<1,0>().val())))))).val();
	}
	// cells $flatten\s.$procdff$3514 $flatten\s.$procmux$3112 $flatten\s.$procmux$3109 $flatten\s.$procmux$3106 $flatten\s.$procmux$3103 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:298$add$1150
	if (posedge_p_clk) {
		p_s_2e_r__off.next = (p_s_2e_rst ? p_s_2e_r__off.curr : (p_s_2e_r__start ? value<11>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_293_24_logic__and_24_1146__Y ? p_s_2e_r__off.curr : (p_s_2e_r__issue ? add_uu<11>(p_s_2e_r__off.curr, p_s_2e_rlen) : p_s_2e_r__off.curr))));
	}
	// cells $flatten\s.$procdff$3513 $flatten\s.$procmux$3123 $flatten\s.$procmux$3120 $flatten\s.$procmux$3117 $flatten\s.$procmux$3114 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:299$sub$1151
	if (posedge_p_clk) {
		p_s_2e_r__rem.next = (p_s_2e_rst ? p_s_2e_r__rem.curr : (p_s_2e_r__start ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_291_24_memrd_24_1141_24__5c_d__rn__DATA : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_293_24_logic__and_24_1146__Y ? p_s_2e_r__rem.curr : (p_s_2e_r__issue ? sub_uu<12>(p_s_2e_r__rem.curr, p_s_2e_rlen) : p_s_2e_r__rem.curr))));
	}
	// cells $flatten\s.$procdff$3512 $flatten\s.$procmux$3134 $flatten\s.$procmux$3131 $flatten\s.$procmux$3128 $flatten\s.$procmux$3125 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:297$add$1149
	if (posedge_p_clk) {
		p_s_2e_r__addr.next = (p_s_2e_rst ? p_s_2e_r__addr.curr : (p_s_2e_r__start ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_291_24_memrd_24_1140_24__5c_d__ra__DATA : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_293_24_logic__and_24_1146__Y ? p_s_2e_r__addr.curr : (p_s_2e_r__issue ? add_uu<34>(p_s_2e_r__addr.curr, value<21>{0u}.concat(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_229_24_ternary_24_1411__Y).concat(value<5>{0u}).val()) : p_s_2e_r__addr.curr))));
	}
	// cells $flatten\s.$procdff$3511 $flatten\s.$procmux$3140 $flatten\s.$procmux$3137
	if (posedge_p_clk) {
		p_s_2e_r__h.next = (p_s_2e_rst ? p_s_2e_r__h.curr : (p_s_2e_r__start ? p_s_2e_r__tile.curr.slice<0>().val() : p_s_2e_r__h.curr));
	}
	// cells $flatten\s.$procdff$3510 $flatten\s.$procmux$3151 $flatten\s.$procmux$3148 $flatten\s.$procmux$3145 $flatten\s.$procmux$3142
	if (posedge_p_clk) {
		p_s_2e_r__act.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_r__start ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_293_24_logic__and_24_1146__Y ? value<1>{0u} : (p_s_2e_start ? value<1>{0u} : p_s_2e_r__act.curr))));
	}
	// cells $flatten\s.$procdff$3509 $flatten\s.$procmux$3159 $flatten\s.$procmux$3156 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:292$add$1142 $flatten\s.$procmux$3153
	if (posedge_p_clk) {
		p_s_2e_r__tile.next = (p_s_2e_rst ? value<7>{0u} : (p_s_2e_r__start ? add_uu<7>(p_s_2e_r__tile.curr, value<1>{0x1u}) : (p_s_2e_start ? value<7>{0u} : p_s_2e_r__tile.curr)));
	}
	// cells $flatten\s.$procdff$3508 $flatten\s.$procmux$3165 $flatten\s.$procmux$3162
	if (posedge_p_clk) {
		p_s_2e_rw__wd.next = (p_s_2e_rst ? p_s_2e_rw__wd.curr : (p_s_2e_m__rvalid ? p_m__rdata : p_s_2e_rw__wd.curr));
	}
	// cells $flatten\s.$procdff$3507 $flatten\s.$procmux$3171 $flatten\s.$procmux$3168 $flatten\s.$procmux$3230 $flatten\s.$procmux$3236 $flatten\s.$procmux$3242 $flatten\s.$procmux$3248 $flatten\s.$procmux$3254 $flatten\s.$procmux$3260 $flatten\s.$procmux$3266 $flatten\s.$procmux$3272
	if (posedge_p_clk) {
		p_s_2e_rw__wa.next = (p_s_2e_rst ? p_s_2e_rw__wa.curr : (p_s_2e_m__rvalid ? p_s_2e_rh.concat((i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1131__Y ? p_s_2e_idoff_5b_7_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1130__Y ? p_s_2e_idoff_5b_6_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1129__Y ? p_s_2e_idoff_5b_5_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1128__Y ? p_s_2e_idoff_5b_4_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1127__Y ? p_s_2e_idoff_5b_3_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1126__Y ? p_s_2e_idoff_5b_2_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1125__Y ? p_s_2e_idoff_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1124__Y ? p_s_2e_idoff_5b_0_5d_.curr : value<11>{0u}))))))))).val() : p_s_2e_rw__wa.curr));
	}
	// cells $flatten\s.$procdff$3506 $flatten\s.$procmux$2905 $flatten\s.$procmux$2902
	if (posedge_p_clk) {
		p_s_2e_rw__we.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_m__rvalid ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_269_24_logic__and_24_1122__Y : value<1>{0u}));
	}
	// cells $flatten\s.$procdff$3505 $flatten\s.$procmux$2893 $flatten\s.$procmux$2890 $flatten\s.$procmux$2888 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:313$ne$1218 $flatten\s.$procmux$3086 $flatten\s.$procmux$3083 $flatten\s.$procmux$3081 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:314$logic_or$1223 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:314$ne$1222 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:314$eq$1221 $flatten\s.$procmux$3101 $flatten\s.$procmux$3098 $flatten\s.$procmux$3089 $flatten\s.$procmux$3090_CMP0 $flatten\s.$procmux$3091_CMP0 $flatten\s.$procmux$3092_CMP0 $flatten\s.$procmux$3093_CMP0 $flatten\s.$procmux$3094_CMP0 $flatten\s.$procmux$3095_CMP0 $flatten\s.$procmux$3096_CMP0 $flatten\s.$procmux$3097_CMP0 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:314$logic_not$1220
	if (posedge_p_clk) {
		p_s_2e_err__r.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_m__rvalid ? (logic_or<1>(logic_not<1>(p_s_2e_valid__rid), ne_uu<1>(p_m__rlast, eq_uu<1>((p_s_2e_rst ? value<8>{0u} : (p_s_2e_m__rvalid ? (eq_uu<1>(p_s_2e_m__rid, value<3>{0x7u}) ? p_s_2e_beats__left_5b_7_5d_.curr : (eq_uu<1>(p_s_2e_m__rid, value<3>{0x6u}) ? p_s_2e_beats__left_5b_6_5d_.curr : (eq_uu<1>(p_s_2e_m__rid, value<3>{0x5u}) ? p_s_2e_beats__left_5b_5_5d_.curr : (eq_uu<1>(p_s_2e_m__rid, value<3>{0x4u}) ? p_s_2e_beats__left_5b_4_5d_.curr : (eq_uu<1>(p_s_2e_m__rid, value<3>{0x3u}) ? p_s_2e_beats__left_5b_3_5d_.curr : (eq_uu<1>(p_s_2e_m__rid, value<3>{0x2u}) ? p_s_2e_beats__left_5b_2_5d_.curr : (eq_uu<1>(p_s_2e_m__rid, value<3>{0x1u}) ? p_s_2e_beats__left_5b_1_5d_.curr : (logic_not<1>(p_s_2e_m__rid) ? p_s_2e_beats__left_5b_0_5d_.curr : value<8>{0u})))))))) : value<8>{0u})), value<8>{0x1u}))) ? value<1>{0x1u} : i_flatten_5c_s_2e__24_procmux_24_3078__Y) : i_flatten_5c_s_2e__24_procmux_24_3078__Y)).concat((p_s_2e_rst ? value<1>{0u} : (p_s_2e_m__rvalid ? (reduce_bool<1>(p_m__rresp) ? value<1>{0x1u} : i_flatten_5c_s_2e__24_procmux_24_2885__Y) : i_flatten_5c_s_2e__24_procmux_24_2885__Y))).val();
	}
	// cells $flatten\s.$procdff$3504 $flatten\s.$procmux$3181 $flatten\s.$procmux$3178 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:287$gt$1137 $flatten\s.$procmux$3176
	if (posedge_p_clk) {
		p_s_2e_max__rd__out.next = (p_s_2e_rst ? value<4>{0u} : (gt_uu<1>(p_s_2e_nbusy, p_s_2e_max__rd__out.curr) ? p_s_2e_nbusy : (p_s_2e_start ? value<4>{0u} : p_s_2e_max__rd__out.curr)));
	}
	// cells $flatten\s.$procdff$3503 $flatten\s.$procmux$3194 $flatten\s.$procmux$3191 $flatten\s.$procmux$3188 $flatten\s.$procmux$3185
	if (posedge_p_clk) {
		p_s_2e_m__arvalid.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_r__start ? i_flatten_5c_s_2e__24_procmux_24_3183__Y : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_293_24_logic__and_24_1146__Y ? i_flatten_5c_s_2e__24_procmux_24_3183__Y : (p_s_2e_r__issue ? value<1>{0x1u} : i_flatten_5c_s_2e__24_procmux_24_3183__Y))));
	}
	// cells $flatten\s.$procdff$3502 $flatten\s.$procmux$3205 $flatten\s.$procmux$3202 $flatten\s.$procmux$3199 $flatten\s.$procmux$3196 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:296$sub$1147
	if (posedge_p_clk) {
		p_s_2e_m__arlen.next = (p_s_2e_rst ? p_s_2e_m__arlen.curr : (p_s_2e_r__start ? p_s_2e_m__arlen.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_293_24_logic__and_24_1146__Y ? p_s_2e_m__arlen.curr : (p_s_2e_r__issue ? sub_uu<8>(p_s_2e_rlen, value<8>{0x1u}) : p_s_2e_m__arlen.curr))));
	}
	// cells $flatten\s.$procdff$3501 $flatten\s.$procmux$3216 $flatten\s.$procmux$3213 $flatten\s.$procmux$3210 $flatten\s.$procmux$3207
	if (posedge_p_clk) {
		p_s_2e_m__araddr.next = (p_s_2e_rst ? p_s_2e_m__araddr.curr : (p_s_2e_r__start ? p_s_2e_m__araddr.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_293_24_logic__and_24_1146__Y ? p_s_2e_m__araddr.curr : (p_s_2e_r__issue ? p_s_2e_r__addr.curr : p_s_2e_m__araddr.curr))));
	}
	// cells $flatten\s.$procdff$3500 $flatten\s.$procmux$3227 $flatten\s.$procmux$3224 $flatten\s.$procmux$3221 $flatten\s.$procmux$3218
	if (posedge_p_clk) {
		p_s_2e_m__arid.next = (p_s_2e_rst ? p_s_2e_m__arid.curr : (p_s_2e_r__start ? p_s_2e_m__arid.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_293_24_logic__and_24_1146__Y ? p_s_2e_m__arid.curr : (p_s_2e_r__issue ? p_s_2e_fid : p_s_2e_m__arid.curr))));
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:365.5-426.8
	// cell $flatten\s.$procdff$3499
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__EN.next = i_flatten_5c_s_2e__24_procmux_24_2478__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:365.5-426.8
	// cell $flatten\s.$procdff$3498
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__DATA.next = i_flatten_5c_s_2e__24_procmux_24_2481__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:365.5-426.8
	// cell $flatten\s.$procdff$3497
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_2484__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:365.5-426.8
	// cell $flatten\s.$procdff$3496
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__EN.next = i_flatten_5c_s_2e__24_procmux_24_2487__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:365.5-426.8
	// cell $flatten\s.$procdff$3495
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__DATA.next = i_flatten_5c_s_2e__24_procmux_24_2490__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:365.5-426.8
	// cell $flatten\s.$procdff$3494
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_2493__Y;
	}
	// cells $flatten\s.$procdff$3493 $flatten\s.$procmux$2466 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:406$sub$1332 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:406$add$1331
	if (posedge_p_clk) {
		p_s_2e_wf__n.next = (p_s_2e_rst ? value<4>{0u} : sub_uu<4>(add_uu<4>(p_s_2e_wf__n.curr, p_s_2e_v2.curr), p_s_2e_wf__pop));
	}
	// cells $flatten\s.$procdff$3492 $flatten\s.$procmux$2501 $flatten\s.$procmux$2498 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:405$add$1330
	if (posedge_p_clk) {
		p_s_2e_wf__rp.next = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_wf__pop ? add_uu<3>(p_s_2e_wf__rp.curr, value<1>{0x1u}) : p_s_2e_wf__rp.curr));
	}
	// cells $flatten\s.$procdff$3491 $flatten\s.$procmux$2507 $flatten\s.$procmux$2504 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404$add$1329
	if (posedge_p_clk) {
		p_s_2e_wf__wp.next = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_v2.curr ? add_uu<3>(p_s_2e_wf__wp.curr, value<1>{0x1u}) : p_s_2e_wf__wp.curr));
	}
	// cells $flatten\s.$procdff$3490 $flatten\s.$procmux$2510
	if (posedge_p_clk) {
		p_s_2e_l2.next = (p_s_2e_rst ? p_s_2e_l2.curr : p_s_2e_l1.curr);
	}
	// cells $flatten\s.$procdff$3489 $flatten\s.$procmux$2513 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:402$eq$1325
	if (posedge_p_clk) {
		p_s_2e_l1.next = (p_s_2e_rst ? p_s_2e_l1.curr : eq_uu<1>(p_s_2e_cl.curr, value<8>{0x1u}));
	}
	// cells $flatten\s.$procdff$3488 $flatten\s.$procmux$2469
	if (posedge_p_clk) {
		p_s_2e_v2.next = (p_s_2e_rst ? value<1>{0u} : p_s_2e_v1.curr);
	}
	// cells $flatten\s.$procdff$3487 $flatten\s.$procmux$2472
	if (posedge_p_clk) {
		p_s_2e_v1.next = (p_s_2e_rst ? value<1>{0u} : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_360_24_logic__and_24_1274__Y);
	}
	// cells $flatten\s.$procdff$3486 $flatten\s.$procmux$2394 $flatten\s.$procmux$2391
	if (posedge_p_clk) {
		p_s_2e_ctl.next = (p_s_2e_rst ? p_s_2e_ctl.curr : (p_s_2e_wq__pop ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA.slice<20>().val() : p_s_2e_ctl.curr));
	}
	// cells $flatten\s.$procdff$3485 $flatten\s.$procmux$2519 $flatten\s.$procmux$2516
	if (posedge_p_clk) {
		p_s_2e_ch.next = (p_s_2e_rst ? p_s_2e_ch.curr : (p_s_2e_wq__pop ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA.slice<19>().val() : p_s_2e_ch.curr));
	}
	// cells $flatten\s.$procdff$3484 $flatten\s.$procmux$2527 $flatten\s.$procmux$2524 $flatten\s.$procmux$2521 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:399$add$1323
	if (posedge_p_clk) {
		p_s_2e_coff.next = (p_s_2e_rst ? p_s_2e_coff.curr : (p_s_2e_wq__pop ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA.slice<18,8>().val() : (p_s_2e_wb__re ? add_uu<11>(p_s_2e_coff.curr, value<1>{0x1u}) : p_s_2e_coff.curr)));
	}
	// cells $flatten\s.$procdff$3483 $flatten\s.$procmux$2535 $flatten\s.$procmux$2532 $flatten\s.$procmux$2529 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:400$sub$1324
	if (posedge_p_clk) {
		p_s_2e_cl.next = (p_s_2e_rst ? value<8>{0u} : (p_s_2e_wq__pop ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA.slice<7,0>().val() : (p_s_2e_wb__re ? sub_uu<8>(p_s_2e_cl.curr, value<8>{0x1u}) : p_s_2e_cl.curr)));
	}
	// cells $flatten\s.$procdff$3482 $flatten\s.$procmux$2475 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:393$sub$1321 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:393$add$1320
	if (posedge_p_clk) {
		p_s_2e_wq__n.next = (p_s_2e_rst ? value<4>{0u} : sub_uu<4>(add_uu<4>(p_s_2e_wq__n.curr, p_s_2e_w__issue), p_s_2e_wq__pop));
	}
	// cells $flatten\s.$procdff$3481 $flatten\s.$procmux$2553 $flatten\s.$procmux$2550 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:397$add$1322
	if (posedge_p_clk) {
		p_s_2e_wq__rp.next = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_wq__pop ? add_uu<3>(p_s_2e_wq__rp.curr, value<1>{0x1u}) : p_s_2e_wq__rp.curr));
	}
	// cells $flatten\s.$procdff$3480 $flatten\s.$procmux$2565 $flatten\s.$procmux$2562 $flatten\s.$procmux$2559 $flatten\s.$procmux$2556 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:387$add$1314
	if (posedge_p_clk) {
		p_s_2e_wq__wp.next = (p_s_2e_rst ? value<3>{0u} : (p_s_2e_w__start ? p_s_2e_wq__wp.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? p_s_2e_wq__wp.curr : (p_s_2e_w__issue ? add_uu<3>(p_s_2e_wq__wp.curr, value<1>{0x1u}) : p_s_2e_wq__wp.curr))));
	}
	// cells $flatten\s.$procdff$3479 $flatten\s.$procmux$2367 $flatten\s.$procmux$2364 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:416$logic_and$1342 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:416$eq$1341 $flatten\s.$procmux$2361 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:418$logic_and$1344 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:418$eq$1343 $flatten\s.$procmux$2358 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:420$logic_and$1346 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:420$eq$1345 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:421$ternary$1349 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:421$ne$1348 $flatten\s.$procmux$2355 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:422$logic_and$1354 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:422$eq$1353 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:422$logic_and$1352 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:422$logic_and$1351 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:422$eq$1350 $flatten\s.$procmux$2353 $flatten\s.$procmux$2351 $flatten\s.$procmux$2348 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:416$logic_and$1356 $flatten\s.$procmux$2345 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:418$logic_and$1358 $flatten\s.$procmux$2342 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:420$logic_and$1360 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:421$ternary$1363 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:421$ne$1362 $flatten\s.$procmux$2339 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:422$logic_and$1368 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:422$logic_and$1366 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:422$logic_and$1365 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:422$eq$1364 $flatten\s.$procmux$2337
	if (posedge_p_clk) {
		p_s_2e_wbs.next = (p_s_2e_rst ? value<2>{0u} : (logic_and<1>(p_s_2e_c__done, p_s_2e_c__done__h) ? value<2>{0x2u} : (logic_and<1>(p_s_2e_c__start, p_s_2e_c__start__h) ? value<2>{0x1u} : (logic_and<1>(p_s_2e_w__start, p_s_2e_whn) ? (reduce_bool<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_421_24_memrd_24_1361_24__5c_d__wn__DATA) ? value<2>{0x3u} : value<2>{0u}) : (logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_wb__re, eq_uu<1>(p_s_2e_cl.curr, value<8>{0x1u})), p_s_2e_ctl.curr), p_s_2e_ch.curr) ? value<2>{0u} : (p_s_2e_start ? value<2>{0u} : p_s_2e_wbs.curr.slice<3,2>().val())))))).concat((p_s_2e_rst ? value<2>{0u} : (logic_and<1>(p_s_2e_c__done, not_u<1>(p_s_2e_c__done__h)) ? value<2>{0x2u} : (logic_and<1>(p_s_2e_c__start, not_u<1>(p_s_2e_c__start__h)) ? value<2>{0x1u} : (logic_and<1>(p_s_2e_w__start, not_u<1>(p_s_2e_whn)) ? (reduce_bool<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_421_24_memrd_24_1347_24__5c_d__wn__DATA) ? value<2>{0x3u} : value<2>{0u}) : (logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_wb__re, eq_uu<1>(p_s_2e_cl.curr, value<8>{0x1u})), p_s_2e_ctl.curr), not_u<1>(p_s_2e_ch.curr)) ? value<2>{0u} : (p_s_2e_start ? value<2>{0u} : p_s_2e_wbs.curr.slice<1,0>().val()))))))).val();
	}
	// cells $flatten\s.$procdff$3478 $flatten\s.$procmux$2591 $flatten\s.$procmux$2588 $flatten\s.$procmux$2586 $flatten\s.$procmux$2583 $flatten\s.$procmux$2580 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:389$add$1317
	if (posedge_p_clk) {
		p_s_2e_w__off.next = (p_s_2e_rst ? p_s_2e_w__off.curr : (p_s_2e_w__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_ne_24_1299__Y ? value<11>{0u} : p_s_2e_w__off.curr) : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? p_s_2e_w__off.curr : (p_s_2e_w__issue ? add_uu<11>(p_s_2e_w__off.curr, p_s_2e_wlen) : p_s_2e_w__off.curr))));
	}
	// cells $flatten\s.$procdff$3477 $flatten\s.$procmux$2605 $flatten\s.$procmux$2602 $flatten\s.$procmux$2600 $flatten\s.$procmux$2597 $flatten\s.$procmux$2594 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:390$sub$1318
	if (posedge_p_clk) {
		p_s_2e_w__rem.next = (p_s_2e_rst ? p_s_2e_w__rem.curr : (p_s_2e_w__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_ne_24_1299__Y ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_380_24_memrd_24_1301_24__5c_d__wn__DATA : p_s_2e_w__rem.curr) : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? p_s_2e_w__rem.curr : (p_s_2e_w__issue ? sub_uu<12>(p_s_2e_w__rem.curr, p_s_2e_wlen) : p_s_2e_w__rem.curr))));
	}
	// cells $flatten\s.$procdff$3476 $flatten\s.$procmux$2619 $flatten\s.$procmux$2616 $flatten\s.$procmux$2614 $flatten\s.$procmux$2611 $flatten\s.$procmux$2608 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:388$add$1316
	if (posedge_p_clk) {
		p_s_2e_w__addr.next = (p_s_2e_rst ? p_s_2e_w__addr.curr : (p_s_2e_w__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_ne_24_1299__Y ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_380_24_memrd_24_1300_24__5c_d__wa__DATA : p_s_2e_w__addr.curr) : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? p_s_2e_w__addr.curr : (p_s_2e_w__issue ? add_uu<34>(p_s_2e_w__addr.curr, value<21>{0u}.concat(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_229_24_ternary_24_1424__Y).concat(value<5>{0u}).val()) : p_s_2e_w__addr.curr))));
	}
	// cells $flatten\s.$procdff$3475 $flatten\s.$procmux$2627 $flatten\s.$procmux$2624 $flatten\s.$procmux$2622
	if (posedge_p_clk) {
		p_s_2e_w__h.next = (p_s_2e_rst ? p_s_2e_w__h.curr : (p_s_2e_w__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_ne_24_1299__Y ? p_s_2e_w__tile.curr.slice<0>().val() : p_s_2e_w__h.curr) : p_s_2e_w__h.curr));
	}
	// cells $flatten\s.$procdff$3474 $flatten\s.$procmux$2496
	if (posedge_p_clk) {
		p_s_2e_iw.next = (p_s_2e_rst ? p_s_2e_iw.curr : value<32>{0x2u});
	}
	// cells $flatten\s.$procdff$3473 $flatten\s.$procmux$2632 $flatten\s.$procmux$2629 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:376$logic_and$1292 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:376$add$1293
	if (posedge_p_clk) {
		p_s_2e_wlast__accepted.next = (p_s_2e_rst ? value<16>{0u} : (logic_and<1>(p_s_2e_wf__pop, p_s_2e_m__wlast) ? add_uu<16>(p_s_2e_wlast__accepted.curr, value<1>{0x1u}) : p_s_2e_wlast__accepted.curr));
	}
	// cells $flatten\s.$procdff$3472 $flatten\s.$procmux$2637 $flatten\s.$procmux$2634 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:374$add$1291
	if (posedge_p_clk) {
		p_s_2e_aw__accepted.next = (p_s_2e_rst ? value<16>{0u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_372_24_logic__and_24_1290__Y ? add_uu<16>(p_s_2e_aw__accepted.curr, value<1>{0x1u}) : p_s_2e_aw__accepted.curr));
	}
	// cells $flatten\s.$procdff$3471 $flatten\s.$procmux$2645 $flatten\s.$procmux$2642 $flatten\s.$procmux$2640 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:409$add$1338
	if (posedge_p_clk) {
		p_s_2e_b__cnt.next = (p_s_2e_rst ? value<16>{0u} : (p_s_2e_m__bvalid ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_408_24_logic__and_24_1337__Y ? add_uu<16>(p_s_2e_b__cnt.curr, value<1>{0x1u}) : p_s_2e_b__cnt.curr) : p_s_2e_b__cnt.curr));
	}
	// cells $flatten\s.$procdff$3470 $flatten\s.$procmux$2657 $flatten\s.$procmux$2654 $flatten\s.$procmux$2651 $flatten\s.$procmux$2648 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:391$add$1319
	if (posedge_p_clk) {
		p_s_2e_aw__cnt.next = (p_s_2e_rst ? value<16>{0u} : (p_s_2e_w__start ? p_s_2e_aw__cnt.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? p_s_2e_aw__cnt.curr : (p_s_2e_w__issue ? add_uu<16>(p_s_2e_aw__cnt.curr, value<1>{0x1u}) : p_s_2e_aw__cnt.curr))));
	}
	// cells $flatten\s.$procdff$3469 $flatten\s.$procmux$2670 $flatten\s.$procmux$2667 $flatten\s.$procmux$2665 $flatten\s.$procmux$2662
	if (posedge_p_clk) {
		p_s_2e_w__act.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_w__start ? (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_379_24_ne_24_1299__Y ? value<1>{0x1u} : i_flatten_5c_s_2e__24_procmux_24_2659__Y) : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? value<1>{0u} : i_flatten_5c_s_2e__24_procmux_24_2659__Y)));
	}
	// cells $flatten\s.$procdff$3468 $flatten\s.$procmux$2678 $flatten\s.$procmux$2675 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:378$add$1297 $flatten\s.$procmux$2672
	if (posedge_p_clk) {
		p_s_2e_w__tile.next = (p_s_2e_rst ? value<7>{0u} : (p_s_2e_w__start ? add_uu<7>(p_s_2e_w__tile.curr, value<1>{0x1u}) : (p_s_2e_start ? value<7>{0u} : p_s_2e_w__tile.curr)));
	}
	// cells $flatten\s.$procdff$3467 $flatten\s.$procmux$2376 $flatten\s.$procmux$2373 $flatten\s.$procmux$2371 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:411$ne$1339 $flatten\s.$procmux$2577 $flatten\s.$procmux$2574 $flatten\s.$procmux$2572 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:412$ne$1340 $flatten\s.$procmux$2570
	if (posedge_p_clk) {
		p_s_2e_err__w.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_m__bvalid ? (reduce_bool<1>(p_s_2e_m__bid) ? value<1>{0x1u} : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_408_24_logic__and_24_1337__Y ? i_flatten_5c_s_2e__24_procmux_24_2567__Y : value<1>{0x1u})) : i_flatten_5c_s_2e__24_procmux_24_2567__Y)).concat((p_s_2e_rst ? value<1>{0u} : (p_s_2e_m__bvalid ? (reduce_bool<1>(p_m__bresp) ? value<1>{0x1u} : i_flatten_5c_s_2e__24_procmux_24_2369__Y) : i_flatten_5c_s_2e__24_procmux_24_2369__Y))).val();
	}
	// cells $flatten\s.$procdff$3466 $flatten\s.$procmux$2698 $flatten\s.$procmux$2695 $flatten\s.$procmux$2692 $flatten\s.$procmux$2689
	if (posedge_p_clk) {
		p_s_2e_m__awvalid.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_w__start ? i_flatten_5c_s_2e__24_procmux_24_2686__Y : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? i_flatten_5c_s_2e__24_procmux_24_2686__Y : (p_s_2e_w__issue ? value<1>{0x1u} : i_flatten_5c_s_2e__24_procmux_24_2686__Y))));
	}
	// cells $flatten\s.$procdff$3465 $flatten\s.$procmux$2710 $flatten\s.$procmux$2707 $flatten\s.$procmux$2704 $flatten\s.$procmux$2701 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:385$sub$1312
	if (posedge_p_clk) {
		p_s_2e_m__awlen.next = (p_s_2e_rst ? p_s_2e_m__awlen.curr : (p_s_2e_w__start ? p_s_2e_m__awlen.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? p_s_2e_m__awlen.curr : (p_s_2e_w__issue ? sub_uu<8>(p_s_2e_wlen, value<8>{0x1u}) : p_s_2e_m__awlen.curr))));
	}
	// cells $flatten\s.$procdff$3464 $flatten\s.$procmux$2722 $flatten\s.$procmux$2719 $flatten\s.$procmux$2716 $flatten\s.$procmux$2713
	if (posedge_p_clk) {
		p_s_2e_m__awaddr.next = (p_s_2e_rst ? p_s_2e_m__awaddr.curr : (p_s_2e_w__start ? p_s_2e_m__awaddr.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_382_24_logic__and_24_1305__Y ? p_s_2e_m__awaddr.curr : (p_s_2e_w__issue ? p_s_2e_w__addr.curr : p_s_2e_m__awaddr.curr))));
	}
	// cells $flatten\s.$procdff$3463 $flatten\s.$procmux$2727 $flatten\s.$procmux$2724
	if (posedge_p_clk) {
		p_s_2e_run.next = (p_s_2e_rst ? value<1>{0u} : (p_s_2e_start ? value<1>{0x1u} : p_s_2e_run.curr));
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3558
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__EN.next = i_flatten_5c_s_2e__24_procmux_24_3335__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3559
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__ADDR.next = i_flatten_5c_s_2e__24_procmux_24_3332__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3560
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__DATA.next = i_flatten_5c_s_2e__24_procmux_24_3329__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:197.5-202.8
	// cell $flatten\s.$procdff$3561
	if (posedge_p_clk) {
		i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__EN.next = i_flatten_5c_s_2e__24_procmux_24_3326__Y;
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3441
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_w1__.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3440
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_v1__.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3439
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_m1__.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3438
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_ag.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3437
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_g.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3436
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_v.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3435
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_m.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3434
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_w.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3433
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_j.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3432
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_x.next = value<256>{0u,0u,0u,0u,0u,0u,0u,0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3431
	if (posedge_p_clk) {
		p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e__24_result.next = value<256>{0u,0u,0u,0u,0u,0u,0u,0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3430
	if (posedge_p_clk) {
		p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e_j.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3429
	if (posedge_p_clk) {
		p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e_x.next = value<256>{0u,0u,0u,0u,0u,0u,0u,0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3428
	if (posedge_p_clk) {
		p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e__24_result.next = value<256>{0u,0u,0u,0u,0u,0u,0u,0u};
	}
	// cells $flatten\c.$procdff$3427 $flatten\c.$procmux$2079
	if (posedge_p_clk) {
		p_c_2e_t2.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_t2.curr : p_c_2e_t1.curr);
	}
	// cells $flatten\c.$procdff$3426 $flatten\c.$procmux$2082
	if (posedge_p_clk) {
		p_c_2e_t1.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_t1.curr : p_c_2e_ti.curr);
	}
	// cells $flatten\c.$procdff$3425 $flatten\c.$procmux$2085
	if (posedge_p_clk) {
		p_c_2e_k2.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_k2.curr : p_c_2e_k1.curr);
	}
	// cells $flatten\c.$procdff$3424 $flatten\c.$procmux$2088
	if (posedge_p_clk) {
		p_c_2e_k1.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_k1.curr : p_c_2e_k.curr.slice<10,0>().val());
	}
	// cells $flatten\c.$procdff$3423 $flatten\c.$procmux$2091
	if (posedge_p_clk) {
		p_c_2e_m2.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_m2.curr : p_c_2e_m1.curr);
	}
	// cells $flatten\c.$procdff$3422 $flatten\c.$procmux$2094
	if (posedge_p_clk) {
		p_c_2e_m1.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_m1.curr : p_c_2e_md.curr);
	}
	// cells $flatten\c.$procdff$3421 $flatten\c.$procmux$2097
	if (posedge_p_clk) {
		p_c_2e_z2.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_z2.curr : p_c_2e_z1.curr);
	}
	// cells $flatten\c.$procdff$3420 $flatten\c.$procmux$2100 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:136$eq$875 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:136$add$874
	if (posedge_p_clk) {
		p_c_2e_z1.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_z1.curr : eq_uu<1>(add_uu<12>(p_c_2e_k.curr, value<1>{0x1u}), p_c_2e_n.curr));
	}
	// cells $flatten\c.$procdff$3419 $flatten\c.$procmux$2103
	if (posedge_p_clk) {
		p_c_2e_h2.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_h2.curr : p_c_2e_h1.curr);
	}
	// cells $flatten\c.$procdff$3418 $flatten\c.$procmux$2106
	if (posedge_p_clk) {
		p_c_2e_h1.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_h1.curr : p_c_2e_h.curr);
	}
	// cells $flatten\c.$procdff$3417 $flatten\c.$procmux$1950
	if (posedge_p_clk) {
		p_c_2e_p2.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<1>{0u} : p_c_2e_p1.curr);
	}
	// cells $flatten\c.$procdff$3416 $flatten\c.$procmux$1953
	if (posedge_p_clk) {
		p_c_2e_p1.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<1>{0u} : i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_71_24_logic__and_24_791__Y);
	}
	// cells $flatten\c.$procdff$3415 $flatten\c.$procmux$2119 $flatten\c.$procmux$2116 $flatten\c.$procmux$2114 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:129$sub$869 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:132$sub$871 $flatten\c.$procmux$2111 $flatten\c.$procmux$2109
	if (posedge_p_clk) {
		p_c_2e_cc.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_cc.curr : (p_c_2e_act.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_129_24_ne_24_868__Y ? sub_uu<10>(p_c_2e_cc.curr, value<1>{0x1u}) : sub_uu<10>(p_cfg__cpb, value<1>{0x1u})) : (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_cc.curr : value<10>{0u}) : p_c_2e_cc.curr)));
	}
	// cells $flatten\c.$procdff$3414 $flatten\c.$procmux$2127 $flatten\c.$procmux$2124 $flatten\c.$procmux$2122
	if (posedge_p_clk) {
		p_c_2e_md.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_md.curr : (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_md.curr : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_203_24_memrd_24_1080_24__5c_d__md__DATA) : p_c_2e_md.curr));
	}
	// cells $flatten\c.$procdff$3413 $flatten\c.$procmux$2135 $flatten\c.$procmux$2132 $flatten\c.$procmux$2130
	if (posedge_p_clk) {
		p_c_2e_n.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_n.curr : (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_n.curr : p_c_2e_c__rd__beats) : p_c_2e_n.curr));
	}
	// cells $flatten\c.$procdff$3412 $flatten\c.$procmux$2148 $flatten\c.$procmux$2145 $flatten\c.$procmux$2143 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:131$add$870
	if (posedge_p_clk) {
		p_c_2e_k.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_k.curr : (p_c_2e_act.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_129_24_ne_24_868__Y ? i_flatten_5c_c_2e__24_procmux_24_2140__Y : add_uu<12>(p_c_2e_k.curr, value<1>{0x1u})) : i_flatten_5c_c_2e__24_procmux_24_2140__Y));
	}
	// cells $flatten\c.$procdff$3411 $flatten\c.$procmux$2156 $flatten\c.$procmux$2153 $flatten\c.$procmux$2151
	if (posedge_p_clk) {
		p_c_2e_ti.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_ti.curr : (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_ti.curr : p_c_2e_t.curr.slice<5,0>().val()) : p_c_2e_ti.curr));
	}
	// cells $flatten\c.$procdff$3410 $flatten\c.$procmux$2161 $flatten\c.$procmux$2158 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:120$add$866
	if (posedge_p_clk) {
		p_c_2e_t.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<7>{0u} : (p_c_2e_can ? add_uu<7>(p_c_2e_t.curr, value<1>{0x1u}) : p_c_2e_t.curr));
	}
	// cells $flatten\c.$procdff$3409 $flatten\c.$procmux$2166 $flatten\c.$procmux$2163
	if (posedge_p_clk) {
		p_c_2e_warm.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<1>{0u} : (p_c_2e_can ? value<1>{0x1u} : p_c_2e_warm.curr));
	}
	// cells $flatten\c.$procdff$3408 $flatten\c.$procmux$2174 $flatten\c.$procmux$2171 $flatten\c.$procmux$2169
	if (posedge_p_clk) {
		p_c_2e_h.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_h.curr : (p_c_2e_can ? (p_c_2e_empty ? p_c_2e_h.curr : p_c_2e_t.curr.slice<0>().val()) : p_c_2e_h.curr));
	}
	// cells $flatten\c.$procdff$3407 $flatten\c.$procmux$2189 $flatten\c.$procmux$2186 $flatten\c.$procmux$2184 $flatten\c.$procmux$2181 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:133$eq$873 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:133$add$872
	if (posedge_p_clk) {
		p_c_2e_act.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<1>{0u} : (p_c_2e_act.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_129_24_ne_24_868__Y ? i_flatten_5c_c_2e__24_procmux_24_2179__Y : (eq_uu<1>(add_uu<12>(p_c_2e_k.curr, value<1>{0x1u}), p_c_2e_n.curr) ? value<1>{0u} : i_flatten_5c_c_2e__24_procmux_24_2179__Y)) : i_flatten_5c_c_2e__24_procmux_24_2179__Y));
	}
	// cells $flatten\c.$procdff$3406 $flatten\c.$procmux$2192 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:105$logic_and$855 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:105$logic_not$854
	if (posedge_p_clk) {
		p_c_2e_running.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? logic_and<1>(p_c_2e_start, logic_not<1>(p_c_2e_rst)) : p_c_2e_running.curr);
	}
	// cells $flatten\c.$procdff$3405 $flatten\c.$procmux$2206 $flatten\c.$procmux$2203 $flatten\c.$procmux$2200 $flatten\c.$procmux$2198 $flatten\c.$procmux$2195 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:112$add$861
	if (posedge_p_clk) {
		p_c_2e_n__warmup.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<32>{0u} : (p_c_2e_act.curr ? p_c_2e_n__warmup.curr : (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_858__Y ? (p_c_2e_can ? p_c_2e_n__warmup.curr : (p_c_2e_warm.curr ? p_c_2e_n__warmup.curr : add_uu<32>(p_c_2e_n__warmup.curr, value<32>{0x1u}))) : p_c_2e_n__warmup.curr)));
	}
	// cells $flatten\c.$procdff$3404 $flatten\c.$procmux$2223 $flatten\c.$procmux$2220 $flatten\c.$procmux$2217 $flatten\c.$procmux$2215 $flatten\c.$procmux$2212 $flatten\c.$procmux$2209 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:114$add$865
	if (posedge_p_clk) {
		p_c_2e_n__stall__w.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<32>{0u} : (p_c_2e_act.curr ? p_c_2e_n__stall__w.curr : (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_858__Y ? (p_c_2e_can ? p_c_2e_n__stall__w.curr : (p_c_2e_warm.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_113_24_shiftx_24_862__Y ? add_uu<32>(p_c_2e_n__stall__w.curr, value<32>{0x1u}) : p_c_2e_n__stall__w.curr) : p_c_2e_n__stall__w.curr)) : p_c_2e_n__stall__w.curr)));
	}
	// cells $flatten\c.$procdff$3403 $flatten\c.$procmux$2240 $flatten\c.$procmux$2237 $flatten\c.$procmux$2234 $flatten\c.$procmux$2232 $flatten\c.$procmux$2229 $flatten\c.$procmux$2226 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:113$add$864
	if (posedge_p_clk) {
		p_c_2e_n__stall__r.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<32>{0u} : (p_c_2e_act.curr ? p_c_2e_n__stall__r.curr : (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_858__Y ? (p_c_2e_can ? p_c_2e_n__stall__r.curr : (p_c_2e_warm.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_113_24_shiftx_24_862__Y ? p_c_2e_n__stall__r.curr : add_uu<32>(p_c_2e_n__stall__r.curr, value<32>{0x1u})) : p_c_2e_n__stall__r.curr)) : p_c_2e_n__stall__r.curr)));
	}
	// cells $flatten\c.$procdff$3402 $flatten\c.$procmux$2251 $flatten\c.$procmux$2248 $flatten\c.$procmux$2245 $flatten\c.$procmux$2243 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:111$add$859
	if (posedge_p_clk) {
		p_c_2e_n__switch.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<32>{0u} : (p_c_2e_act.curr ? p_c_2e_n__switch.curr : (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_110_24_logic__and_24_858__Y ? (p_c_2e_can ? add_uu<32>(p_c_2e_n__switch.curr, value<32>{0x1u}) : p_c_2e_n__switch.curr) : p_c_2e_n__switch.curr)));
	}
	// cells $flatten\c.$procdff$3401 $flatten\c.$procmux$2257 $flatten\c.$procmux$2254 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:109$add$856
	if (posedge_p_clk) {
		p_c_2e_n__busy.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<32>{0u} : (p_c_2e_act.curr ? add_uu<32>(p_c_2e_n__busy.curr, value<32>{0x1u}) : p_c_2e_n__busy.curr));
	}
	// cells $flatten\c.$procdff$3400 $flatten\c.$procmux$2270 $flatten\c.$procmux$2267 $flatten\c.$procmux$2265 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:144$add$987
	if (posedge_p_clk) {
		p_c_2e_tiles__done.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<7>{0u} : (p_c_2e_p2.curr ? (p_c_2e_z2.curr ? add_uu<7>(p_c_2e_tiles__done.curr, value<1>{0x1u}) : i_flatten_5c_c_2e__24_procmux_24_2262__Y) : i_flatten_5c_c_2e__24_procmux_24_2262__Y));
	}
	// cells $flatten\c.$procdff$3399 $flatten\c.$procmux$2276 $flatten\c.$procmux$2273
	if (posedge_p_clk) {
		p_c_2e_obs__data.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_obs__data.curr : (p_c_2e_p2.curr ? p_c_2e_c__rd : p_c_2e_obs__data.curr));
	}
	// cells $flatten\c.$procdff$3398 $flatten\c.$procmux$2282 $flatten\c.$procmux$2279
	if (posedge_p_clk) {
		p_c_2e_obs__beat.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_obs__beat.curr : (p_c_2e_p2.curr ? p_c_2e_k2.curr : p_c_2e_obs__beat.curr));
	}
	// cells $flatten\c.$procdff$3397 $flatten\c.$procmux$2288 $flatten\c.$procmux$2285
	if (posedge_p_clk) {
		p_c_2e_obs__tile.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_obs__tile.curr : (p_c_2e_p2.curr ? p_c_2e_t2.curr : p_c_2e_obs__tile.curr));
	}
	// cells $flatten\c.$procdff$3396 $flatten\c.$procmux$2049 $flatten\c.$procmux$2046
	if (posedge_p_clk) {
		p_c_2e_obs__valid.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<1>{0u} : (p_c_2e_p2.curr ? value<1>{0x1u} : value<1>{0u}));
	}
	// cells $flatten\c.$procdff$3395 $flatten\c.$procmux$2297 $flatten\c.$procmux$2294 $flatten\c.$procmux$2292 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$ternary$986 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$eq$985 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$add$939 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$xor$938 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$add$942 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$xor$941 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$add$945 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$xor$944 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$add$948 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$xor$947 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$add$951 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$xor$950 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$add$954 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$xor$953 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$add$957 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$xor$956 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$add$960 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:83$xor$959 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$sub$972 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$sub$971 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$add$968 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$sub$984 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$sub$983 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$add$980
	if (posedge_p_clk) {
		p_c_2e_c__wd.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_c__wd.curr : (p_c_2e_p2.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_140_24_ne_24_906__Y ? (eq_uu<1>(p_c_2e_m2.curr, value<2>{0x1u}) ? add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<255,224>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<255,227>()).val()), value<32>{0x9e3779b9u}).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<223,192>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<223,195>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<191,160>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<191,163>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<159,128>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<159,131>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<127,96>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<127,99>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<95,64>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<95,67>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<63,32>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<63,35>()).val()), value<32>{0x9e3779b9u})).concat(add_uu<32>(xor_uu<32>(p_c_2e_c__rd.slice<31,0>().val(), value<3>{0u}.concat(p_c_2e_c__rd.slice<31,3>()).val()), value<32>{0x9e3779b9u})).val() : value<32>{0u}.concat(add_uu<32>(p_c_2e_c__rd.slice<223,192>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_sub_24_978__Y.slice<31>().val().repeat<4>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_sub_24_978__Y.slice<31,4>()).val())).concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_add_24_977__Y).concat(sub_uu<32>(sub_uu<32>(p_c_2e_c__rd.slice<159,128>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_add_24_977__Y.slice<31>().val().repeat<6>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_add_24_977__Y.slice<31,6>()).val()), p_c_2e_c__rd.slice<159>().val().repeat<12>().concat(p_c_2e_c__rd.slice<159,140>()).val())).concat(value<32>{0u}).concat(add_uu<32>(p_c_2e_c__rd.slice<95,64>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_sub_24_966__Y.slice<31>().val().repeat<4>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_sub_24_966__Y.slice<31,4>()).val())).concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_add_24_965__Y).concat(sub_uu<32>(sub_uu<32>(p_c_2e_c__rd.slice<31,0>().val(), i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_add_24_965__Y.slice<31>().val().repeat<6>().concat(i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_add_24_965__Y.slice<31,6>()).val()), p_c_2e_c__rd.slice<31>().val().repeat<12>().concat(p_c_2e_c__rd.slice<31,12>()).val())).val()) : p_c_2e_c__wd.curr) : p_c_2e_c__wd.curr));
	}
	// cells $flatten\c.$procdff$3394 $flatten\c.$procmux$2306 $flatten\c.$procmux$2303 $flatten\c.$procmux$2301
	if (posedge_p_clk) {
		p_c_2e_c__wa.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_c__wa.curr : (p_c_2e_p2.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_140_24_ne_24_906__Y ? p_c_2e_h2.curr.concat(p_c_2e_k2.curr).val() : p_c_2e_c__wa.curr) : p_c_2e_c__wa.curr));
	}
	// cells $flatten\c.$procdff$3393 $flatten\c.$procmux$2058 $flatten\c.$procmux$2055 $flatten\c.$procmux$2053
	if (posedge_p_clk) {
		p_c_2e_c__we.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<1>{0u} : (p_c_2e_p2.curr ? (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_140_24_ne_24_906__Y ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u}));
	}
	// cells $flatten\c.$procdff$3392 $flatten\c.$procmux$2319 $flatten\c.$procmux$2316 $flatten\c.$procmux$2314
	if (posedge_p_clk) {
		p_c_2e_c__done__h.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_c__done__h.curr : (p_c_2e_p2.curr ? (p_c_2e_z2.curr ? p_c_2e_h2.curr : i_flatten_5c_c_2e__24_procmux_24_2311__Y) : i_flatten_5c_c_2e__24_procmux_24_2311__Y));
	}
	// cells $flatten\c.$procdff$3391 $flatten\c.$procmux$2071 $flatten\c.$procmux$2068 $flatten\c.$procmux$2066
	if (posedge_p_clk) {
		p_c_2e_c__done.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<1>{0u} : (p_c_2e_p2.curr ? (p_c_2e_z2.curr ? value<1>{0x1u} : i_flatten_5c_c_2e__24_procmux_24_2063__Y) : i_flatten_5c_c_2e__24_procmux_24_2063__Y));
	}
	// cells $flatten\c.$procdff$3390 $flatten\c.$procmux$2324 $flatten\c.$procmux$2321
	if (posedge_p_clk) {
		p_c_2e_c__start__h.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? p_c_2e_c__start__h.curr : (p_c_2e_can ? p_c_2e_t.curr.slice<0>().val() : p_c_2e_c__start__h.curr));
	}
	// cells $flatten\c.$procdff$3389 $flatten\c.$procmux$2076 $flatten\c.$procmux$2073
	if (posedge_p_clk) {
		p_c_2e_c__start.next = (i_flatten_5c_c_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_104_24_logic__or_24_823__Y ? value<1>{0u} : (p_c_2e_can ? value<1>{0x1u} : value<1>{0u}));
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3442
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_763_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3443
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_763_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3444
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_764_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3445
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_764_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3446
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_765_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3447
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_765_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3448
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_766_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3449
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_766_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3450
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_767_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3451
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_767_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3452
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_768_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3453
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_768_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3454
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_769_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3455
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_769_2e_x.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3456
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_770_2e__24_result.next = value<32>{0u};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:102.5-147.8
	// cell $flatten\c.$procdff$3457
	if (posedge_p_clk) {
		p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_770_2e_x.next = value<32>{0u};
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
	p_m__wlast = p_s_2e_m__wlast;
	// connection
	p_m__wvalid = p_s_2e_m__wvalid;
	// connection
	p_m__bready = value<1>{0x1u};
	// connection
	p_err = p_s_2e_err__w.curr.concat(p_s_2e_err__r.curr).val();
	// connection
	p_max__rd__out = p_s_2e_max__rd__out.curr;
	return converged;
}

void p_eml__b2__channel::debug_eval() {
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:203.25-203.29
	value<2> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_203_24_memrd_24_1080_24__5c_d__md__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:204.25-204.29
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_204_24_memrd_24_1081_24__5c_d__rn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:205.25-205.29
	value<12> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_205_24_memrd_24_1082_24__5c_d__wn__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1124__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1125__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1126__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1127__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1128__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1129__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1130__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	value<1> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1131__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:363.29-363.31
	value<21> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:427.27-427.29
	value<257> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_427_24_memrd_24_1369_24__5c_wf__DATA;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227.17-227.61
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1408__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228.17-228.61
	value<9> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1409__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227.17-227.61
	value<8> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1421__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228.17-228.61
	value<9> i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1422__Y;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1124
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1124__Y = logic_not<1>(p_m__rid);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:220.22-220.48
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:220$add$1083
	p_s_2e_cap = add_uu<8>(value<1>{0u}.concat(p_cfg__max__len).val(), value<8>{0x1u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1125
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1125__Y = eq_uu<1>(p_m__rid, value<3>{0x1u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228.17-228.61
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228$sub$1422
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1422__Y = sub_uu<9>(value<9>{0x80u}, value<2>{0u}.concat(p_s_2e_w__addr.curr.slice<11,5>()).val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227$ternary$1421 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227$gt$1420
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1421__Y = (gt_uu<1>(p_s_2e_w__rem.curr, value<4>{0u}.concat(p_s_2e_cap).val()) ? p_s_2e_cap : p_s_2e_w__rem.curr.slice<7,0>().val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1126
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1126__Y = eq_uu<1>(p_m__rid, value<3>{0x2u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:357.27-357.41
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:357$sub$1258
	p_s_2e_w__out = sub_uu<16>(p_s_2e_aw__cnt.curr, p_s_2e_b__cnt.curr);
	// connection
	p_s_2e_whn = p_s_2e_w__tile.curr.slice<0>().val();
	// connection
	p_s_2e_rbuf_2e_rd.slice<255,192>() = p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<191,128>() = p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<127,64>() = p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_rbuf_2e_rd.slice<63,0>() = p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe.curr;
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1127
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1127__Y = eq_uu<1>(p_m__rid, value<3>{0x3u});
	// connection
	p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_989_2e__24_result = (gt_uu<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1421__Y, i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1422__Y.slice<7,0>().val()) ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1422__Y.slice<7,0>().val() : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1421__Y);
	// connection
	p_c_2e_c__idx = p_c_2e_t.curr.slice<5,0>().val();
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1398 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:435$logic_not$1397 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1396 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:435$logic_not$1395 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1394 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:435$eq$1393 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1392 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:435$logic_not$1391 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1390 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:435$logic_not$1389 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1388 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:434$eq$1387 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1386 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:434$eq$1385 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1384 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:434$eq$1383 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1382 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:434$eq$1381 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1380 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_not$1379 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1378 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$eq$1377 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1376 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_not$1375 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$logic_and$1374 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:433$eq$1373
	p_s_2e_flushed = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, eq_uu<1>(p_s_2e_r__tile.curr, p_command__tiles.curr)), logic_not<1>(p_s_2e_r__act.curr)), eq_uu<1>(p_s_2e_w__tile.curr, p_command__tiles.curr)), logic_not<1>(p_s_2e_w__act.curr)), eq_uu<1>(p_s_2e_aw__cnt.curr, p_s_2e_b__cnt.curr)), logic_not<1>(p_s_2e_wq__n.curr)), logic_not<1>(p_s_2e_cl.curr)), logic_not<1>(p_s_2e_wf__n.curr)), logic_not<1>(p_s_2e_v1.curr)), logic_not<1>(p_s_2e_v2.curr)), logic_not<1>(p_s_2e_idbusy.curr)), logic_not<1>(p_s_2e_m__arvalid.curr)), logic_not<1>(p_s_2e_m__awvalid.curr));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$logic_and$1266 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$lt$1265 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:357$sub$1258 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$logic_and$1264 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$ne$1263 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$logic_and$1262 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$ne$1261 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$logic_and$1260 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358$logic_not$1259
	p_s_2e_w__issue = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_w__act.curr, logic_not<1>(p_s_2e_m__awvalid.curr)), reduce_bool<1>(p_s_2e_w__rem.curr)), ne_uu<1>(p_s_2e_wq__n.curr, value<4>{0x8u})), lt_uu<1>(p_s_2e_w__out, value<32>{0x20u}));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1128
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1128__Y = eq_uu<1>(p_m__rid, value<3>{0x4u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:190.29-190.91
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:190$add$1005
	p_s_2e_write__end = add_uu<35>(value<1>{0u}.concat(p_desc__wr__addr).val(), value<18>{0u}.concat(p_desc__wr__beats).concat(value<5>{0u}).val());
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:189.28-189.90
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:189$add$1003
	p_s_2e_read__end = add_uu<35>(value<1>{0u}.concat(p_desc__rd__addr).val(), value<18>{0u}.concat(p_desc__rd__beats).concat(value<5>{0u}).val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$logic_and$1257 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$eq$1256 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$shiftx$1255 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$add$1254 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$logic_and$1253 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$lt$1252 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$logic_and$1251 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355$logic_not$1250
	p_s_2e_w__start = logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, logic_not<1>(p_s_2e_w__act.curr)), lt_uu<1>(p_s_2e_w__tile.curr, p_command__tiles.curr)), eq_uu<1>(shiftx_us<2>(p_s_2e_wbs.curr, add_uu<32>(value<30>{0u}.concat(p_s_2e_whn).concat(value<1>{0u}).val(), value<32>{0u})), value<2>{0x2u}));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1129
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1129__Y = eq_uu<1>(p_m__rid, value<3>{0x5u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:204.25-204.29
	// memory \s.d_rn read port 3
	auto tmp_61 = memory_index(p_c_2e_c__idx, 0, 64);
	CXXRTL_ASSERT(tmp_61.valid && "out of bounds read");
	if(tmp_61.valid) {
		value<12> tmp_62 = memory_p_s_2e_d__rn[tmp_61.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_204_24_memrd_24_1081_24__5c_d__rn__DATA = tmp_62;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_204_24_memrd_24_1081_24__5c_d__rn__DATA = value<12> {};
	}
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:330$eq$1248 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:330$eq$1249
	p_s_2e_rb__full = eq_uu<1>(p_s_2e_rbs.curr.slice<3,2>().val(), value<2>{0x2u}).concat(eq_uu<1>(p_s_2e_rbs.curr.slice<1,0>().val(), value<2>{0x2u})).val();
	// connection
	p_s_2e_c__rd__beats = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_204_24_memrd_24_1081_24__5c_d__rn__DATA;
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:431$eq$1371 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:431$eq$1372
	p_s_2e_wb__free = logic_not<1>(p_s_2e_wbs.curr.slice<3,2>().val()).concat(logic_not<1>(p_s_2e_wbs.curr.slice<1,0>().val())).val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1130
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1130__Y = eq_uu<1>(p_m__rid, value<3>{0x6u});
	// connection
	p_s_2e_rhn = p_s_2e_r__tile.curr.slice<0>().val();
	// connection
	p_c_2e_th = p_c_2e_t.curr.slice<0>().val();
	// cells $hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:219$logic_and$685 $hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:219$logic_or$684 $hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:219$logic_not$683
	p_launch = logic_and<1>(p_start, logic_or<1>(logic_not<1>(p_s_2e_run.curr), p_done));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277.17-277.28
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:277$eq$1131
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1131__Y = eq_uu<1>(p_m__rid, value<3>{0x7u});
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228.17-228.61
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:228$sub$1409
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1409__Y = sub_uu<9>(value<9>{0x80u}, value<2>{0u}.concat(p_s_2e_r__addr.curr.slice<11,5>()).val());
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227$ternary$1408 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:227$gt$1407
	i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1408__Y = (gt_uu<1>(p_s_2e_r__rem.curr, value<4>{0u}.concat(p_s_2e_cap).val()) ? p_s_2e_cap : p_s_2e_r__rem.curr.slice<7,0>().val());
	// connection
	p_s_2e_wb__re = logic_and<1>(reduce_bool<1>(p_s_2e_cl.curr), lt_uu<1>(add_uu<5>(add_uu<5>(value<1>{0u}.concat(p_s_2e_wf__n.curr).val(), p_s_2e_v1.curr), p_s_2e_v2.curr), value<5>{0x8u}));
	// cells $flatten\s.$procmux$3281 $flatten\s.$procmux$3287 $flatten\s.$procmux$3293 $flatten\s.$procmux$3299 $flatten\s.$procmux$3305 $flatten\s.$procmux$3311 $flatten\s.$procmux$3317 $flatten\s.$procmux$3323
	p_s_2e_fany = (p_s_2e_idbusy.curr.slice<0>().val() ? (p_s_2e_idbusy.curr.slice<1>().val() ? (p_s_2e_idbusy.curr.slice<2>().val() ? (p_s_2e_idbusy.curr.slice<3>().val() ? (p_s_2e_idbusy.curr.slice<4>().val() ? (p_s_2e_idbusy.curr.slice<5>().val() ? (p_s_2e_idbusy.curr.slice<6>().val() ? (p_s_2e_idbusy.curr.slice<7>().val() ? value<1>{0u} : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u}) : value<1>{0x1u});
	// connection
	p_s_2e_rti = p_s_2e_r__tile.curr.slice<5,0>().val();
	// connection
	p_s_2e_wti = p_s_2e_w__tile.curr.slice<5,0>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:70.21-70.36
	// cell $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:70$eq$787
	p_c_2e_empty = logic_not<1>(p_s_2e_c__rd__beats);
	// connection
	p_s_2e_wbuf_2e_rd.slice<255,192>() = p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<191,128>() = p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<127,64>() = p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_s_2e_wbuf_2e_rd.slice<63,0>() = p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe.curr;
	// connection
	p_c_2e_c__ra = p_c_2e_h.curr.concat(p_c_2e_k.curr.slice<10,0>()).val();
	// connection
	p_c_2e_c__re = logic_and<1>(logic_and<1>(p_c_2e_act.curr, logic_not<1>(p_c_2e_cc.curr)), lt_uu<1>(p_c_2e_k.curr, p_c_2e_n.curr));
	// connection
	p_s_2e_valid__rid = logic_and<1>(shiftx_uu<1>(p_s_2e_idbusy.curr, p_m__rid), logic_not<1>(logic_and<1>(p_s_2e_m__arvalid.curr, eq_uu<1>(p_s_2e_m__arid.curr, p_m__rid))));
	// cells $flatten\s.$procmux$3233 $flatten\s.$procmux$3239 $flatten\s.$procmux$3245 $flatten\s.$procmux$3251 $flatten\s.$procmux$3257 $flatten\s.$procmux$3263 $flatten\s.$procmux$3269 $flatten\s.$procmux$3275
	p_s_2e_rh = (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1131__Y ? p_s_2e_idh.curr.slice<7>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1130__Y ? p_s_2e_idh.curr.slice<6>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1129__Y ? p_s_2e_idh.curr.slice<5>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1128__Y ? p_s_2e_idh.curr.slice<4>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1127__Y ? p_s_2e_idh.curr.slice<3>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1126__Y ? p_s_2e_idh.curr.slice<2>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1125__Y ? p_s_2e_idh.curr.slice<1>().val() : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1124__Y ? p_s_2e_idh.curr.slice<0>().val() : value<1>{0u}))))))));
	// connection
	p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result = (gt_uu<1>(i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1408__Y, i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1409__Y.slice<7,0>().val()) ? i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_228_24_sub_24_1409__Y.slice<7,0>().val() : i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_227_24_ternary_24_1408__Y);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:427.27-427.29
	// memory \s.wf read port 0
	auto tmp_63 = memory_index(p_s_2e_wf__rp.curr, 0, 8);
	CXXRTL_ASSERT(tmp_63.valid && "out of bounds read");
	if(tmp_63.valid) {
		value<257> tmp_64 = memory_p_s_2e_wf[tmp_63.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_427_24_memrd_24_1369_24__5c_wf__DATA = tmp_64;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_427_24_memrd_24_1369_24__5c_wf__DATA = value<257> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:428.24-428.33
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:428$ne$1370
	p_s_2e_m__wvalid = reduce_bool<1>(p_s_2e_wf__n.curr);
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:203.25-203.29
	// memory \s.d_md read port 0
	auto tmp_65 = memory_index(p_c_2e_c__idx, 0, 64);
	CXXRTL_ASSERT(tmp_65.valid && "out of bounds read");
	if(tmp_65.valid) {
		value<2> tmp_66 = memory_p_s_2e_d__md[tmp_65.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_203_24_memrd_24_1080_24__5c_d__md__DATA = tmp_66;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_203_24_memrd_24_1080_24__5c_d__md__DATA = value<2> {};
	}
	// cells $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_and$786 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_or$785 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_and$784 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_not$783 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_and$782 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_not$781 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$logic_not$780 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:69$ne$779 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_and$778 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$shiftx$777 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:431$eq$1371 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:431$eq$1372 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_and$776 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$shiftx$775 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_and$774 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$lt$773 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_and$772 $flatten\c.$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68$logic_not$771
	p_c_2e_can = logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(logic_and<1>(p_c_2e_running.curr, logic_not<1>(p_c_2e_act.curr)), lt_uu<1>(p_c_2e_t.curr, p_command__tiles.curr)), shiftx_uu<1>(p_s_2e_rb__full, p_c_2e_th)), shiftx_uu<1>(p_s_2e_wb__free, p_c_2e_th)), logic_or<1>(reduce_bool<1>(p_s_2e_c__rd__beats), logic_and<1>(logic_and<1>(logic_not<1>(p_c_2e_p1.curr), logic_not<1>(p_c_2e_p2.curr)), logic_not<1>(p_c_2e_c__done.curr))));
	// cells $flatten\s.$procmux$3278 $flatten\s.$procmux$3284 $flatten\s.$procmux$3290 $flatten\s.$procmux$3296 $flatten\s.$procmux$3302 $flatten\s.$procmux$3308 $flatten\s.$procmux$3314 $flatten\s.$procmux$3320
	p_s_2e_fid = (p_s_2e_idbusy.curr.slice<0>().val() ? (p_s_2e_idbusy.curr.slice<1>().val() ? (p_s_2e_idbusy.curr.slice<2>().val() ? (p_s_2e_idbusy.curr.slice<3>().val() ? (p_s_2e_idbusy.curr.slice<4>().val() ? (p_s_2e_idbusy.curr.slice<5>().val() ? (p_s_2e_idbusy.curr.slice<6>().val() ? (p_s_2e_idbusy.curr.slice<7>().val() ? value<3>{0u} : value<3>{0x7u}) : value<3>{0x6u}) : value<3>{0x5u}) : value<3>{0x4u}) : value<3>{0x3u}) : value<3>{0x2u}) : value<3>{0x1u}) : value<3>{0u});
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268$logic_and$1117 $flatten\s.$procmux$3281 $flatten\s.$procmux$3287 $flatten\s.$procmux$3293 $flatten\s.$procmux$3299 $flatten\s.$procmux$3305 $flatten\s.$procmux$3311 $flatten\s.$procmux$3317 $flatten\s.$procmux$3323 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268$logic_and$1116 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268$ne$1115 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268$logic_and$1114 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268$logic_not$1113
	p_s_2e_r__issue = logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_r__act.curr, logic_not<1>(p_s_2e_m__arvalid.curr)), reduce_bool<1>(p_s_2e_r__rem.curr)), p_s_2e_fany);
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$logic_and$1091 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$eq$1090 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$shiftx$1089 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$add$1088 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$logic_and$1087 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$lt$1086 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$logic_and$1085 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254$logic_not$1084
	p_s_2e_r__start = logic_and<1>(logic_and<1>(logic_and<1>(p_s_2e_run.curr, logic_not<1>(p_s_2e_r__act.curr)), lt_uu<1>(p_s_2e_r__tile.curr, p_command__tiles.curr)), logic_not<1>(shiftx_us<2>(p_s_2e_rbs.curr, add_uu<32>(value<30>{0u}.concat(p_s_2e_rhn).concat(value<1>{0u}).val(), value<32>{0u}))));
	// connection
	p_s_2e_wf__head = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_427_24_memrd_24_1369_24__5c_wf__DATA;
	// connection
	p_s_2e_c__mode = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_203_24_memrd_24_1080_24__5c_d__md__DATA;
	// connection
	p_s_2e_wb__ra = p_s_2e_ch.curr.concat(p_s_2e_coff.curr).val();
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1112 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1111 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1110 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1109 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1108 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1107 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1106 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:266$add$1105
	p_s_2e_nbusy = add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(add_uu<4>(value<4>{0u}, p_s_2e_idbusy.curr.slice<0>().val()), p_s_2e_idbusy.curr.slice<1>().val()), p_s_2e_idbusy.curr.slice<2>().val()), p_s_2e_idbusy.curr.slice<3>().val()), p_s_2e_idbusy.curr.slice<4>().val()), p_s_2e_idbusy.curr.slice<5>().val()), p_s_2e_idbusy.curr.slice<6>().val()), p_s_2e_idbusy.curr.slice<7>().val());
	// connection
	p_s_2e_m__wlast = p_s_2e_wf__head.slice<256>().val();
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:362.28-362.48
	// cell $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:362$logic_and$1275
	p_s_2e_wf__pop = logic_and<1>(p_s_2e_m__wvalid, p_m__wready);
	// connection
	p_s_2e_invalid__desc = logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_and<1>(p_s_2e_read__end.slice<34>().val(), reduce_or<1>(p_s_2e_read__end.slice<33,0>().val())), logic_and<1>(p_s_2e_write__end.slice<34>().val(), reduce_or<1>(p_s_2e_write__end.slice<33,0>().val()))), logic_and<1>(reduce_bool<1>(p_desc__rd__beats), reduce_or<1>(p_desc__rd__addr.slice<4,0>().val()))), logic_and<1>(reduce_bool<1>(p_desc__wr__beats), reduce_or<1>(p_desc__wr__addr.slice<4,0>().val()))), gt_uu<1>(p_desc__rd__beats, value<32>{0x800u})), gt_uu<1>(p_desc__wr__beats, value<32>{0x800u})), eq_uu<1>(p_desc__mode, value<2>{0x3u})), logic_and<1>(logic_not<1>(p_desc__mode), reduce_bool<1>(p_desc__wr__beats))), logic_and<1>(reduce_bool<1>(p_desc__mode), ne_uu<1>(p_desc__wr__beats, p_desc__rd__beats)));
	// cells $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:359$logic_and$1269 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:359$ne$1268 $flatten\s.$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:359$eq$1267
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
	// cells $flatten\s.$procmux$3230 $flatten\s.$procmux$3236 $flatten\s.$procmux$3242 $flatten\s.$procmux$3248 $flatten\s.$procmux$3254 $flatten\s.$procmux$3260 $flatten\s.$procmux$3266 $flatten\s.$procmux$3272
	p_s_2e_roff = (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1131__Y ? p_s_2e_idoff_5b_7_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1130__Y ? p_s_2e_idoff_5b_6_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1129__Y ? p_s_2e_idoff_5b_5_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1128__Y ? p_s_2e_idoff_5b_4_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1127__Y ? p_s_2e_idoff_5b_3_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1126__Y ? p_s_2e_idoff_5b_2_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1125__Y ? p_s_2e_idoff_5b_1_5d_.curr : (i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_277_24_eq_24_1124__Y ? p_s_2e_idoff_5b_0_5d_.curr : value<11>{0u}))))))));
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:363.29-363.31
	// memory \s.wq read port 0
	auto tmp_67 = memory_index(p_s_2e_wq__rp.curr, 0, 8);
	CXXRTL_ASSERT(tmp_67.valid && "out of bounds read");
	if(tmp_67.valid) {
		value<21> tmp_68 = memory_p_s_2e_wq[tmp_67.index];
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA = tmp_68;
	} else {
		i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA = value<21> {};
	}
	// \src: hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:205.25-205.29
	// memory \s.d_wn read port 4
	auto tmp_69 = memory_index(p_c_2e_c__idx, 0, 64);
	CXXRTL_ASSERT(tmp_69.valid && "out of bounds read");
	if(tmp_69.valid) {
		value<12> tmp_70 = memory_p_s_2e_d__wn[tmp_69.index];
		value<12>() = tmp_70;
	} else {
		value<12>() = value<12> {};
	}
	// connection
	p_s_2e_c__wr__beats = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_205_24_memrd_24_1082_24__5c_d__wn__DATA;
	// connection
	p_s_2e_m__wdata = p_s_2e_wf__head.slice<255,0>().val();
	// connection
	p_s_2e_err = p_s_2e_err__w.curr.concat(p_s_2e_err__r.curr).val();
	// connection
	p_s_2e_wq__head = i_flatten_5c_s_2e__24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_363_24_memrd_24_1276_24__5c_wq__DATA;
}

CXXRTL_EXTREMELY_COLD
void p_eml__b2__channel::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "eml_b2_channel", metadata_map({
			{ "dynports", INT64_C(1) },
			{ "top", UINT64_C(1) },
			{ "src", "hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:150.1-249.10" },
		}), std::move(cell_attrs));
		scopes->add(path, "c", "eml_tile_consumer_standin", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000seml_tile_consumer_standin\000src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:19.1-148.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:239.60-246.96\000");
		scopes->add(path, "s", "eml_hbm2_pingpong_streamer", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000seml_hbm2_pingpong_streamer\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:85.1-436.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:221.92-237.65\000");
		scopes->add(path, "s rbuf col[3].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:33.1-67.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:80.40-81.83\000");
		scopes->add(path, "s rbuf col[2].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:33.1-67.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:80.40-81.83\000");
		scopes->add(path, "s rbuf col[1].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:33.1-67.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:80.40-81.83\000");
		scopes->add(path, "s rbuf col[0].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:33.1-67.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:80.40-81.83\000");
		scopes->add(path, "s rbuf", "b2_pingpong_buf", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_pingpong_buf\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:69.1-83.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:211.41-212.78\000");
		scopes->add(path, "s wbuf col[3].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:33.1-67.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:80.40-81.83\000");
		scopes->add(path, "s wbuf col[2].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:33.1-67.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:80.40-81.83\000");
		scopes->add(path, "s wbuf col[1].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:33.1-67.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:80.40-81.83\000");
		scopes->add(path, "s wbuf col[0].u", "b2_uram_sdp", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_uram_sdp\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:33.1-67.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:80.40-81.83\000");
		scopes->add(path, "s wbuf", "b2_pingpong_buf", "dynports\000i\000\000\000\000\000\000\000\001hdlname\000sb2_pingpong_buf\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:69.1-83.10\000", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:216.41-217.81\000");
	}
	if (items) {
		items->add(path, "c clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:22.26-22.29\000", debug_alias(), p_clk);
		items->add(path, "c rst", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:23.26-23.29\000", debug_alias(), p_rst);
		items->add(path, "c start", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:24.26-24.31\000", debug_eval_outline, p_launch);
		items->add(path, "c n_tiles", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:25.26-25.33\000", debug_alias(), p_command__tiles);
		items->add(path, "c cfg_cpb", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:26.26-26.33\000", debug_alias(), p_cfg__cpb);
		items->add(path, "c c_idx", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:27.26-27.31\000", debug_eval_outline, p_c_2e_c__idx);
		items->add(path, "c c_mode", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:28.26-28.32\000", debug_eval_outline, p_s_2e_c__mode);
		items->add(path, "c c_rd_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:29.26-29.36\000", debug_eval_outline, p_s_2e_c__rd__beats);
		items->add(path, "c c_wr_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:30.26-30.36\000", debug_eval_outline, p_s_2e_c__wr__beats);
		items->add(path, "c rb_full", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:31.26-31.33\000", debug_eval_outline, p_s_2e_rb__full);
		items->add(path, "c wb_free", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:32.26-32.33\000", debug_eval_outline, p_s_2e_wb__free);
		items->add(path, "c c_start", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:33.26-33.33\000", p_c_2e_c__start, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_start_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:34.26-34.35\000", p_c_2e_c__start__h, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_done", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:35.26-35.32\000", p_c_2e_c__done, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_done_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:36.26-36.34\000", p_c_2e_c__done__h, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_re", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:37.26-37.30\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "c c_ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:38.26-38.30\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "c c_rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:39.26-39.30\000", debug_eval_outline, p_s_2e_rbuf_2e_rd);
		items->add(path, "c c_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:40.26-40.30\000", p_c_2e_c__we, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:41.26-41.30\000", p_c_2e_c__wa, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c c_wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:42.26-42.30\000", p_c_2e_c__wd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c obs_valid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:43.26-43.35\000", p_c_2e_obs__valid, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c obs_tile", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:44.26-44.34\000", p_c_2e_obs__tile, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c obs_beat", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:45.26-45.34\000", p_c_2e_obs__beat, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c obs_data", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:46.26-46.34\000", p_c_2e_obs__data, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c tiles_done", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:47.26-47.36\000", p_c_2e_tiles__done, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n_busy", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:48.26-48.32\000", p_c_2e_n__busy, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n_switch", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:49.26-49.34\000", p_c_2e_n__switch, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n_stall_r", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:50.26-50.35\000", p_c_2e_n__stall__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n_stall_w", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:51.26-51.35\000", p_c_2e_n__stall__w, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n_warmup", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:52.26-52.34\000", p_c_2e_n__warmup, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c running", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:54.18-54.25\000", p_c_2e_running, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c act", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:54.27-54.30\000", p_c_2e_act, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c h", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:54.32-54.33\000", p_c_2e_h, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c warm", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:54.35-54.39\000", p_c_2e_warm, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c t", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:55.18-55.19\000", p_c_2e_t, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c ti", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:56.18-56.20\000", p_c_2e_ti, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c k", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:57.18-57.19\000", p_c_2e_k, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c n", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:57.21-57.22\000", p_c_2e_n, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c md", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:58.18-58.20\000", p_c_2e_md, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c cc", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:59.18-59.20\000", p_c_2e_cc, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c p1", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.18-61.20\000", p_c_2e_p1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c p2", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.22-61.24\000", p_c_2e_p2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c h1", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.26-61.28\000", p_c_2e_h1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c h2", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.30-61.32\000", p_c_2e_h2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c z1", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.34-61.36\000", p_c_2e_z1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c z2", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:61.38-61.40\000", p_c_2e_z2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c m1", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:62.18-62.20\000", p_c_2e_m1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c m2", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:62.22-62.24\000", p_c_2e_m2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c k1", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:63.18-63.20\000", p_c_2e_k1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c k2", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:63.22-63.24\000", p_c_2e_k2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c t1", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:64.18-64.20\000", p_c_2e_t1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c t2", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:64.22-64.24\000", p_c_2e_t2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c th", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:67.12-67.14\000", debug_eval_outline, p_c_2e_th);
		items->add(path, "c can", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:68.12-68.15\000", debug_eval_outline, p_c_2e_can);
		items->add(path, "c empty", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:70.12-70.17\000", debug_eval_outline, p_c_2e_empty);
		items->add(path, "c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$761.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:78.30-78.30\000", p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$761.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:79.24-79.25\000", p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_spill$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$761.j", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:80.17-80.18\000", p_c_2e_f__spill_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_761_2e_j, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:86.29-86.29\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:87.24-87.25\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.j", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:88.17-88.18\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_j, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.w", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.20-89.21\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_w, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.m", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.23-89.24\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_m, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.v", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.26-89.27\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_v, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.g", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.29-89.30\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_g, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.ag", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.32-89.34\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_ag, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.m1_", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.36-89.39\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_m1__, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.v1_", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.41-89.44\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_v1__, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c f_step$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:142$762.w1_", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:89.46-89.49\000", p_c_2e_f__step_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_142_24_762_2e_w1__, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$763.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_763_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$763.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_763_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$764.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_764_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$764.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_764_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$765.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_765_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$765.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_765_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$766.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_766_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$766.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_766_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$767.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_767_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:94$767.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_94_24_767_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$768.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_768_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:95$768.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_95_24_768_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$769.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_769_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$769.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_769_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$770.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:74.24-74.24\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_770_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c sra$func$hardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:96$770.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:75.22-75.23\000", p_c_2e_sra_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_eml__b2__channel_2e_v_3a_96_24_770_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:96.30-96.33\000", debug_alias(), p_clk);
		items->add(path, "s rst", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:97.30-97.33\000", debug_alias(), p_rst);
		items->add(path, "s desc_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:99.30-99.37\000", debug_alias(), p_desc__we);
		items->add(path, "s desc_idx", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:100.30-100.38\000", debug_alias(), p_desc__idx);
		items->add(path, "s desc_rd_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:101.30-101.42\000", debug_alias(), p_desc__rd__addr);
		items->add(path, "s desc_rd_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:102.30-102.43\000", debug_alias(), p_desc__rd__beats);
		items->add(path, "s desc_wr_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:103.30-103.42\000", debug_alias(), p_desc__wr__addr);
		items->add(path, "s desc_wr_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:104.30-104.43\000", debug_alias(), p_desc__wr__beats);
		items->add(path, "s desc_mode", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:105.30-105.39\000", debug_alias(), p_desc__mode);
		items->add(path, "s desc_fence", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:106.30-106.40\000", debug_alias(), p_desc__fence);
		items->add(path, "s start", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:107.30-107.35\000", debug_eval_outline, p_launch);
		items->add(path, "s n_tiles", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:108.30-108.37\000", debug_alias(), p_command__tiles);
		items->add(path, "s cfg_max_len", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:109.30-109.41\000", debug_alias(), p_cfg__max__len);
		items->add(path, "s run", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:110.30-110.33\000", p_s_2e_run, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s flushed", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:111.30-111.37\000", debug_eval_outline, p_s_2e_flushed);
		items->add(path, "s c_idx", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:113.30-113.35\000", debug_eval_outline, p_c_2e_c__idx);
		items->add(path, "s c_mode", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:114.30-114.36\000", debug_eval_outline, p_s_2e_c__mode);
		items->add(path, "s c_rd_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:115.30-115.40\000", debug_eval_outline, p_s_2e_c__rd__beats);
		items->add(path, "s c_wr_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:116.30-116.40\000", debug_eval_outline, p_s_2e_c__wr__beats);
		items->add(path, "s rb_full", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:117.30-117.37\000", debug_eval_outline, p_s_2e_rb__full);
		items->add(path, "s wb_free", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:118.30-118.37\000", debug_eval_outline, p_s_2e_wb__free);
		items->add(path, "s c_start", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:119.30-119.37\000", debug_alias(), p_c_2e_c__start);
		items->add(path, "s c_start_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:120.30-120.39\000", debug_alias(), p_c_2e_c__start__h);
		items->add(path, "s c_done", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:121.30-121.36\000", debug_alias(), p_c_2e_c__done);
		items->add(path, "s c_done_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:122.30-122.38\000", debug_alias(), p_c_2e_c__done__h);
		items->add(path, "s c_re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:123.30-123.34\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s c_ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:124.30-124.34\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s c_rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:125.30-125.34\000", debug_eval_outline, p_s_2e_rbuf_2e_rd);
		items->add(path, "s c_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:126.30-126.34\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s c_wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:127.30-127.34\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s c_wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:128.30-128.34\000", debug_alias(), p_c_2e_c__wd);
		items->add(path, "s m_arid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:130.30-130.36\000", p_s_2e_m__arid, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s m_araddr", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:131.30-131.38\000", p_s_2e_m__araddr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s m_arlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:132.30-132.37\000", p_s_2e_m__arlen, 0, debug_item::DRIVEN_SYNC);
		static const value<3> const_p_s_2e_m__arsize = value<3>{0x5u};
		items->add(path, "s m_arsize", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:133.30-133.38\000", const_p_s_2e_m__arsize);
		static const value<2> const_p_s_2e_m__arburst = value<2>{0x1u};
		items->add(path, "s m_arburst", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:134.30-134.39\000", const_p_s_2e_m__arburst);
		items->add(path, "s m_arvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:135.30-135.39\000", p_s_2e_m__arvalid, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s m_arready", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:136.30-136.39\000", debug_alias(), p_m__arready);
		items->add(path, "s m_rid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:137.30-137.35\000", debug_alias(), p_m__rid);
		items->add(path, "s m_rdata", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:138.30-138.37\000", debug_alias(), p_m__rdata);
		items->add(path, "s m_rresp", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:139.30-139.37\000", debug_alias(), p_m__rresp);
		items->add(path, "s m_rlast", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:140.30-140.37\000", debug_alias(), p_m__rlast);
		items->add(path, "s m_rvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:141.30-141.38\000", debug_alias(), p_m__rvalid);
		static const value<1> const_p_s_2e_m__rready = value<1>{0x1u};
		items->add(path, "s m_rready", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:142.30-142.38\000", const_p_s_2e_m__rready);
		static const value<3> const_p_s_2e_m__awid = value<3>{0u};
		items->add(path, "s m_awid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:144.30-144.36\000", const_p_s_2e_m__awid);
		items->add(path, "s m_awaddr", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:145.30-145.38\000", p_s_2e_m__awaddr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s m_awlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:146.30-146.37\000", p_s_2e_m__awlen, 0, debug_item::DRIVEN_SYNC);
		static const value<3> const_p_s_2e_m__awsize = value<3>{0x5u};
		items->add(path, "s m_awsize", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:147.30-147.38\000", const_p_s_2e_m__awsize);
		static const value<2> const_p_s_2e_m__awburst = value<2>{0x1u};
		items->add(path, "s m_awburst", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:148.30-148.39\000", const_p_s_2e_m__awburst);
		items->add(path, "s m_awvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:149.30-149.39\000", p_s_2e_m__awvalid, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s m_awready", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:150.30-150.39\000", debug_alias(), p_m__awready);
		items->add(path, "s m_wdata", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:151.30-151.37\000", debug_eval_outline, p_s_2e_m__wdata);
		static const value<32> const_p_s_2e_m__wstrb = value<32>{0xffffffffu};
		items->add(path, "s m_wstrb", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:152.31-152.38\000", const_p_s_2e_m__wstrb);
		items->add(path, "s m_wlast", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:153.30-153.37\000", debug_eval_outline, p_s_2e_m__wlast);
		items->add(path, "s m_wvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:154.30-154.38\000", debug_eval_outline, p_s_2e_m__wvalid);
		items->add(path, "s m_wready", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:155.30-155.38\000", debug_alias(), p_m__wready);
		items->add(path, "s m_bid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:156.30-156.35\000", debug_alias(), p_m__bid);
		items->add(path, "s m_bresp", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:157.30-157.37\000", debug_alias(), p_m__bresp);
		items->add(path, "s m_bvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:158.30-158.38\000", debug_alias(), p_m__bvalid);
		static const value<1> const_p_s_2e_m__bready = value<1>{0x1u};
		items->add(path, "s m_bready", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:159.30-159.38\000", const_p_s_2e_m__bready);
		items->add(path, "s err", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:161.30-161.33\000", debug_eval_outline, p_s_2e_err);
		items->add(path, "s max_rd_out", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:162.30-162.40\000", p_s_2e_max__rd__out, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s err_r", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:168.15-168.20\000", p_s_2e_err__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s err_w", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:168.22-168.27\000", p_s_2e_err__w, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s read_end", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:189.17-189.25\000", debug_eval_outline, p_s_2e_read__end);
		items->add(path, "s write_end", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:190.17-190.26\000", debug_eval_outline, p_s_2e_write__end);
		items->add(path, "s invalid_desc", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:191.10-191.22\000", debug_eval_outline, p_s_2e_invalid__desc);
		items->add(path, "s rw_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:208.19-208.24\000", p_s_2e_rw__we, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rw_wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:209.19-209.24\000", p_s_2e_rw__wa, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rw_wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:210.19-210.24\000", p_s_2e_rw__wd, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wb_re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:213.19-213.24\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wb_ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:214.19-214.24\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wb_rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:215.19-215.24\000", debug_eval_outline, p_s_2e_wbuf_2e_rd);
		items->add(path, "s cap", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:220.16-220.19\000", debug_eval_outline, p_s_2e_cap);
		items->add(path, "s r_tile", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:234.19-234.25\000", p_s_2e_r__tile, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_act", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:235.19-235.24\000", p_s_2e_r__act, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:235.26-235.29\000", p_s_2e_r__h, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:236.19-236.25\000", p_s_2e_r__addr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_rem", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:237.19-237.24\000", p_s_2e_r__rem, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_off", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:238.19-238.24\000", p_s_2e_r__off, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rbs", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:239.19-239.22\000", p_s_2e_rbs, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idbusy", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:242.19-242.25\000", p_s_2e_idbusy, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idh", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:243.19-243.22\000", p_s_2e_idh, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s w_tile", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:247.19-247.25\000", p_s_2e_w__tile, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s w_act", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:248.19-248.24\000", p_s_2e_w__act, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s aw_cnt", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:249.19-249.25\000", p_s_2e_aw__cnt, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s b_cnt", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:249.27-249.32\000", p_s_2e_b__cnt, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s aw_accepted", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:249.34-249.45\000", p_s_2e_aw__accepted, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wlast_accepted", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:249.47-249.61\000", p_s_2e_wlast__accepted, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rti", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:251.19-251.22\000", debug_eval_outline, p_s_2e_rti);
		items->add(path, "s rhn", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:252.19-252.22\000", debug_eval_outline, p_s_2e_rhn);
		static const value<1> const_p_s_2e_fence__ok = value<1>{0x1u};
		items->add(path, "s fence_ok", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:253.19-253.27\000", const_p_s_2e_fence__ok);
		items->add(path, "s r_start", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:254.19-254.26\000", debug_eval_outline, p_s_2e_r__start);
		items->add(path, "s rlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256.19-256.23\000", debug_eval_outline, p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result);
		items->add(path, "s fid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:258.19-258.22\000", debug_eval_outline, p_s_2e_fid);
		items->add(path, "s fany", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:259.19-259.23\000", debug_eval_outline, p_s_2e_fany);
		items->add(path, "s nbusy", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:260.19-260.24\000", debug_eval_outline, p_s_2e_nbusy);
		static const value<32> const_p_s_2e_i = value<32>{0x8u};
		items->add(path, "s i", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:261.13-261.14\000", const_p_s_2e_i);
		static const value<32> const_p_s_2e_iq = value<32>{0x8u};
		items->add(path, "s iq", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:261.16-261.18\000", const_p_s_2e_iq);
		items->add(path, "s ir", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:261.20-261.22\000", p_s_2e_ir, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s iw", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:261.24-261.26\000", p_s_2e_iw, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s r_issue", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:268.10-268.17\000", debug_eval_outline, p_s_2e_r__issue);
		items->add(path, "s valid_rid", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:269.10-269.19\000", debug_eval_outline, p_s_2e_valid__rid);
		items->add(path, "s rh", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:272.19-272.21\000", debug_eval_outline, p_s_2e_rh);
		items->add(path, "s roff", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:273.19-273.23\000", debug_eval_outline, p_s_2e_roff);
		items->add(path, "s w_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:333.19-333.22\000", p_s_2e_w__h, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s w_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:334.19-334.25\000", p_s_2e_w__addr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s w_rem", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:335.19-335.24\000", p_s_2e_w__rem, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s w_off", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:336.19-336.24\000", p_s_2e_w__off, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wbs", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:337.19-337.22\000", p_s_2e_wbs, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wq_wp", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:341.19-341.24\000", p_s_2e_wq__wp, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wq_rp", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:341.26-341.31\000", p_s_2e_wq__rp, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wq_n", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:342.19-342.23\000", p_s_2e_wq__n, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s cl", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:344.19-344.21\000", p_s_2e_cl, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s coff", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:345.19-345.23\000", p_s_2e_coff, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s ch", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:346.19-346.21\000", p_s_2e_ch, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s ctl", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:346.23-346.26\000", p_s_2e_ctl, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s v1", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:347.19-347.21\000", p_s_2e_v1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s v2", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:347.23-347.25\000", p_s_2e_v2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s l1", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:347.27-347.29\000", p_s_2e_l1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s l2", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:347.31-347.33\000", p_s_2e_l2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wf_wp", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:350.19-350.24\000", p_s_2e_wf__wp, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wf_rp", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:350.26-350.31\000", p_s_2e_wf__rp, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wf_n", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:351.19-351.23\000", p_s_2e_wf__n, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wti", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:353.19-353.22\000", debug_eval_outline, p_s_2e_wti);
		items->add(path, "s whn", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:354.19-354.22\000", debug_eval_outline, p_s_2e_whn);
		items->add(path, "s w_start", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:355.19-355.26\000", debug_eval_outline, p_s_2e_w__start);
		items->add(path, "s wlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356.19-356.23\000", debug_eval_outline, p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_989_2e__24_result);
		items->add(path, "s w_out", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:357.19-357.24\000", debug_eval_outline, p_s_2e_w__out);
		items->add(path, "s w_issue", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:358.19-358.26\000", debug_eval_outline, p_s_2e_w__issue);
		items->add(path, "s wq_pop", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:359.19-359.25\000", debug_eval_outline, p_s_2e_wq__pop);
		items->add(path, "s wf_pop", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:362.19-362.25\000", debug_eval_outline, p_s_2e_wf__pop);
		items->add(path, "s wq_head", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:363.19-363.26\000", debug_eval_outline, p_s_2e_wq__head);
		items->add(path, "s wf_head", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:427.17-427.24\000", debug_eval_outline, p_s_2e_wf__head);
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256$988.$result", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:221.24-221.24\000", debug_eval_outline, p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_988_2e__24_result);
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356$989.$result", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:221.24-221.24\000", debug_eval_outline, p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_989_2e__24_result);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e__24_result = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256$990.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:221.24-221.24\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e__24_result);
		static const value<12> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e_rem = value<12>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256$990.rem", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:222.22-222.25\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e_rem);
		static const value<7> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e_line__beat = value<7>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256$990.line_beat", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:223.25-223.34\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e_line__beat);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e_mx = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256$990.mx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:224.21-224.23\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e_mx);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e_a = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256$990.a", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:225.19-225.20\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e_a);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e_b = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:256$990.b", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:225.22-225.23\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_256_24_990_2e_b);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e__24_result = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356$991.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:221.24-221.24\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e__24_result);
		static const value<12> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e_rem = value<12>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356$991.rem", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:222.22-222.25\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e_rem);
		static const value<7> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e_line__beat = value<7>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356$991.line_beat", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:223.25-223.34\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e_line__beat);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e_mx = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356$991.mx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:224.21-224.23\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e_mx);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e_a = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356$991.a", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:225.19-225.20\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e_a);
		static const value<8> const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e_b = value<8>{0u};
		items->add(path, "s blen$func$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:356$991.b", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:225.22-225.23\000", const_p_s_2e_blen_24_func_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_356_24_991_2e_b);
		items->add(path, "s beats_left[0]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25\000", p_s_2e_beats__left_5b_0_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s beats_left[1]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25\000", p_s_2e_beats__left_5b_1_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s beats_left[2]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25\000", p_s_2e_beats__left_5b_2_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s beats_left[3]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25\000", p_s_2e_beats__left_5b_3_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s beats_left[4]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25\000", p_s_2e_beats__left_5b_4_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s beats_left[5]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25\000", p_s_2e_beats__left_5b_5_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s beats_left[6]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25\000", p_s_2e_beats__left_5b_6_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s beats_left[7]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:270.15-270.25\000", p_s_2e_beats__left_5b_7_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[0]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24\000", p_s_2e_idoff_5b_0_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[1]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24\000", p_s_2e_idoff_5b_1_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[2]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24\000", p_s_2e_idoff_5b_2_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[3]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24\000", p_s_2e_idoff_5b_3_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[4]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24\000", p_s_2e_idoff_5b_4_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[5]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24\000", p_s_2e_idoff_5b_5_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[6]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24\000", p_s_2e_idoff_5b_6_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s idoff[7]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:244.19-244.24\000", p_s_2e_idoff_5b_7_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rneed[0]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:240.19-240.24\000", p_s_2e_rneed_5b_0_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rneed[1]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:240.19-240.24\000", p_s_2e_rneed_5b_1_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rgot[0]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:241.19-241.23\000", p_s_2e_rgot_5b_0_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rgot[1]", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:241.19-241.23\000", p_s_2e_rgot_5b_1_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$mem2reg_rd$\\beats_left$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:314$992_ADDR", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:314.48-314.58\000", i_flatten_5c_s_2e__24_mem2reg__rd_24__5c_beats__left_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_314_24_992__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$mem2reg_rd$\\beats_left$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:314$992_DATA", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:314.48-314.58\000", i_flatten_5c_s_2e__24_mem2reg__rd_24__5c_beats__left_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_314_24_992__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_ra$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198$993_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.9-198.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_ra$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198$993_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.9-198.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_ra$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198$993_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.9-198.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__ra_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_993__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_rn$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198$994_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.42-198.92\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_rn$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198$994_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.42-198.92\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_rn$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198$994_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:198.42-198.92\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__rn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_198_24_994__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wa$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199$995_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.9-199.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wa$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199$995_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.9-199.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wa$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199$995_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.9-199.39\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wa_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_995__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wn$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199$996_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.42-199.92\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wn$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199$996_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.42-199.92\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_wn$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199$996_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:199.42-199.92\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__wn_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_199_24_996__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_bad$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:200$997_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:200.9-200.40\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_bad$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:200$997_DATA", "single_bit_vector\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:200.9-200.40\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_bad$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:200$997_EN", "single_bit_vector\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:200.9-200.40\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__bad_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_200_24_997__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_md$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201$998_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.9-201.36\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_md$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201$998_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.9-201.36\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_md$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201$998_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.9-201.36\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__md_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_998__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_fe$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201$999_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.42-201.70\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_fe$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201$999_DATA", "single_bit_vector\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.42-201.70\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\d_fe$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201$999_EN", "single_bit_vector\000u\000\000\000\000\000\000\000\001src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:201.42-201.70\000", i_flatten_5c_s_2e__24_memwr_24__5c_d__fe_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_201_24_999__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wq$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386$1000_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386.17-386.83\000", i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wq$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386$1000_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386.17-386.83\000", i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wq$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386$1000_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:386.17-386.83\000", i_flatten_5c_s_2e__24_memwr_24__5c_wq_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_386_24_1000__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wf$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404$1001_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404.27-404.51\000", i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wf$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404$1001_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404.27-404.51\000", i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.$memwr$\\wf$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404$1001_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:404.27-404.51\000", i_flatten_5c_s_2e__24_memwr_24__5c_wf_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_404_24_1001__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[3].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s rbuf col[3].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28\000", debug_alias(), p_s_2e_rw__we);
		items->add(path, "s rbuf col[3].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:36.26-36.28\000", debug_alias(), p_s_2e_rw__wa);
		items->add(path, "s rbuf col[3].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28\000", debug_eval_outline, p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_wd);
		items->add(path, "s rbuf col[3].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:38.26-38.28\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s rbuf col[3].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:39.26-39.28\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s rbuf col[3].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:40.26-40.28\000", debug_alias(), p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe);
		items->add(path, "s rbuf col[3].u rd_pipe", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24\000", p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[3].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18\000", p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[2].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s rbuf col[2].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28\000", debug_alias(), p_s_2e_rw__we);
		items->add(path, "s rbuf col[2].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:36.26-36.28\000", debug_alias(), p_s_2e_rw__wa);
		items->add(path, "s rbuf col[2].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28\000", debug_eval_outline, p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_wd);
		items->add(path, "s rbuf col[2].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:38.26-38.28\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s rbuf col[2].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:39.26-39.28\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s rbuf col[2].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:40.26-40.28\000", debug_alias(), p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe);
		items->add(path, "s rbuf col[2].u rd_pipe", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24\000", p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[2].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18\000", p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[1].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s rbuf col[1].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28\000", debug_alias(), p_s_2e_rw__we);
		items->add(path, "s rbuf col[1].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:36.26-36.28\000", debug_alias(), p_s_2e_rw__wa);
		items->add(path, "s rbuf col[1].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28\000", debug_eval_outline, p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_wd);
		items->add(path, "s rbuf col[1].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:38.26-38.28\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s rbuf col[1].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:39.26-39.28\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s rbuf col[1].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:40.26-40.28\000", debug_alias(), p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe);
		items->add(path, "s rbuf col[1].u rd_pipe", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24\000", p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[1].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18\000", p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[0].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s rbuf col[0].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28\000", debug_alias(), p_s_2e_rw__we);
		items->add(path, "s rbuf col[0].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:36.26-36.28\000", debug_alias(), p_s_2e_rw__wa);
		items->add(path, "s rbuf col[0].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28\000", debug_eval_outline, p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_wd);
		items->add(path, "s rbuf col[0].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:38.26-38.28\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s rbuf col[0].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:39.26-39.28\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s rbuf col[0].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:40.26-40.28\000", debug_alias(), p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe);
		items->add(path, "s rbuf col[0].u rd_pipe", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24\000", p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf col[0].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18\000", p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\rbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_rbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s rbuf rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:76.26-76.28\000", debug_eval_outline, p_s_2e_rbuf_2e_rd);
		items->add(path, "s rbuf ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:75.26-75.28\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "s rbuf re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:74.26-74.28\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "s rbuf wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:73.26-73.28\000", debug_alias(), p_s_2e_rw__wd);
		items->add(path, "s rbuf wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:72.26-72.28\000", debug_alias(), p_s_2e_rw__wa);
		items->add(path, "s rbuf we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:71.26-71.28\000", debug_alias(), p_s_2e_rw__we);
		items->add(path, "s rbuf clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:70.26-70.29\000", debug_alias(), p_clk);
		items->add(path, "s wbuf col[3].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s wbuf col[3].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s wbuf col[3].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:36.26-36.28\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s wbuf col[3].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28\000", debug_eval_outline, p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_wd);
		items->add(path, "s wbuf col[3].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:38.26-38.28\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wbuf col[3].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:39.26-39.28\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wbuf col[3].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:40.26-40.28\000", debug_alias(), p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe);
		items->add(path, "s wbuf col[3].u rd_pipe", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24\000", p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_rd__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[3].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18\000", p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[3].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_3_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[2].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s wbuf col[2].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s wbuf col[2].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:36.26-36.28\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s wbuf col[2].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28\000", debug_eval_outline, p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_wd);
		items->add(path, "s wbuf col[2].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:38.26-38.28\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wbuf col[2].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:39.26-39.28\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wbuf col[2].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:40.26-40.28\000", debug_alias(), p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe);
		items->add(path, "s wbuf col[2].u rd_pipe", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24\000", p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_rd__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[2].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18\000", p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[2].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_2_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[1].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s wbuf col[1].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s wbuf col[1].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:36.26-36.28\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s wbuf col[1].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28\000", debug_eval_outline, p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_wd);
		items->add(path, "s wbuf col[1].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:38.26-38.28\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wbuf col[1].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:39.26-39.28\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wbuf col[1].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:40.26-40.28\000", debug_alias(), p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe);
		items->add(path, "s wbuf col[1].u rd_pipe", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24\000", p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_rd__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[1].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18\000", p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[1].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_1_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[0].u clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:34.26-34.29\000", debug_alias(), p_clk);
		items->add(path, "s wbuf col[0].u we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:35.26-35.28\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s wbuf col[0].u wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:36.26-36.28\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s wbuf col[0].u wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:37.26-37.28\000", debug_eval_outline, p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_wd);
		items->add(path, "s wbuf col[0].u re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:38.26-38.28\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wbuf col[0].u ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:39.26-39.28\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wbuf col[0].u rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:40.26-40.28\000", debug_alias(), p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe);
		items->add(path, "s wbuf col[0].u rd_pipe", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:57.17-57.24\000", p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_rd__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf col[0].u q", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:60.17-60.18\000", p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_q, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_ADDR", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_DATA", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "flatten\\s.\\wbuf.\\col[0].u.$memwr$\\mem$hardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62$752_EN", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:62.17-62.30\000", i_flatten_5c_s_2e__5c_wbuf_2e__5c_col_5b_0_5d__2e_u_2e__24_memwr_24__5c_mem_24_hardware_2f_eml__training_2f_b2__claude__hbm__streamer_2f_mutants_2f_no__fence_2e_v_3a_62_24_752__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "s wbuf rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:76.26-76.28\000", debug_eval_outline, p_s_2e_wbuf_2e_rd);
		items->add(path, "s wbuf ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:75.26-75.28\000", debug_eval_outline, p_s_2e_wb__ra);
		items->add(path, "s wbuf re", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:74.26-74.28\000", debug_eval_outline, p_s_2e_wb__re);
		items->add(path, "s wbuf wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:73.26-73.28\000", debug_alias(), p_c_2e_c__wd);
		items->add(path, "s wbuf wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:72.26-72.28\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "s wbuf we", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:71.26-71.28\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "s wbuf clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:70.26-70.29\000", debug_alias(), p_clk);
		items->add(path, "launch", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:219.10-219.16\000", debug_eval_outline, p_launch);
		items->add(path, "command_tiles", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:218.16-218.29\000", p_command__tiles, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "tiles_done", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:215.19-215.29\000", debug_alias(), p_c_2e_tiles__done);
		items->add(path, "c_wd", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:214.25-214.29\000", debug_alias(), p_c_2e_c__wd);
		items->add(path, "c_rd", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:214.19-214.23\000", debug_eval_outline, p_s_2e_rbuf_2e_rd);
		items->add(path, "flushed", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:213.74-213.81\000", debug_eval_outline, p_s_2e_flushed);
		items->add(path, "run", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:213.69-213.72\000", debug_alias(), p_s_2e_run);
		items->add(path, "c_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:213.63-213.67\000", debug_alias(), p_c_2e_c__we);
		items->add(path, "c_re", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:213.57-213.61\000", debug_eval_outline, p_c_2e_c__re);
		items->add(path, "c_done_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:213.47-213.55\000", debug_alias(), p_c_2e_c__done__h);
		items->add(path, "c_done", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:213.39-213.45\000", debug_alias(), p_c_2e_c__done);
		items->add(path, "c_start_h", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:213.28-213.37\000", debug_alias(), p_c_2e_c__start__h);
		items->add(path, "c_start", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:213.19-213.26\000", debug_alias(), p_c_2e_c__start);
		items->add(path, "c_wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:212.49-212.53\000", debug_alias(), p_c_2e_c__wa);
		items->add(path, "c_ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:212.43-212.47\000", debug_eval_outline, p_c_2e_c__ra);
		items->add(path, "c_wr_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:212.31-212.41\000", debug_eval_outline, p_s_2e_c__wr__beats);
		items->add(path, "c_rd_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:212.19-212.29\000", debug_eval_outline, p_s_2e_c__rd__beats);
		items->add(path, "wb_free", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:211.36-211.43\000", debug_eval_outline, p_s_2e_wb__free);
		items->add(path, "rb_full", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:211.27-211.34\000", debug_eval_outline, p_s_2e_rb__full);
		items->add(path, "c_mode", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:211.19-211.25\000", debug_eval_outline, p_s_2e_c__mode);
		items->add(path, "c_idx", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:210.19-210.24\000", debug_eval_outline, p_c_2e_c__idx);
		items->add(path, "n_warmup", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:208.30-208.38\000", p_n__warmup, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "n_stall_w", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:207.30-207.39\000", p_n__stall__w, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "n_stall_r", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:206.30-206.39\000", p_n__stall__r, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "n_switch", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:205.30-205.38\000", p_n__switch, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "n_busy", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:204.30-204.36\000", p_n__busy, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "max_rd_out", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:203.30-203.40\000", p_max__rd__out, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "err", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:202.30-202.33\000", p_err, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "obs_data", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:201.30-201.38\000", p_obs__data, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "obs_beat", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:200.30-200.38\000", p_obs__beat, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "obs_tile", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:199.30-199.38\000", p_obs__tile, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "obs_valid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:198.30-198.39\000", p_obs__valid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_bready", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:197.30-197.38\000", p_m__bready, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_bvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:196.30-196.38\000", p_m__bvalid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_bresp", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:195.30-195.37\000", p_m__bresp, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_bid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:194.30-194.35\000", p_m__bid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_wready", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:193.30-193.38\000", p_m__wready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_wvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:192.30-192.38\000", p_m__wvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_wlast", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:191.30-191.37\000", p_m__wlast, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_wstrb", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:190.31-190.38\000", p_m__wstrb, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_wdata", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:189.30-189.37\000", p_m__wdata, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awready", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:188.30-188.39\000", p_m__awready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_awvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:187.30-187.39\000", p_m__awvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awburst", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:186.30-186.39\000", p_m__awburst, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awsize", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:185.30-185.38\000", p_m__awsize, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:184.30-184.37\000", p_m__awlen, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awaddr", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:183.30-183.38\000", p_m__awaddr, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_awid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:182.30-182.36\000", p_m__awid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_rready", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:181.30-181.38\000", p_m__rready, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_rvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:180.30-180.38\000", p_m__rvalid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_rlast", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:179.30-179.37\000", p_m__rlast, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_rresp", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:178.30-178.37\000", p_m__rresp, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_rdata", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:177.30-177.37\000", p_m__rdata, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_rid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:176.30-176.35\000", p_m__rid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_arready", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:175.30-175.39\000", p_m__arready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_arvalid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:174.30-174.39\000", p_m__arvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_arburst", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:173.30-173.39\000", p_m__arburst, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_arsize", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:172.30-172.38\000", p_m__arsize, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_arlen", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:171.30-171.37\000", p_m__arlen, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_araddr", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:170.30-170.38\000", p_m__araddr, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_arid", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:169.30-169.36\000", p_m__arid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "done", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:168.30-168.34\000", p_done, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "cfg_cpb", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:167.30-167.37\000", p_cfg__cpb, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "cfg_max_len", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:166.30-166.41\000", p_cfg__max__len, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "n_tiles", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:165.30-165.37\000", p_n__tiles, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "start", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:164.30-164.35\000", p_start, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_fence", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:163.30-163.40\000", p_desc__fence, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_mode", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:162.30-162.39\000", p_desc__mode, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_wr_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:161.30-161.43\000", p_desc__wr__beats, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_wr_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:160.30-160.42\000", p_desc__wr__addr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_rd_beats", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:159.30-159.43\000", p_desc__rd__beats, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_rd_addr", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:158.30-158.42\000", p_desc__rd__addr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_idx", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:157.30-157.38\000", p_desc__idx, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "desc_we", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:156.30-156.37\000", p_desc__we, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rst", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:155.30-155.33\000", p_rst, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_training/b2_claude_hbm_streamer/eml_b2_channel.v:154.30-154.33\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "s d_ra", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:181.18-181.22\000", memory_p_s_2e_d__ra, 0);
		items->add(path, "s d_rn", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:182.18-182.22\000", memory_p_s_2e_d__rn, 0);
		items->add(path, "s d_wa", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:183.18-183.22\000", memory_p_s_2e_d__wa, 0);
		items->add(path, "s d_wn", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:184.18-184.22\000", memory_p_s_2e_d__wn, 0);
		items->add(path, "s d_md", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:185.18-185.22\000", memory_p_s_2e_d__md, 0);
		items->add(path, "s d_fe", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:186.18-186.22\000", memory_p_s_2e_d__fe, 0);
		items->add(path, "s d_bad", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:188.18-188.23\000", memory_p_s_2e_d__bad, 0);
		items->add(path, "s wq", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:340.19-340.21\000", memory_p_s_2e_wq, 0);
		items->add(path, "s wf", "src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:349.19-349.21\000", memory_p_s_2e_wf, 0);
		items->add(path, "s rbuf col[3].u mem", "cascade_height\000i\000\000\000\000\000\000\000\001ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66\000", memory_p_s_2e_rbuf_2e_col_5b_3_5d__2e_u_2e_mem, 0);
		items->add(path, "s rbuf col[2].u mem", "cascade_height\000i\000\000\000\000\000\000\000\001ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66\000", memory_p_s_2e_rbuf_2e_col_5b_2_5d__2e_u_2e_mem, 0);
		items->add(path, "s rbuf col[1].u mem", "cascade_height\000i\000\000\000\000\000\000\000\001ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66\000", memory_p_s_2e_rbuf_2e_col_5b_1_5d__2e_u_2e_mem, 0);
		items->add(path, "s rbuf col[0].u mem", "cascade_height\000i\000\000\000\000\000\000\000\001ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66\000", memory_p_s_2e_rbuf_2e_col_5b_0_5d__2e_u_2e_mem, 0);
		items->add(path, "s wbuf col[3].u mem", "cascade_height\000i\000\000\000\000\000\000\000\001ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66\000", memory_p_s_2e_wbuf_2e_col_5b_3_5d__2e_u_2e_mem, 0);
		items->add(path, "s wbuf col[2].u mem", "cascade_height\000i\000\000\000\000\000\000\000\001ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66\000", memory_p_s_2e_wbuf_2e_col_5b_2_5d__2e_u_2e_mem, 0);
		items->add(path, "s wbuf col[1].u mem", "cascade_height\000i\000\000\000\000\000\000\000\001ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66\000", memory_p_s_2e_wbuf_2e_col_5b_1_5d__2e_u_2e_mem, 0);
		items->add(path, "s wbuf col[0].u mem", "cascade_height\000i\000\000\000\000\000\000\000\001ram_style\000sultra\000src\000shardware/eml_training/b2_claude_hbm_streamer/mutants/no_fence.v:59.63-59.66\000", memory_p_s_2e_wbuf_2e_col_5b_0_5d__2e_u_2e_mem, 0);
	}
}

} // namespace cxxrtl_design

extern "C"
cxxrtl_toplevel cxxrtl_design_create() {
	return new _cxxrtl_toplevel { std::unique_ptr<cxxrtl_design::p_eml__b2__channel>(new cxxrtl_design::p_eml__b2__channel) };
}
