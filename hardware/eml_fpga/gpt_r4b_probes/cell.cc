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
// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:8.1-309.10
struct p_eml45__cell : public module {
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:57.51-57.52
	wire<128> p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:57.36-57.37
	wire<90> p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_v;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:57.21-57.21
	wire<7> p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:53.67-53.68
	wire<32> p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:53.56-53.57
	wire<15> p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:53.40-53.41
	wire<44> p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:53.21-53.21
	wire<44> p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:50.67-50.68
	wire<32> p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:50.56-50.57
	wire<15> p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:50.40-50.41
	wire<30> p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:50.22-50.22
	wire<30> p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.89-45.90
	wire<32> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.56-45.57
	wire<28> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.40-45.41
	wire<56> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.25-45.25
	wire<56> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.89-45.90
	wire<32> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.56-45.57
	wire<28> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.40-45.41
	wire<56> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.25-45.25
	wire<56> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.89-45.90
	wire<32> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.56-45.57
	wire<28> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.40-45.41
	wire<56> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.25-45.25
	wire<56> p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:42.67-42.68
	wire<32> p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:42.56-42.57
	wire<14> p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:42.40-42.41
	wire<55> p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:42.24-42.24
	wire<55> p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:40.67-40.68
	wire<32> p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:40.56-40.57
	wire<14> p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:40.40-40.41
	wire<55> p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:40.24-40.24
	wire<55> p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:28.67-28.68
	wire<32> p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:28.56-28.57
	wire<5> p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:28.40-28.41
	wire<38> p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:28.24-28.24
	wire<43> p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:26.67-26.68
	wire<32> p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:26.56-26.57
	wire<6> p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:26.40-26.41
	wire<38> p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:26.24-26.24
	wire<44> p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.67-36.68
	wire<32> p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.56-36.57
	wire<12> p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.40-36.41
	wire<37> p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.25-36.25
	wire<49> p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.67-36.68
	wire<32> p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.56-36.57
	wire<12> p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.40-36.41
	wire<37> p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.25-36.25
	wire<49> p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:34.67-34.68
	wire<32> p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:34.56-34.57
	wire<13> p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:34.40-34.41
	wire<37> p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:34.25-34.25
	wire<50> p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.67-32.68
	wire<32> p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.56-32.57
	wire<10> p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.40-32.41
	wire<21> p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.25-32.25
	wire<31> p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.67-32.68
	wire<32> p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.56-32.57
	wire<10> p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.40-32.41
	wire<21> p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.25-32.25
	wire<31> p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:30.67-30.68
	wire<32> p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_i;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:30.56-30.57
	wire<10> p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_y;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:30.40-30.41
	wire<10> p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:30.25-30.25
	wire<20> p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.75-289.79
	wire<1> p_eo18;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.69-289.73
	wire<1> p_un18;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.62-289.67
	wire<1> p_dom18;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.55-289.60
	wire<1> p_neg18;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.47-289.53
	wire<1> p_zero18;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.37-289.41
	wire<12> p_be18;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.12-289.17
	wire<90> p_nrm18;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.92-283.96
	wire<1> p_eo17;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.86-283.90
	wire<1> p_ez17;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.80-283.84
	wire<1> p_lz17;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.73-283.78
	wire<1> p_dom17;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.62-283.67
	wire<10> p_lsb17;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.45-283.50
	wire<1> p_neg17;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.37-283.43
	wire<1> p_zero17;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.27-283.31
	wire<90> p_mr17;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.11-283.14
	wire<7> p_p17;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.69-277.73
	wire<1> p_eo16;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.63-277.67
	wire<1> p_ez16;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.57-277.61
	wire<1> p_lz16;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.50-277.55
	wire<1> p_dom16;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.39-277.44
	wire<10> p_lsb16;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.22-277.27
	wire<1> p_neg16;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.12-277.16
	wire<90> p_mr16;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.57-273.61
	wire<1> p_eo15;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.51-273.55
	wire<1> p_ez15;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.45-273.49
	wire<1> p_lz15;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.38-273.43
	wire<1> p_dom15;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.27-273.32
	wire<10> p_lsb15;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.12-273.15
	wire<92> p_r15;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.64-267.68
	wire<1> p_eo14;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.58-267.62
	wire<1> p_ez14;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.52-267.56
	wire<1> p_lz14;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.45-267.50
	wire<1> p_dom14;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.34-267.39
	wire<10> p_lsb14;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.18-267.22
	wire<92> p_cc14;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.12-267.16
	wire<92> p_cs14;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.73-259.77
	wire<1> p_eo13;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.67-259.71
	wire<1> p_ez13;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.61-259.65
	wire<1> p_lz13;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.54-259.59
	wire<1> p_dom13;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.43-259.48
	wire<10> p_lsb13;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.25-259.31
	wire<90> p_lnyw13;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.18-259.23
	wire<90> p_nlw13;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.12-259.16
	wire<90> p_ew13;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.100-243.107
	wire<1> p_eover12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.91-243.98
	wire<1> p_ezero12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.80-243.85
	wire<10> p_lsb12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.64-243.68
	wire<7> p_sl12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.46-243.52
	wire<7> p_eshr12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.28-243.34
	wire<6> p_eshl12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.12-243.16
	wire<47> p_me12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:231.48-231.52
	wire<1> p_lz12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:231.41-231.46
	wire<1> p_dom12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:231.30-231.35
	wire<89> p_nls12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:231.12-231.17
	wire<84> p_lny12;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.84-228.88
	wire<1> p_lz11;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.77-228.82
	wire<1> p_dom11;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.66-228.71
	wire<89> p_nls11;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.48-228.53
	wire<32> p_c3__11;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.31-228.35
	wire<56> p_sq11;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.12-228.18
	wire<84> p_lsum11;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.119-214.123
	wire<1> p_lz10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.112-214.117
	wire<1> p_dom10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.101-214.106
	wire<89> p_nls10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.83-214.88
	wire<57> p_l1__10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.65-214.70
	wire<58> p_l2__10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.47-214.52
	wire<52> p_r2__10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.29-214.34
	wire<44> p_h3__10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.12-214.16
	wire<56> p_sq10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.141-207.144
	wire<1> p_lz9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.135-207.139
	wire<1> p_dom9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.125-207.129
	wire<89> p_nls9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.108-207.112
	wire<57> p_l1__9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.91-207.95
	wire<58> p_l2__9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.74-207.78
	wire<52> p_r2__9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.58-207.61
	wire<15> p_h__9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.41-207.45
	wire<30> p_h2__9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.24-207.28
	wire<56> p_sqc9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.18-207.22
	wire<56> p_sqb9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.12-207.16
	wire<56> p_sqa9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.79-201.82
	wire<1> p_lz8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.73-201.77
	wire<1> p_dom8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.63-201.67
	wire<89> p_nls8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.46-201.50
	wire<57> p_l1__8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.29-201.33
	wire<58> p_l2__8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.12-201.16
	wire<52> p_r2__8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.112-197.115
	wire<1> p_lz7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.106-197.110
	wire<1> p_dom7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.96-197.100
	wire<89> p_nls7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.79-197.83
	wire<57> p_l1__7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.62-197.66
	wire<58> p_l2__7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.45-197.49
	wire<14> p_d2__7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.28-197.32
	wire<41> p_r1__7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.12-197.15
	wire<55> p_rd7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.119-191.122
	wire<1> p_lz6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.113-191.117
	wire<1> p_dom6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.103-191.107
	wire<89> p_nls6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.86-191.90
	wire<57> p_l1__6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.69-191.73
	wire<58> p_l2__6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.52-191.56
	wire<14> p_d2__6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.35-191.39
	wire<41> p_r1__6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.18-191.22
	wire<55> p_pdb6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.12-191.16
	wire<55> p_pda6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.79-187.82
	wire<1> p_lz5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.73-187.77
	wire<1> p_dom5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.63-187.67
	wire<89> p_nls5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.46-187.50
	wire<57> p_l1__5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.29-187.33
	wire<41> p_r1__5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.12-187.16
	wire<72> p_r2q5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:180.62-180.65
	wire<1> p_lz4;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:180.56-180.60
	wire<1> p_dom4;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:180.46-180.50
	wire<89> p_nls4;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:180.29-180.33
	wire<57> p_l1__4;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:180.12-180.16
	wire<41> p_r1__4;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.79-170.82
	wire<1> p_lz3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.73-170.77
	wire<1> p_dom3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.63-170.67
	wire<89> p_nls3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.46-170.50
	wire<57> p_l1__3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.29-170.33
	wire<43> p_pyb3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.12-170.16
	wire<44> p_pya3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.68-164.71
	wire<1> p_lz2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.62-164.66
	wire<1> p_dom2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.54-164.60
	wire<1> p_epneg2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.46-164.48
	wire<38> p_y2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.29-164.33
	wire<56> p_nll2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.12-164.16
	wire<68> p_r1q2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:154.58-154.61
	wire<1> p_lz1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:154.52-154.56
	wire<1> p_dom1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:154.42-154.46
	wire<8> p_a1__1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:154.27-154.30
	wire<10> p_ep1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:154.13-154.15
	wire<38> p_y1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:137.47-137.54
	wire<1> p_eover11;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:137.38-137.45
	wire<1> p_ezero11;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:137.28-137.32
	wire<10> p_ee11;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:137.12-137.16
	wire<47> p_me11;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:134.43-134.48
	wire<1> p_big10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:134.37-134.41
	wire<1> p_sa10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:134.28-134.31
	wire<10> p_n10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:134.12-134.16
	wire<47> p_em10;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.78-125.82
	wire<1> p_big9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.73-125.76
	wire<1> p_sa9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.65-125.67
	wire<10> p_n9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.49-125.53
	wire<47> p_t1__9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.33-125.36
	wire<49> p_pc9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.28-125.31
	wire<49> p_pb9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.12-125.15
	wire<50> p_pa9;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:122.56-122.60
	wire<1> p_big8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:122.51-122.54
	wire<1> p_sa8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:122.43-122.45
	wire<10> p_n8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:122.27-122.31
	wire<47> p_t1__8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:122.12-122.14
	wire<48> p_w8;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.73-114.77
	wire<1> p_big7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.68-114.71
	wire<1> p_sa7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.60-114.62
	wire<10> p_n7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.44-114.48
	wire<47> p_t1__7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.28-114.31
	wire<27> p_ts7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.12-114.15
	wire<48> p_wp7;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.103-106.107
	wire<1> p_big6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.98-106.101
	wire<1> p_sa6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.90-106.92
	wire<10> p_n6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.74-106.78
	wire<28> p_sig6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.57-106.61
	wire<47> p_t2__6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.51-106.55
	wire<47> p_t1__6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.34-106.38
	wire<31> p_tsb6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.28-106.32
	wire<31> p_tsa6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.12-106.15
	wire<15> p_sq6;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.64-100.68
	wire<1> p_big5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.59-100.62
	wire<1> p_sa5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.51-100.53
	wire<10> p_n5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.35-100.39
	wire<28> p_sig5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.18-100.22
	wire<47> p_t2__5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.12-100.16
	wire<47> p_t1__5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:93.40-93.44
	wire<1> p_big4;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:93.35-93.38
	wire<1> p_sa4;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:93.27-93.29
	wire<10> p_n4;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:93.13-93.15
	wire<48> p_v4;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:89.59-89.63
	wire<1> p_big3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:89.54-89.57
	wire<1> p_sa3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:89.43-89.48
	wire<8> p_nabs3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:89.29-89.31
	wire<55> p_x3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:89.12-89.16
	wire<56> p_nlx3;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:86.44-86.48
	wire<1> p_big2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:86.39-86.42
	wire<1> p_sa2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:86.31-86.33
	wire<55> p_x2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:86.13-86.18
	wire<8> p_nabs2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:78.26-78.30
	wire<1> p_big1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:78.21-78.24
	wire<1> p_sa1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:78.13-78.15
	wire<55> p_x1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:9.73-9.82
	/*output*/ wire<1> p_underflow;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:9.63-9.71
	/*output*/ wire<1> p_overflow;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:9.56-9.61
	/*output*/ wire<1> p_gate0;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:9.37-9.43
	/*output*/ wire<45> p_result;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:8.46-8.47
	/*input*/ value<45> p_b;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:8.43-8.44
	/*input*/ value<45> p_a;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:8.25-8.28
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:300.13-300.17
	/*outline*/ value<36> p_frac;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:299.20-299.24
	/*outline*/ value<12> p_be19;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:298.13-298.15
	/*outline*/ value<38> p_q1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297.13-297.16
	/*outline*/ value<1> p_rup;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:296.13-296.14
	/*outline*/ value<37> p_q;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:276.13-276.17
	/*outline*/ value<92> p_rneg;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.63-266.65
	/*outline*/ value<92> p_cz;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.32-266.34
	/*outline*/ value<92> p_cy;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.13-266.15
	/*outline*/ value<92> p_cx;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:258.20-258.24
	/*outline*/ value<90> p_lnyx;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:257.20-257.24
	/*outline*/ value<90> p_nlsx;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:242.19-242.24
	/*outline*/ value<10> p_slraw;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:241.19-241.21
	/*outline*/ value<10> p_se;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:240.13-240.18
	/*outline*/ value<1> p_usehi;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:227.13-227.17
	/*outline*/ value<84> p_lsum;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:226.20-226.23
	/*outline*/ value<32> p_c3w;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:224.13-224.17
	/*outline*/ value<58> p_h3xk;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:223.13-223.18
	/*outline*/ value<58> p_h3x55;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:222.13-222.17
	/*outline*/ value<58> p_h3x5;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:221.13-221.16
	/*outline*/ value<58> p_h3x;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:206.13-206.15
	/*outline*/ value<15> p_hh;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:205.13-205.16
	/*outline*/ value<56> p_rtx;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:204.13-204.15
	/*outline*/ value<28> p_rt;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:200.13-200.16
	/*outline*/ value<64> p_r2w;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:190.13-190.16
	/*outline*/ value<55> p_r1x;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:186.12-186.16
	/*outline*/ value<9> p_idx2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:185.20-185.23
	/*outline*/ value<11> p_ix2;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:179.13-179.16
	/*outline*/ value<50> p_ycp;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:163.12-163.17
	/*outline*/ value<10> p_epabs;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:153.13-153.17
	/*outline*/ value<10> p_idx1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:152.13-152.15
	/*outline*/ value<38> p_yq;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:151.13-151.15
	/*outline*/ value<1> p_hi;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:150.13-150.15
	/*outline*/ value<36> p_fb;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:149.13-149.15
	/*outline*/ value<8> p_eb;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:148.13-148.17
	/*outline*/ value<1> p_bdom;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:147.13-147.16
	/*outline*/ value<8> p_eb0;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:146.13-146.15
	/*outline*/ value<1> p_sb;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:133.13-133.17
	/*outline*/ value<84> p_esum;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:115.13-115.17
	/*outline*/ value<41> p_tsum;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:92.13-92.15
	/*outline*/ value<57> p_rr;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:85.13-85.15
	/*outline*/ value<26> p_tq;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:84.13-84.15
	/*outline*/ value<13> p_xh;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:77.13-77.15
	/*outline*/ value<55> p_xr;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:76.13-76.16
	/*outline*/ value<8> p_rsh;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:75.13-75.15
	/*outline*/ value<55> p_xl;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:74.13-74.17
	/*outline*/ value<1> p_abig;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:73.13-73.15
	/*outline*/ value<37> p_ma;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:72.13-72.15
	/*outline*/ value<8> p_ea;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:71.13-71.15
	/*outline*/ value<1> p_sa;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:16.12-16.16
	memory<72> memory_p_rom2 { 512u };
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:15.12-15.16
	memory<68> memory_p_rom1 { 256u };
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:14.12-14.17
	memory<47> memory_p_t2tab { 1024u };
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:13.12-13.17
	memory<47> memory_p_t1tab { 1024u };
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:12.12-12.17
	memory<56> memory_p_nltab { 256u };

	p_eml45__cell(interior) {}
	p_eml45__cell() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u.commit(observer)) changed = true;
		if (p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_v.commit(observer)) changed = true;
		if (p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e__24_result.commit(observer)) changed = true;
		if (p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_i.commit(observer)) changed = true;
		if (p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_y.commit(observer)) changed = true;
		if (p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_x.commit(observer)) changed = true;
		if (p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result.commit(observer)) changed = true;
		if (p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_i.commit(observer)) changed = true;
		if (p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_y.commit(observer)) changed = true;
		if (p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_x.commit(observer)) changed = true;
		if (p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_i.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_y.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_x.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_i.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_y.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_x.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_i.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_y.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_x.commit(observer)) changed = true;
		if (p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result.commit(observer)) changed = true;
		if (p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_i.commit(observer)) changed = true;
		if (p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_y.commit(observer)) changed = true;
		if (p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_x.commit(observer)) changed = true;
		if (p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result.commit(observer)) changed = true;
		if (p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_i.commit(observer)) changed = true;
		if (p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_y.commit(observer)) changed = true;
		if (p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_x.commit(observer)) changed = true;
		if (p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result.commit(observer)) changed = true;
		if (p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_i.commit(observer)) changed = true;
		if (p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_y.commit(observer)) changed = true;
		if (p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_x.commit(observer)) changed = true;
		if (p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result.commit(observer)) changed = true;
		if (p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_i.commit(observer)) changed = true;
		if (p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_y.commit(observer)) changed = true;
		if (p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_x.commit(observer)) changed = true;
		if (p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result.commit(observer)) changed = true;
		if (p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_i.commit(observer)) changed = true;
		if (p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_y.commit(observer)) changed = true;
		if (p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_x.commit(observer)) changed = true;
		if (p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result.commit(observer)) changed = true;
		if (p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_i.commit(observer)) changed = true;
		if (p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_y.commit(observer)) changed = true;
		if (p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_x.commit(observer)) changed = true;
		if (p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result.commit(observer)) changed = true;
		if (p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_i.commit(observer)) changed = true;
		if (p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_y.commit(observer)) changed = true;
		if (p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_x.commit(observer)) changed = true;
		if (p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result.commit(observer)) changed = true;
		if (p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_i.commit(observer)) changed = true;
		if (p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_y.commit(observer)) changed = true;
		if (p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_x.commit(observer)) changed = true;
		if (p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result.commit(observer)) changed = true;
		if (p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_i.commit(observer)) changed = true;
		if (p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_y.commit(observer)) changed = true;
		if (p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_x.commit(observer)) changed = true;
		if (p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result.commit(observer)) changed = true;
		if (p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_i.commit(observer)) changed = true;
		if (p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_y.commit(observer)) changed = true;
		if (p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_x.commit(observer)) changed = true;
		if (p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result.commit(observer)) changed = true;
		if (p_eo18.commit(observer)) changed = true;
		if (p_un18.commit(observer)) changed = true;
		if (p_dom18.commit(observer)) changed = true;
		if (p_neg18.commit(observer)) changed = true;
		if (p_zero18.commit(observer)) changed = true;
		if (p_be18.commit(observer)) changed = true;
		if (p_nrm18.commit(observer)) changed = true;
		if (p_eo17.commit(observer)) changed = true;
		if (p_ez17.commit(observer)) changed = true;
		if (p_lz17.commit(observer)) changed = true;
		if (p_dom17.commit(observer)) changed = true;
		if (p_lsb17.commit(observer)) changed = true;
		if (p_neg17.commit(observer)) changed = true;
		if (p_zero17.commit(observer)) changed = true;
		if (p_mr17.commit(observer)) changed = true;
		if (p_p17.commit(observer)) changed = true;
		if (p_eo16.commit(observer)) changed = true;
		if (p_ez16.commit(observer)) changed = true;
		if (p_lz16.commit(observer)) changed = true;
		if (p_dom16.commit(observer)) changed = true;
		if (p_lsb16.commit(observer)) changed = true;
		if (p_neg16.commit(observer)) changed = true;
		if (p_mr16.commit(observer)) changed = true;
		if (p_eo15.commit(observer)) changed = true;
		if (p_ez15.commit(observer)) changed = true;
		if (p_lz15.commit(observer)) changed = true;
		if (p_dom15.commit(observer)) changed = true;
		if (p_lsb15.commit(observer)) changed = true;
		if (p_r15.commit(observer)) changed = true;
		if (p_eo14.commit(observer)) changed = true;
		if (p_ez14.commit(observer)) changed = true;
		if (p_lz14.commit(observer)) changed = true;
		if (p_dom14.commit(observer)) changed = true;
		if (p_lsb14.commit(observer)) changed = true;
		if (p_cc14.commit(observer)) changed = true;
		if (p_cs14.commit(observer)) changed = true;
		if (p_eo13.commit(observer)) changed = true;
		if (p_ez13.commit(observer)) changed = true;
		if (p_lz13.commit(observer)) changed = true;
		if (p_dom13.commit(observer)) changed = true;
		if (p_lsb13.commit(observer)) changed = true;
		if (p_lnyw13.commit(observer)) changed = true;
		if (p_nlw13.commit(observer)) changed = true;
		if (p_ew13.commit(observer)) changed = true;
		if (p_eover12.commit(observer)) changed = true;
		if (p_ezero12.commit(observer)) changed = true;
		if (p_lsb12.commit(observer)) changed = true;
		if (p_sl12.commit(observer)) changed = true;
		if (p_eshr12.commit(observer)) changed = true;
		if (p_eshl12.commit(observer)) changed = true;
		if (p_me12.commit(observer)) changed = true;
		if (p_lz12.commit(observer)) changed = true;
		if (p_dom12.commit(observer)) changed = true;
		if (p_nls12.commit(observer)) changed = true;
		if (p_lny12.commit(observer)) changed = true;
		if (p_lz11.commit(observer)) changed = true;
		if (p_dom11.commit(observer)) changed = true;
		if (p_nls11.commit(observer)) changed = true;
		if (p_c3__11.commit(observer)) changed = true;
		if (p_sq11.commit(observer)) changed = true;
		if (p_lsum11.commit(observer)) changed = true;
		if (p_lz10.commit(observer)) changed = true;
		if (p_dom10.commit(observer)) changed = true;
		if (p_nls10.commit(observer)) changed = true;
		if (p_l1__10.commit(observer)) changed = true;
		if (p_l2__10.commit(observer)) changed = true;
		if (p_r2__10.commit(observer)) changed = true;
		if (p_h3__10.commit(observer)) changed = true;
		if (p_sq10.commit(observer)) changed = true;
		if (p_lz9.commit(observer)) changed = true;
		if (p_dom9.commit(observer)) changed = true;
		if (p_nls9.commit(observer)) changed = true;
		if (p_l1__9.commit(observer)) changed = true;
		if (p_l2__9.commit(observer)) changed = true;
		if (p_r2__9.commit(observer)) changed = true;
		if (p_h__9.commit(observer)) changed = true;
		if (p_h2__9.commit(observer)) changed = true;
		if (p_sqc9.commit(observer)) changed = true;
		if (p_sqb9.commit(observer)) changed = true;
		if (p_sqa9.commit(observer)) changed = true;
		if (p_lz8.commit(observer)) changed = true;
		if (p_dom8.commit(observer)) changed = true;
		if (p_nls8.commit(observer)) changed = true;
		if (p_l1__8.commit(observer)) changed = true;
		if (p_l2__8.commit(observer)) changed = true;
		if (p_r2__8.commit(observer)) changed = true;
		if (p_lz7.commit(observer)) changed = true;
		if (p_dom7.commit(observer)) changed = true;
		if (p_nls7.commit(observer)) changed = true;
		if (p_l1__7.commit(observer)) changed = true;
		if (p_l2__7.commit(observer)) changed = true;
		if (p_d2__7.commit(observer)) changed = true;
		if (p_r1__7.commit(observer)) changed = true;
		if (p_rd7.commit(observer)) changed = true;
		if (p_lz6.commit(observer)) changed = true;
		if (p_dom6.commit(observer)) changed = true;
		if (p_nls6.commit(observer)) changed = true;
		if (p_l1__6.commit(observer)) changed = true;
		if (p_l2__6.commit(observer)) changed = true;
		if (p_d2__6.commit(observer)) changed = true;
		if (p_r1__6.commit(observer)) changed = true;
		if (p_pdb6.commit(observer)) changed = true;
		if (p_pda6.commit(observer)) changed = true;
		if (p_lz5.commit(observer)) changed = true;
		if (p_dom5.commit(observer)) changed = true;
		if (p_nls5.commit(observer)) changed = true;
		if (p_l1__5.commit(observer)) changed = true;
		if (p_r1__5.commit(observer)) changed = true;
		if (p_r2q5.commit(observer)) changed = true;
		if (p_lz4.commit(observer)) changed = true;
		if (p_dom4.commit(observer)) changed = true;
		if (p_nls4.commit(observer)) changed = true;
		if (p_l1__4.commit(observer)) changed = true;
		if (p_r1__4.commit(observer)) changed = true;
		if (p_lz3.commit(observer)) changed = true;
		if (p_dom3.commit(observer)) changed = true;
		if (p_nls3.commit(observer)) changed = true;
		if (p_l1__3.commit(observer)) changed = true;
		if (p_pyb3.commit(observer)) changed = true;
		if (p_pya3.commit(observer)) changed = true;
		if (p_lz2.commit(observer)) changed = true;
		if (p_dom2.commit(observer)) changed = true;
		if (p_epneg2.commit(observer)) changed = true;
		if (p_y2.commit(observer)) changed = true;
		if (p_nll2.commit(observer)) changed = true;
		if (p_r1q2.commit(observer)) changed = true;
		if (p_lz1.commit(observer)) changed = true;
		if (p_dom1.commit(observer)) changed = true;
		if (p_a1__1.commit(observer)) changed = true;
		if (p_ep1.commit(observer)) changed = true;
		if (p_y1.commit(observer)) changed = true;
		if (p_eover11.commit(observer)) changed = true;
		if (p_ezero11.commit(observer)) changed = true;
		if (p_ee11.commit(observer)) changed = true;
		if (p_me11.commit(observer)) changed = true;
		if (p_big10.commit(observer)) changed = true;
		if (p_sa10.commit(observer)) changed = true;
		if (p_n10.commit(observer)) changed = true;
		if (p_em10.commit(observer)) changed = true;
		if (p_big9.commit(observer)) changed = true;
		if (p_sa9.commit(observer)) changed = true;
		if (p_n9.commit(observer)) changed = true;
		if (p_t1__9.commit(observer)) changed = true;
		if (p_pc9.commit(observer)) changed = true;
		if (p_pb9.commit(observer)) changed = true;
		if (p_pa9.commit(observer)) changed = true;
		if (p_big8.commit(observer)) changed = true;
		if (p_sa8.commit(observer)) changed = true;
		if (p_n8.commit(observer)) changed = true;
		if (p_t1__8.commit(observer)) changed = true;
		if (p_w8.commit(observer)) changed = true;
		if (p_big7.commit(observer)) changed = true;
		if (p_sa7.commit(observer)) changed = true;
		if (p_n7.commit(observer)) changed = true;
		if (p_t1__7.commit(observer)) changed = true;
		if (p_ts7.commit(observer)) changed = true;
		if (p_wp7.commit(observer)) changed = true;
		if (p_big6.commit(observer)) changed = true;
		if (p_sa6.commit(observer)) changed = true;
		if (p_n6.commit(observer)) changed = true;
		if (p_sig6.commit(observer)) changed = true;
		if (p_t2__6.commit(observer)) changed = true;
		if (p_t1__6.commit(observer)) changed = true;
		if (p_tsb6.commit(observer)) changed = true;
		if (p_tsa6.commit(observer)) changed = true;
		if (p_sq6.commit(observer)) changed = true;
		if (p_big5.commit(observer)) changed = true;
		if (p_sa5.commit(observer)) changed = true;
		if (p_n5.commit(observer)) changed = true;
		if (p_sig5.commit(observer)) changed = true;
		if (p_t2__5.commit(observer)) changed = true;
		if (p_t1__5.commit(observer)) changed = true;
		if (p_big4.commit(observer)) changed = true;
		if (p_sa4.commit(observer)) changed = true;
		if (p_n4.commit(observer)) changed = true;
		if (p_v4.commit(observer)) changed = true;
		if (p_big3.commit(observer)) changed = true;
		if (p_sa3.commit(observer)) changed = true;
		if (p_nabs3.commit(observer)) changed = true;
		if (p_x3.commit(observer)) changed = true;
		if (p_nlx3.commit(observer)) changed = true;
		if (p_big2.commit(observer)) changed = true;
		if (p_sa2.commit(observer)) changed = true;
		if (p_x2.commit(observer)) changed = true;
		if (p_nabs2.commit(observer)) changed = true;
		if (p_big1.commit(observer)) changed = true;
		if (p_sa1.commit(observer)) changed = true;
		if (p_x1.commit(observer)) changed = true;
		if (p_underflow.commit(observer)) changed = true;
		if (p_overflow.commit(observer)) changed = true;
		if (p_gate0.commit(observer)) changed = true;
		if (p_result.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&p_eml45__cell::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_eml45__cell

void p_eml45__cell::reset() {
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:22.2-22.71
	static const value<72> mem_init_1[512] {
		value<72>{0x00000000u,0x00000000u,0x00u}, value<72>{0x80005556u,0x40010000u,0x00u}, value<72>{0x0002aaafu,0x80020002u,0x00u}, value<72>{0x80090014u,0xc0030004u,0x00u},
		value<72>{0x00155595u,0x00040008u,0x01u}, value<72>{0x8029ab47u,0x4005000cu,0x01u}, value<72>{0x00480144u,0x80060012u,0x01u}, value<72>{0x807257aeu,0xc0070018u,0x01u},
		value<72>{0x00aaaeabu,0x00080020u,0x02u}, value<72>{0x80f30668u,0x40090028u,0x02u}, value<72>{0x014d5f1au,0x800a0032u,0x02u}, value<72>{0x81bbb8f7u,0xc00b003cu,0x02u},
		value<72>{0x02401441u,0x000c0048u,0x03u}, value<72>{0x82dc713bu,0x400d0054u,0x03u}, value<72>{0x0392d030u,0x800e0062u,0x03u}, value<72>{0x84653173u,0xc00f0070u,0x03u},
		value<72>{0x05559559u,0x00100080u,0x04u}, value<72>{0x8665fc3fu,0x40110090u,0x04u}, value<72>{0x0798668au,0x801200a2u,0x04u}, value<72>{0x88eed4a1u,0xc01300b4u,0x04u},
		value<72>{0x0a6b46f4u,0x001400c8u,0x05u}, value<72>{0x8c0fbdf9u,0x401500dcu,0x05u}, value<72>{0x0dde3a29u,0x801600f2u,0x05u}, value<72>{0x8fd8bc07u,0xc0170108u,0x05u},
		value<72>{0x12014418u,0x00180120u,0x06u}, value<72>{0x9459d2ebu,0x40190138u,0x06u}, value<72>{0x16e46913u,0x801a0152u,0x06u}, value<72>{0x99a30728u,0xc01b016cu,0x06u},
		value<72>{0x1c97adcau,0x001c0188u,0x07u}, value<72>{0x9fc45d9eu,0x401d01a4u,0x07u}, value<72>{0x232b174eu,0x801e01c2u,0x07u}, value<72>{0xa6cddb8du,0xc01f01e0u,0x07u},
		value<72>{0x2aaeab11u,0x00200200u,0x08u}, value<72>{0xaecf8698u,0x40210220u,0x08u}, value<72>{0x33326ee4u,0x80220242u,0x08u}, value<72>{0xb7d964bfu,0xc0230264u,0x08u},
		value<72>{0x3cc668f9u,0x00240288u,0x09u}, value<72>{0xc1fb7c65u,0x402502acu,0x09u}, value<72>{0x477a9fe1u,0x802602d2u,0x09u}, value<72>{0xcd45d44cu,0xc02702f8u,0x09u},
		value<72>{0x535f1a8eu,0x00280320u,0x0au}, value<72>{0xd9c87395u,0x40290348u,0x0au}, value<72>{0x6083e053u,0x802a0372u,0x0au}, value<72>{0xe79361c2u,0xc02b039cu,0x0au},
		value<72>{0x6ef8f8e2u,0x002c03c8u,0x0bu}, value<72>{0xf6b6a6b8u,0x402d03f4u,0x0bu}, value<72>{0x9eca428eu,0x7c2df41fu,0x0bu}, value<72>{0x17385061u,0xbc2ef44eu,0x0bu},
		value<72>{0x9004580du,0xfc2ff47du,0x0bu}, value<72>{0x09305aaeu,0x3c30f4aeu,0x0cu}, value<72>{0x82be5968u,0x7c31f4dfu,0x0cu}, value<72>{0xfcb05563u,0xbc32f511u,0x0cu},
		value<72>{0x77084fceu,0xfc33f545u,0x0cu}, value<72>{0xf1c849dfu,0x3c34f579u,0x0du}, value<72>{0x6cf244d0u,0x7c35f5afu,0x0du}, value<72>{0xe88841e4u,0xbc36f5e5u,0x0du},
		value<72>{0x648c4260u,0xfc37f61du,0x0du}, value<72>{0xe1004793u,0x3c38f655u,0x0eu}, value<72>{0x5de652cfu,0x7c39f68fu,0x0eu}, value<72>{0xdb40656eu,0xbc3af6c9u,0x0eu},
		value<72>{0x591080ceu,0xfc3bf705u,0x0eu}, value<72>{0xd758a656u,0x3c3cf741u,0x0fu}, value<72>{0x561ad770u,0x7c3df77fu,0x0fu}, value<72>{0xd559158eu,0xbc3ef7bdu,0x0fu},
		value<72>{0x55156227u,0xfc3ff7fdu,0x0fu}, value<72>{0xd551beb9u,0x3c40f83du,0x10u}, value<72>{0x56102cc7u,0x7c41f87fu,0x10u}, value<72>{0xd752add9u,0xbc42f8c1u,0x10u},
		value<72>{0x591b4381u,0xfc43f905u,0x10u}, value<72>{0xdb6bef53u,0x3c44f949u,0x11u}, value<72>{0x5e46b2eau,0x7c45f98fu,0x11u}, value<72>{0xe1ad8fe8u,0xbc46f9d5u,0x11u},
		value<72>{0x65a287f6u,0xfc47fa1du,0x11u}, value<72>{0xea279cbfu,0x3c48fa65u,0x12u}, value<72>{0x6f3ecff9u,0x7c49faafu,0x12u}, value<72>{0xf4ea235bu,0xbc4afaf9u,0x12u},
		value<72>{0x7b2b98a7u,0xfc4bfb45u,0x12u}, value<72>{0x020531a2u,0x3c4cfb92u,0x13u}, value<72>{0x8978f017u,0x7c4dfbdfu,0x13u}, value<72>{0x21833a9du,0xb84eec29u,0x13u},
		value<72>{0x9a2757e2u,0xf84fec78u,0x13u}, value<72>{0x136b800bu,0x3850ecc9u,0x14u}, value<72>{0x8d51b4fbu,0x7851ed1au,0x14u}, value<72>{0x07dbf89cu,0xb852ed6du,0x14u},
		value<72>{0x830c4cdcu,0xf853edc0u,0x14u}, value<72>{0xfee4b3b3u,0x3854ee14u,0x15u}, value<72>{0x7b672f1au,0x7855ee6au,0x15u}, value<72>{0xf895c114u,0xb856eec0u,0x15u},
		value<72>{0x76726ba9u,0xf857ef18u,0x15u}, value<72>{0xf4ff30e6u,0x3858ef70u,0x16u}, value<72>{0x743e12deu,0x7859efcau,0x16u}, value<72>{0xf43113acu,0xb85af024u,0x16u},
		value<72>{0x74da356fu,0xf85bf080u,0x16u}, value<72>{0xf63b7a4du,0x385cf0dcu,0x17u}, value<72>{0x7856e472u,0x785df13au,0x17u}, value<72>{0xfb2e760fu,0xb85ef198u,0x17u},
		value<72>{0x7ec4315du,0xf85ff1f8u,0x17u}, value<72>{0x031a1899u,0x3860f259u,0x18u}, value<72>{0x88322e08u,0x7861f2bau,0x18u}, value<72>{0x0e0e73f3u,0xb862f31du,0x18u},
		value<72>{0x94b0ecabu,0xf863f380u,0x18u}, value<72>{0x1c1b9a85u,0x3864f3e5u,0x19u}, value<72>{0x44473b2cu,0x7465e444u,0x19u}, value<72>{0xbd3b87b5u,0xb466e4aau,0x19u},
		value<72>{0x36fdf061u,0xf467e512u,0x19u}, value<72>{0xb190779cu,0x3468e57au,0x1au}, value<72>{0x2cf51fdcu,0x7469e5e4u,0x1au}, value<72>{0xa92deb99u,0xb46ae64eu,0x1au},
		value<72>{0x263cdd54u,0xf46be6bau,0x1au}, value<72>{0xa423f793u,0x346ce726u,0x1bu}, value<72>{0x22e53ce1u,0x746de794u,0x1bu}, value<72>{0xa282afd1u,0xb46ee802u,0x1bu},
		value<72>{0x22fe52fcu,0xf46fe872u,0x1bu}, value<72>{0xa45a28feu,0x3470e8e2u,0x1cu}, value<72>{0x2698347du,0x7471e954u,0x1cu}, value<72>{0xa9ba7822u,0xb472e9c6u,0x1cu},
		value<72>{0x2dc2f69eu,0xf473ea3au,0x1cu}, value<72>{0xb2b3b2a7u,0x3474eaaeu,0x1du}, value<72>{0x388eaefau,0x7475eb24u,0x1du}, value<72>{0xbf55ee59u,0xb476eb9au,0x1du},
		value<72>{0xc709166fu,0xf077dc0au,0x1du}, value<72>{0x3f9fd0a6u,0x3078dc83u,0x1eu}, value<72>{0xb928b626u,0x7079dcfcu,0x1eu}, value<72>{0x33a5c9cau,0xb07add77u,0x1eu},
		value<72>{0xaf190e73u,0xf07bddf2u,0x1eu}, value<72>{0x2b848706u,0x307cde6fu,0x1fu}, value<72>{0xa8ea3671u,0x707ddeecu,0x1fu}, value<72>{0x274c1fa4u,0xb07edf6bu,0x1fu},
		value<72>{0xa6ac459au,0xf07fdfeau,0x1fu}, value<72>{0x270cab50u,0x3080e06bu,0x20u}, value<72>{0xa86f53cau,0x7081e0ecu,0x20u}, value<72>{0x2ad64214u,0xb082e16fu,0x20u},
		value<72>{0xae43793eu,0xf083e1f2u,0x20u}, value<72>{0x32b8fc5eu,0x3084e277u,0x21u}, value<72>{0xb838ce92u,0x7085e2fcu,0x21u}, value<72>{0x3ec4f2fcu,0xb086e383u,0x21u},
		value<72>{0x465dcfe8u,0xec87d402u,0x21u}, value<72>{0xbef78d9eu,0x2c88d48au,0x22u}, value<72>{0x38a386e3u,0x6c89d514u,0x22u}, value<72>{0xb363bef2u,0xac8ad59eu,0x22u},
		value<72>{0x2f3a390bu,0xec8bd62au,0x22u}, value<72>{0xac28f875u,0x2c8cd6b6u,0x23u}, value<72>{0x2a32007du,0x6c8dd744u,0x23u}, value<72>{0xa9575476u,0xac8ed7d2u,0x23u},
		value<72>{0x299af7b8u,0xec8fd862u,0x23u}, value<72>{0xaafeeda2u,0x2c90d8f2u,0x24u}, value<72>{0x2d85399au,0x6c91d984u,0x24u}, value<72>{0xb12fdf0au,0xac92da16u,0x24u},
		value<72>{0x3600e164u,0xec93daaau,0x24u}, value<72>{0xbbfa441eu,0x2c94db3eu,0x25u}, value<72>{0x431e0ab5u,0x6c95dbd4u,0x25u}, value<72>{0x5b605f06u,0xa896cc61u,0x25u},
		value<72>{0xd4cc021fu,0xe897ccf8u,0x25u}, value<72>{0x4f67f379u,0x2898cd91u,0x26u}, value<72>{0xcb3636a8u,0x6899ce2au,0x26u}, value<72>{0x4838cf47u,0xa89acec5u,0x26u},
		value<72>{0xc671c0f8u,0xe89bcf60u,0x26u}, value<72>{0x45e30f61u,0x289ccffdu,0x27u}, value<72>{0xc68ebe30u,0x689dd09au,0x27u}, value<72>{0x4876d119u,0xa89ed139u,0x27u},
		value<72>{0xcb9d4bd4u,0xe89fd1d8u,0x27u}, value<72>{0x50043221u,0x28a0d279u,0x28u}, value<72>{0xd5ad87c5u,0x68a1d31au,0x28u}, value<72>{0x5c9b508cu,0xa8a2d3bdu,0x28u},
		value<72>{0xa4c2b20du,0xe4a3c456u,0x28u}, value<72>{0x1e2ad5ccu,0x24a4c4fbu,0x29u}, value<72>{0x98dd57f6u,0x64a5c5a0u,0x29u}, value<72>{0x14dc3c6fu,0xa4a6c647u,0x29u},
		value<72>{0x92298721u,0xe4a7c6eeu,0x29u}, value<72>{0x10c73bfbu,0x24a8c797u,0x2au}, value<72>{0x90b75ef2u,0x64a9c840u,0x2au}, value<72>{0x11fbf403u,0xa4aac8ebu,0x2au},
		value<72>{0x9496ff30u,0xe4abc996u,0x2au}, value<72>{0x188a847eu,0x24acca43u,0x2bu}, value<72>{0x9dd887feu,0x64adcaf0u,0x2bu}, value<72>{0x24830dc2u,0xa4aecb9fu,0x2bu},
		value<72>{0xac813a6fu,0xe0afbc43u,0x2bu}, value<72>{0x25d4b949u,0x20b0bcf4u,0x2cu}, value<72>{0xa08aa685u,0x60b1bda5u,0x2cu}, value<72>{0x1ca5064eu,0xa0b2be58u,0x2cu},
		value<72>{0x9a25dcd8u,0xe0b3bf0bu,0x2cu}, value<72>{0x190f2e58u,0x20b4bfc0u,0x2du}, value<72>{0x9962ff0fu,0x60b5c075u,0x2du}, value<72>{0x1b23533eu,0xa0b6c12cu,0x2du},
		value<72>{0x9e522f31u,0xe0b7c1e3u,0x2du}, value<72>{0x22f19738u,0x20b8c29cu,0x2eu}, value<72>{0xa9038fa9u,0x60b9c355u,0x2eu}, value<72>{0x8086bfecu,0x9cbab404u,0x2eu},
		value<72>{0xf96c6d98u,0xdcbbb4bfu,0x2eu}, value<72>{0x73ca988eu,0x1cbcb57cu,0x2fu}, value<72>{0xefa3453du,0x5cbdb639u,0x2fu}, value<72>{0x6cf87819u,0x9cbeb6f8u,0x2fu},
		value<72>{0xebcc359bu,0xdcbfb7b7u,0x2fu}, value<72>{0x6c208245u,0x1cc0b878u,0x30u}, value<72>{0xedf7629cu,0x5cc1b939u,0x30u}, value<72>{0x7152db2eu,0x9cc2b9fcu,0x30u},
		value<72>{0xf634f08cu,0xdcc3babfu,0x30u}, value<72>{0x7c9fa74fu,0x1cc4bb84u,0x31u}, value<72>{0xa48a14a7u,0x58c5ac3du,0x31u}, value<72>{0x1df34249u,0x98c6ad04u,0x31u},
		value<72>{0x98eafef5u,0xd8c7adcbu,0x31u}, value<72>{0x15734f59u,0x18c8ae94u,0x32u}, value<72>{0x938e382du,0x58c9af5du,0x32u}, value<72>{0x133dbe2eu,0x98cab028u,0x32u},
		value<72>{0x9483e61fu,0xd8cbb0f3u,0x32u}, value<72>{0x1762b4c7u,0x18ccb1c0u,0x33u}, value<72>{0x9bdc2ef6u,0x58cdb28du,0x33u}, value<72>{0x21f25982u,0x98ceb35cu,0x33u},
		value<72>{0xa99fbb31u,0xd4cfa41eu,0x33u}, value<72>{0x22db3a45u,0x14d0a4efu,0x34u}, value<72>{0x9db9580au,0x54d1a5c0u,0x34u}, value<72>{0x1a3c196du,0x94d2a693u,0x34u},
		value<72>{0x98658360u,0xd4d3a766u,0x34u}, value<72>{0x18379addu,0x14d4a83bu,0x35u}, value<72>{0x99b464e2u,0x54d5a910u,0x35u}, value<72>{0x1cdde676u,0x94d6a9e7u,0x35u},
		value<72>{0xa1b624a3u,0xd4d7aabeu,0x35u}, value<72>{0x283f247bu,0x14d8ab97u,0x36u}, value<72>{0x106a6810u,0x50d99c63u,0x36u}, value<72>{0x8a3f9ea5u,0x90da9d3du,0x36u},
		value<72>{0x05cb85eau,0xd0db9e19u,0x36u}, value<72>{0x8310230au,0x10dc9ef5u,0x37u}, value<72>{0x020f7b34u,0x50dd9fd3u,0x37u}, value<72>{0x82cb939du,0x90dea0b1u,0x37u},
		value<72>{0x05467180u,0xd0dfa191u,0x37u}, value<72>{0x89821a1fu,0x10e0a271u,0x38u}, value<72>{0x0f8092c3u,0x50e1a353u,0x38u}, value<72>{0x673a5dcfu,0x8ce29427u,0x38u},
		value<72>{0xe0a80997u,0xcce3950au,0x38u}, value<72>{0x5bde7509u,0x0ce495efu,0x39u}, value<72>{0xd8dfa585u,0x4ce596d4u,0x39u}, value<72>{0x57ada070u,0x8ce697bbu,0x39u},
		value<72>{0xd84a6b36u,0xcce798a2u,0x39u}, value<72>{0x5ab80b49u,0x0ce8998bu,0x3au}, value<72>{0xdef88621u,0x4ce99a74u,0x3au}, value<72>{0x650de13cu,0x8cea9b5fu,0x3au},
		value<72>{0x2ced888au,0xc8eb8c3cu,0x3au}, value<72>{0xa69516dfu,0x08ec8d28u,0x3bu}, value<72>{0x221775bdu,0x48ed8e16u,0x3bu}, value<72>{0x9f76aabau,0x88ee8f04u,0x3bu},
		value<72>{0x1eb4bb71u,0xc8ef8ff4u,0x3bu}, value<72>{0x9fd3ad86u,0x08f090e4u,0x3cu}, value<72>{0x22d586a1u,0x48f191d6u,0x3cu}, value<72>{0xa7bc4c6fu,0x88f292c8u,0x3cu},
		value<72>{0x2e8a04a6u,0xc8f393bcu,0x3cu}, value<72>{0x6726ece9u,0x04f484a1u,0x3du}, value<72>{0xe1a9dc1du,0x44f58596u,0x3du}, value<72>{0x5e19ae9fu,0x84f6868du,0x3du},
		value<72>{0xdc786a3bu,0xc4f78784u,0x3du}, value<72>{0x5cc814c4u,0x04f8887du,0x3eu}, value<72>{0xdf0ab413u,0x44f98976u,0x3eu}, value<72>{0x63424e06u,0x84fa8a71u,0x3eu},
		value<72>{0xe970e883u,0xc4fb8b6cu,0x3eu}, value<72>{0xa18739e7u,0x00fc7c59u,0x3fu}, value<72>{0x1b8a274au,0x40fd7d57u,0x3fu}, value<72>{0x978a06a9u,0x80fe7e55u,0x3fu},
		value<72>{0x6a77cca8u,0xc2ff80aau,0xbfu}, value<72>{0xea77a1feu,0x03007faau,0xc0u}, value<72>{0x687a7359u,0x43017eacu,0xc0u}, value<72>{0xe4823ac8u,0x83027daeu,0xc0u},
		value<72>{0x5e90f261u,0xc3037cb2u,0xc0u}, value<72>{0x269965b0u,0x07048ba7u,0xc1u}, value<72>{0xac9cab05u,0x47058aacu,0xc1u}, value<72>{0x30acee88u,0x870689b3u,0xc1u},
		value<72>{0xb2cc2a65u,0xc70788bau,0xc1u}, value<72>{0x32fc58cfu,0x070887c3u,0xc2u}, value<72>{0xb13f73ffu,0x470986ccu,0xc2u}, value<72>{0x2d977633u,0x870a85d7u,0xc2u},
		value<72>{0xa80659afu,0xc70b84e2u,0xc2u}, value<72>{0xf0867388u,0x0b0c93dfu,0xc3u}, value<72>{0x770ac6a9u,0x4b0d92edu,0xc3u}, value<72>{0xfbac09a8u,0x8b0e91fbu,0xc3u},
		value<72>{0x7e6c36e3u,0xcb0f910bu,0xc3u}, value<72>{0xff4d48bbu,0x0b10901bu,0xc4u}, value<72>{0x7e51399au,0x4b118f2du,0xc4u}, value<72>{0xfb7a03ecu,0x8b128e3fu,0xc4u},
		value<72>{0x76c9a227u,0xcb138d53u,0xc4u}, value<72>{0xf0420ec3u,0x0b148c67u,0xc5u}, value<72>{0xc7cfeed6u,0x4f159b6eu,0xc5u}, value<72>{0x4d82c4c5u,0x8f169a85u,0xc5u},
		value<72>{0xd1647851u,0xcf17999cu,0xc5u}, value<72>{0x5377040bu,0x0f1898b5u,0xc6u}, value<72>{0xd3bc628cu,0x4f1997ceu,0xc6u}, value<72>{0x52368e72u,0x8f1a96e9u,0xc6u},
		value<72>{0xcee7825fu,0xcf1b9604u,0xc6u}, value<72>{0x49d138ffu,0x0f1c9521u,0xc7u}, value<72>{0xc2f5ad01u,0x4f1d943eu,0xc7u}, value<72>{0x2a3dfb89u,0x931ea34fu,0xc7u},
		value<72>{0xafc1d674u,0xd31fa26eu,0xc7u}, value<72>{0x33867ea0u,0x1320a18fu,0xc8u}, value<72>{0xb58deed4u,0x5321a0b0u,0xc8u}, value<72>{0x35da21ddu,0x93229fd3u,0xc8u},
		value<72>{0xb46d128fu,0xd3239ef6u,0xc8u}, value<72>{0x3148bbc4u,0x13249e1bu,0xc9u}, value<72>{0xac6f185au,0x53259d40u,0xc9u}, value<72>{0x25e22337u,0x93269c67u,0xc9u},
		value<72>{0x1d919ab8u,0xd727ab81u,0xc9u}, value<72>{0xa3890e01u,0x1728aaa9u,0xcau}, value<72>{0x27d34015u,0x5729a9d3u,0xcau}, value<72>{0xaa722bf0u,0x972aa8fdu,0xcau},
		value<72>{0x2b67cc95u,0xd72ba829u,0xcau}, value<72>{0xaab61d0eu,0x172ca755u,0xcbu}, value<72>{0x285f1869u,0x572da683u,0xcbu}, value<72>{0xa464b9bdu,0x972ea5b1u,0xcbu},
		value<72>{0x1ec8fc22u,0xd72fa4e1u,0xcbu}, value<72>{0xa78c6968u,0x1b30b404u,0xccu}, value<72>{0x2e9a19a8u,0x5b31b336u,0xccu}, value<72>{0xb40c7c21u,0x9b32b268u,0xccu},
		value<72>{0x37e58c08u,0xdb33b19cu,0xccu}, value<72>{0xba274494u,0x1b34b0d0u,0xcdu}, value<72>{0x3ad3a105u,0x5b35b006u,0xcdu}, value<72>{0xb9ec9c9fu,0x9b36af3cu,0xcdu},
		value<72>{0x377432adu,0xdb37ae74u,0xcdu}, value<72>{0xb36c5e80u,0x1b38adacu,0xceu}, value<72>{0x2dd71b6eu,0x5b39ace6u,0xceu}, value<72>{0xa6b664d4u,0x9b3aac20u,0xceu},
		value<72>{0xddf48e40u,0xdf3bbb4fu,0xceu}, value<72>{0x63aa7bcfu,0x1f3cba8cu,0xcfu}, value<72>{0xe7db07c7u,0x5f3db9c9u,0xcfu}, value<72>{0x6a882d9au,0x9f3eb908u,0xcfu},
		value<72>{0xebb3e8c5u,0xdf3fb847u,0xcfu}, value<72>{0x6b6034c6u,0x1f40b788u,0xd0u}, value<72>{0xe98f0d26u,0x5f41b6c9u,0xd0u}, value<72>{0x66426d6fu,0x9f42b60cu,0xd0u},
		value<72>{0xe17c5134u,0xdf43b54fu,0xd0u}, value<72>{0x5b3eb40du,0x1f44b494u,0xd1u}, value<72>{0x3384041bu,0x6345c3ceu,0xd1u}, value<72>{0xba46303eu,0xa346c314u,0xd1u},
		value<72>{0x3f96ee1bu,0xe347c25cu,0xd1u}, value<72>{0xc3783964u,0x2348c1a4u,0xd2u}, value<72>{0x45ec0dceu,0x6349c0eeu,0xd2u}, value<72>{0xc6f46715u,0xa34ac038u,0xd2u},
		value<72>{0x469340fdu,0xe34bbf84u,0xd2u}, value<72>{0xc4ca974bu,0x234cbed0u,0xd3u}, value<72>{0x419c65d0u,0x634dbe1eu,0xd3u}, value<72>{0xbd0aa85du,0xa34ebd6cu,0xd3u},
		value<72>{0x37175aceu,0xe34fbcbcu,0xd3u}, value<72>{0xbfc3aa10u,0x2750cc01u,0xd4u}, value<72>{0x46fd6744u,0x6751cb53u,0xd4u}, value<72>{0xccdba7cau,0xa752caa5u,0xd4u},
		value<72>{0x51606796u,0xe753c9f9u,0xd4u}, value<72>{0xd48da29eu,0x2754c94du,0xd5u}, value<72>{0x566554e0u,0x6755c8a3u,0xd5u}, value<72>{0xd6e97a60u,0xa756c7f9u,0xd5u},
		value<72>{0x561c0f29u,0xe757c751u,0xd5u}, value<72>{0xd3ff0f48u,0x2758c6a9u,0xd6u}, value<72>{0x509476d5u,0x6759c603u,0xd6u}, value<72>{0xcbde41e9u,0xa75ac55du,0xd6u},
		value<72>{0x45de6ca8u,0xe75bc4b9u,0xd6u}, value<72>{0xbe96f337u,0x275cc415u,0xd7u}, value<72>{0x15f63b33u,0x6b5dd369u,0xd7u}, value<72>{0x9c114416u,0xab5ed2c7u,0xd7u},
		value<72>{0x20eabd26u,0xeb5fd227u,0xd7u}, value<72>{0xa484a2a5u,0x2b60d187u,0xd8u}, value<72>{0x26e0f0d7u,0x6b61d0e9u,0xd8u}, value<72>{0xa801a407u,0xab62d04bu,0xd8u},
		value<72>{0x27e8b888u,0xeb63cfafu,0xd8u}, value<72>{0xa6982ab0u,0x2b64cf13u,0xd9u}, value<72>{0x2411f6dcu,0x6b65ce79u,0xd9u}, value<72>{0xa0581970u,0xab66cddfu,0xd9u},
		value<72>{0x1b6c8ed4u,0xeb67cd47u,0xd9u}, value<72>{0x95515378u,0x2b68ccafu,0xdau}, value<72>{0x0e0863d1u,0x6b69cc19u,0xdau}, value<72>{0x358289e2u,0xaf6adb7au,0xdau},
		value<72>{0xbbd19c48u,0xef6bdae5u,0xdau}, value<72>{0x40f90fadu,0x2f6cda52u,0xdbu}, value<72>{0xc4fae0a0u,0x6f6dd9bfu,0xdbu}, value<72>{0x47d90bb2u,0xaf6ed92eu,0xdbu},
		value<72>{0xc9958d7du,0xef6fd89du,0xdbu}, value<72>{0x4a3262a0u,0x2f70d80eu,0xdcu}, value<72>{0xc9b187c0u,0x6f71d77fu,0xdcu}, value<72>{0x4814f987u,0xaf72d6f2u,0xdcu},
		value<72>{0xc55eb4a7u,0xef73d665u,0xdcu}, value<72>{0x4190b5d6u,0x2f74d5dau,0xddu}, value<72>{0xbcacf9d0u,0x6f75d54fu,0xddu}, value<72>{0x36b57d59u,0xaf76d4c6u,0xddu},
		value<72>{0xafac3d3au,0xef77d43du,0xddu}, value<72>{0xb788ab53u,0x3378e3adu,0xdeu}, value<72>{0x3e510e98u,0x7379e327u,0xdeu}, value<72>{0xc40dc47fu,0xb37ae2a1u,0xdeu},
		value<72>{0x48c0c9e9u,0xf37be21du,0xdeu}, value<72>{0xcc6c1bbdu,0x337ce199u,0xdfu}, value<72>{0x4f11b6e8u,0x737de117u,0xdfu}, value<72>{0xd0b3985bu,0xb37ee095u,0xdfu},
		value<72>{0x5153bd11u,0xf37fe015u,0xdfu}, value<72>{0xd0f42207u,0x3380df95u,0xe0u}, value<72>{0x4f96c441u,0x7381df17u,0xe0u}, value<72>{0xcd3da0cbu,0xb382de99u,0xe0u},
		value<72>{0x49eab4b4u,0xf383de1du,0xe0u}, value<72>{0xc59ffd13u,0x3384dda1u,0xe1u}, value<72>{0x405f7704u,0x7385dd27u,0xe1u}, value<72>{0xba2b1faau,0xb386dcadu,0xe1u},
		value<72>{0x3304f42cu,0xf387dc35u,0xe1u}, value<72>{0x3ae5a68eu,0x3788ebb6u,0xe2u}, value<72>{0xc1d2fda7u,0x7789eb3fu,0xe2u}, value<72>{0x47d4980cu,0xb78aeacau,0xe2u},
		value<72>{0xccec72feu,0xf78bea55u,0xe2u}, value<72>{0x511c8bc4u,0x378ce9e2u,0xe3u}, value<72>{0xd466dfaau,0x778de96fu,0xe3u}, value<72>{0x56cd6c02u,0xb78ee8feu,0xe3u},
		value<72>{0xd8522e24u,0xf78fe88du,0xe3u}, value<72>{0x58f7236fu,0x3790e81eu,0xe4u}, value<72>{0xd8be4947u,0x7791e7afu,0xe4u}, value<72>{0x57a99d15u,0xb792e742u,0xe4u},
		value<72>{0xd5bb1c4bu,0xf793e6d5u,0xe4u}, value<72>{0x52f4c45eu,0x3794e66au,0xe5u}, value<72>{0xcf5892c9u,0x7795e5ffu,0xe5u}, value<72>{0x4ae8850fu,0xb796e596u,0xe5u},
		value<72>{0xc5a698b9u,0xf797e52du,0xe5u}, value<72>{0x3f94cb53u,0x3798e4c6u,0xe6u}, value<72>{0xb8b51a71u,0x7799e45fu,0xe6u}, value<72>{0xe10810c2u,0xbb9af3f3u,0xe6u},
		value<72>{0x68860425u,0xfb9bf38fu,0xe6u}, value<72>{0xef3c2cc6u,0x3b9cf32bu,0xe7u}, value<72>{0x752c8852u,0x7b9df2c9u,0xe7u}, value<72>{0xfa59147au,0xbb9ef267u,0xe7u},
		value<72>{0x7ec3cef6u,0xfb9ff207u,0xe7u}, value<72>{0x026eb586u,0x3ba0f1a8u,0xe8u}, value<72>{0x855bc5ebu,0x7ba1f149u,0xe8u}, value<72>{0x078cfdf1u,0xbba2f0ecu,0xe8u},
		value<72>{0x89045b66u,0xfba3f08fu,0xe8u}, value<72>{0x09c3dc22u,0x3ba4f034u,0xe9u}, value<72>{0x89cd7dffu,0x7ba5efd9u,0xe9u}, value<72>{0x09233ee0u,0xbba6ef80u,0xe9u},
		value<72>{0x87c71cacu,0xfba7ef27u,0xe9u}, value<72>{0x05bb1551u,0x3ba8eed0u,0xeau}, value<72>{0x830126c2u,0x7ba9ee79u,0xeau}, value<72>{0xff9b4ef9u,0xbbaaee23u,0xeau},
		value<72>{0x7b8b8bf7u,0xfbabedcfu,0xeau}, value<72>{0xf6d3dbbfu,0x3baced7bu,0xebu}, value<72>{0x71763c5eu,0x7baded29u,0xebu}, value<72>{0xeb74abe6u,0xbbaeecd7u,0xebu},
		value<72>{0x64d1286du,0xfbafec87u,0xebu}, value<72>{0xdd8db011u,0x3bb0ec37u,0xecu}, value<72>{0x75a8f6f8u,0x7fb1fbe4u,0xecu}, value<72>{0xfd21e0aeu,0xbfb2fb96u,0xecu},
		value<72>{0x8400efe1u,0xffb3fb4au,0xecu}, value<72>{0x0a4822c6u,0x3fb4faffu,0xedu}, value<72>{0x8ff97798u,0x7fb5fab4u,0xedu}, value<72>{0x1516ec9bu,0xbfb6fa6bu,0xedu},
		value<72>{0x99a28014u,0xffb7fa22u,0xedu}, value<72>{0x1d9e3052u,0x3fb8f9dbu,0xeeu}, value<72>{0xa10bfba8u,0x7fb9f994u,0xeeu}, value<72>{0x23ede070u,0xbfbaf94fu,0xeeu},
		value<72>{0xa645dd09u,0xffbbf90au,0xeeu}, value<72>{0x2815efdau,0x3fbcf8c7u,0xefu}, value<72>{0xa960174cu,0x7fbdf884u,0xefu}, value<72>{0x2a2651d2u,0xbfbef843u,0xefu},
		value<72>{0xaa6a9de3u,0xffbff802u,0xefu}, value<72>{0x2a2ef9fdu,0x3fc0f7c3u,0xf0u}, value<72>{0xa97564a2u,0x7fc1f784u,0xf0u}, value<72>{0x283fdc5du,0xbfc2f747u,0xf0u},
		value<72>{0xa6905fbcu,0xffc3f70au,0xf0u}, value<72>{0x2468ed55u,0x3fc4f6cfu,0xf1u}, value<72>{0xa1cb83c3u,0x7fc5f694u,0xf1u}, value<72>{0x1eba21a8u,0xbfc6f65bu,0xf1u},
		value<72>{0x9b36c5a9u,0xffc7f622u,0xf1u}, value<72>{0x17436e76u,0x3fc8f5ebu,0xf2u}, value<72>{0x92e21ac1u,0x7fc9f5b4u,0xf2u}, value<72>{0x0e14c943u,0xbfcaf57fu,0xf2u},
		value<72>{0x88dd78bbu,0xffcbf54au,0xf2u}, value<72>{0x033e27eeu,0x3fccf517u,0xf3u}, value<72>{0x7d38d5a8u,0x7fcdf4e4u,0xf3u}, value<72>{0xf6cf80bau,0xbfcef4b2u,0xf3u},
		value<72>{0x700427fau,0xffcff482u,0xf3u}, value<72>{0xe8d8ca46u,0x3fd0f452u,0xf4u}, value<72>{0x614f6681u,0x7fd1f424u,0xf4u}, value<72>{0x0968a251u,0xc3d303f4u,0xf4u},
		value<72>{0x91239f9eu,0x03d403c7u,0xf5u}, value<72>{0x1886b397u,0x43d5039cu,0xf5u}, value<72>{0x9f93dd35u,0x83d60371u,0xf5u}, value<72>{0x264d1b7cu,0xc3d70348u,0xf5u},
		value<72>{0xacb46d72u,0x03d8031fu,0xf6u}, value<72>{0x32cbd225u,0x43d902f8u,0xf6u}, value<72>{0xb89548a8u,0x83da02d1u,0xf6u}, value<72>{0x3e12d013u,0xc3db02acu,0xf6u},
		value<72>{0xc3466788u,0x03dc0287u,0xf7u}, value<72>{0x48320e29u,0x43dd0264u,0xf7u}, value<72>{0xccd7c324u,0x83de0241u,0xf7u}, value<72>{0x513985a9u,0xc3df0220u,0xf7u},
		value<72>{0xd55954efu,0x03e001ffu,0xf8u}, value<72>{0x59393034u,0x43e101e0u,0xf8u}, value<72>{0xdcdb16bau,0x83e201c1u,0xf8u}, value<72>{0x604107cbu,0xc3e301a4u,0xf8u},
		value<72>{0xe36d02b6u,0x03e40187u,0xf9u}, value<72>{0x666106d0u,0x43e5016cu,0xf9u}, value<72>{0xe91f1375u,0x83e60151u,0xf9u}, value<72>{0x6ba92805u,0xc3e70138u,0xf9u},
		value<72>{0xee0143e8u,0x03e8011fu,0xfau}, value<72>{0x7029668au,0x43e90108u,0xfau}, value<72>{0xf2238f5fu,0x83ea00f1u,0xfau}, value<72>{0x73f1bde0u,0xc3eb00dcu,0xfau},
		value<72>{0xf595f18cu,0x03ec00c7u,0xfbu}, value<72>{0x771229e7u,0x43ed00b4u,0xfbu}, value<72>{0xf868667eu,0x83ee00a1u,0xfbu}, value<72>{0x799aa6e1u,0xc3ef0090u,0xfbu},
		value<72>{0xfaaaeaa7u,0x03f0007fu,0xfcu}, value<72>{0x7b9b316eu,0x43f10070u,0xfcu}, value<72>{0xfc6d7ad8u,0x83f20061u,0xfcu}, value<72>{0x7d23c68eu,0xc3f30054u,0xfcu},
		value<72>{0xfdc0143fu,0x03f40047u,0xfdu}, value<72>{0x7e4463a1u,0x43f5003cu,0xfdu}, value<72>{0xfeb2b46eu,0x83f60031u,0xfdu}, value<72>{0x7f0d0668u,0xc3f70028u,0xfdu},
		value<72>{0xff555955u,0x03f8001fu,0xfeu}, value<72>{0x7f8dad03u,0x43f90018u,0xfeu}, value<72>{0xffb80144u,0x83fa0011u,0xfeu}, value<72>{0x7fd655f2u,0xc3fb000cu,0xfeu},
		value<72>{0xffeaaaebu,0x03fc0007u,0xffu}, value<72>{0x7ff70014u,0x43fd0004u,0xffu}, value<72>{0xfffd5559u,0x83fe0001u,0xffu}, value<72>{0x7fffaaabu,0xc3ff0000u,0xffu},
	};
	std::copy(std::begin(mem_init_1), std::end(mem_init_1), &memory_p_rom2.data[0]);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:21.2-21.71
	static const value<68> mem_init_2[256] {
		value<68>{0x3b31e74bu,0xabb66a78u,0xau}, value<68>{0x99e7a7d2u,0x9db7bb6au,0xau}, value<68>{0xc0b8dccfu,0x8fb90e1au,0xau}, value<68>{0x515167c8u,0x81ba628du,0xau},
		value<68>{0xfff046cdu,0x73bbb8c6u,0xau}, value<68>{0xde7d5e5cu,0x67bcdf8au,0xau}, value<68>{0x80ca9bccu,0x59be391eu,0xau}, value<68>{0x1bb18422u,0x4bbf9487u,0xau},
		value<68>{0x88950688u,0x3fc0bfc7u,0xau}, value<68>{0x68474d93u,0x31c21ea4u,0xau}, value<68>{0x54af03a2u,0x25c34ce2u,0xau}, value<68>{0x3be635ffu,0x17c4af45u,0xau},
		value<68>{0x1bb5435fu,0x0bc5e090u,0xau}, value<68>{0xc3652e55u,0xffc71348u,0x9u}, value<68>{0xa39769dau,0xf3c84772u,0x9u}, value<68>{0x23739be9u,0xe5c9b0d0u,0x9u},
		value<68>{0x06efa1ceu,0xd9cae826u,0x9u}, value<68>{0x5b12cb98u,0xcdcc20f8u,0x9u}, value<68>{0xc6175297u,0xc1cd5b4au,0x9u}, value<68>{0xfbb93b4au,0xb5ce9720u,0x9u},
		value<68>{0x6dc861a5u,0xabcf9f7eu,0x9u}, value<68>{0x623b3999u,0x9fd0de25u,0x9u}, value<68>{0xea352969u,0x93d21e5au,0x9u}, value<68>{0xefb40769u,0x87d36022u,0x9u},
		value<68>{0xf14d1a8eu,0x7dd46d7fu,0x9u}, value<68>{0x38bc9791u,0x71d5b234u,0x9u}, value<68>{0x66323845u,0x65d6f886u,0x9u}, value<68>{0xb4d5ae6au,0x5bd809b4u,0x9u},
		value<68>{0xbfc2e118u,0x51d91c07u,0x9u}, value<68>{0x14141b5fu,0x45da66beu,0x9u}, value<68>{0xd88b5e3au,0x3bdb7b9du,0x9u}, value<68>{0x55a130c0u,0x31dc91aau,0x9u},
		value<68>{0x7bb58c9eu,0x25dde0e3u,0x9u}, value<68>{0xa00bafadu,0x1bdef98eu,0x9u}, value<68>{0xce241545u,0x11e0136eu,0x9u}, value<68>{0xb17c87f4u,0x07e12e86u,0x9u},
		value<68>{0xfe7826d9u,0xfde24ad8u,0x8u}, value<68>{0x728716e0u,0xf3e36868u,0x8u}, value<68>{0xd44f125fu,0xe9e48737u,0x8u}, value<68>{0xf3d4dcdcu,0xdfe5a749u,0x8u},
		value<68>{0xaaa6a122u,0xd5e6c8a1u,0x8u}, value<68>{0xdc073fcau,0xcbe7eb41u,0x8u}, value<68>{0x751a94b4u,0xc1e90f2du,0x8u}, value<68>{0x56c8af3cu,0xb9e9f9a7u,0x8u},
		value<68>{0xf75ca51au,0xafeb1feeu,0x8u}, value<68>{0x674e4912u,0xa5ec478au,0x8u}, value<68>{0xbaf12573u,0x9bed707cu,0x8u}, value<68>{0x5e4075aeu,0x93ee5f04u,0x8u},
		value<68>{0xca671b8fu,0x89ef8a67u,0x8u}, value<68>{0x9ff74eadu,0x81f07ae7u,0x8u}, value<68>{0x82351efbu,0x77f1a8c6u,0x8u}, value<68>{0xef477039u,0x6ff29b46u,0x8u},
		value<68>{0xe7be0499u,0x65f3cbabu,0x8u}, value<68>{0x87b5a134u,0x5df4c035u,0x8u}, value<68>{0x9e593772u,0x55f5b5a9u,0x8u}, value<68>{0x218abe2du,0x4bf6e9c7u,0x8u},
		value<68>{0x3d0c6088u,0x43f7e151u,0x8u}, value<68>{0x9cbfcdfbu,0x3bf8d9cbu,0x8u}, value<68>{0x14d593fcu,0x33f9d338u,0x8u}, value<68>{0xef2e56a3u,0x29fb0c56u,0x8u},
		value<68>{0xe9e07f84u,0x21fc07eau,0x8u}, value<68>{0x140fdeb1u,0x19fd0477u,0x8u}, value<68>{0x594ef987u,0x11fe01fdu,0x8u}, value<68>{0xaaea77a2u,0x09ff007fu,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x559588b3u,0xf8010080u,0x7u}, value<68>{0xaeb11bceu,0xf0020202u,0x7u}, value<68>{0x14711455u,0xe8030489u,0x7u},
		value<68>{0x9624d612u,0xe0040815u,0x7u}, value<68>{0x49660330u,0xd8050caau,0x7u}, value<68>{0x74f401b5u,0xd205d0c8u,0x7u}, value<68>{0x962dc63au,0xca06d730u,0x7u},
		value<68>{0xc59e0a15u,0xc207dea6u,0x7u}, value<68>{0x315e1a9du,0xba08e72du,0x7u}, value<68>{0xfd509835u,0xb409ae45u,0x7u}, value<68>{0x2601e777u,0xac0ab8aeu,0x7u},
		value<68>{0xad1abbddu,0xa40bc42cu,0x7u}, value<68>{0x9f7eb98au,0x9e0c8d83u,0x7u}, value<68>{0xcdac5d56u,0x960d9aeeu,0x7u}, value<68>{0xb202ec38u,0x8e0ea976u,0x7u},
		value<68>{0xe0035c3eu,0x880f7518u,0x7u}, value<68>{0xb59e3a07u,0x80108598u,0x7u}, value<68>{0x99bb3cc9u,0x7a1152b7u,0x7u}, value<68>{0xc3d8c369u,0x72126536u,0x7u},
		value<68>{0xf8183f4bu,0x6c1333d7u,0x7u}, value<68>{0x03dbdfadu,0x6414485eu,0x7u}, value<68>{0x4226130au,0x5e151887u,0x7u}, value<68>{0x4d9791cbu,0x5815e95au,0x7u},
		value<68>{0x0aeac0e1u,0x501700d3u,0x7u}, value<68>{0x87c293c9u,0x4a17d336u,0x7u}, value<68>{0x7a91dc29u,0x4418a647u,0x7u}, value<68>{0x2d4d2548u,0x3c19c0c3u,0x7u},
		value<68>{0x3ecade63u,0x361a956du,0x7u}, value<68>{0x8dad5b1cu,0x301b6ac8u,0x7u}, value<68>{0x425a5cb1u,0x2a1c40d6u,0x7u}, value<68>{0x659210e2u,0x221d5f55u,0x7u},
		value<68>{0xee30487bu,0x1c1e3707u,0x7u}, value<68>{0xcdd992e3u,0x161f0f70u,0x7u}, value<68>{0x39dbd566u,0x101fe891u,0x7u}, value<68>{0x6a9a9630u,0x0a20c26au,0x7u},
		value<68>{0x9b998519u,0x04219cfdu,0x7u}, value<68>{0x0b873185u,0xfe22784cu,0x6u}, value<68>{0xfc47ee54u,0xf8235456u,0x6u}, value<68>{0xb300e4c6u,0xf224311fu,0x6u},
		value<68>{0x78235749u,0xec250ea7u,0x6u}, value<68>{0x9778152bu,0xe625ecefu,0x6u}, value<68>{0x602b202cu,0xe026cbf9u,0x6u}, value<68>{0x24d784ffu,0xda27abc6u,0x6u},
		value<68>{0x3b9367b8u,0xd4288c57u,0x6u}, value<68>{0xfdfc4549u,0xce296dadu,0x6u}, value<68>{0xc9436b1au,0xc82a4fcbu,0x6u}, value<68>{0xfe3aa5e3u,0xc22b32b1u,0x6u},
		value<68>{0x016128ecu,0xbc2c1662u,0x6u}, value<68>{0x3af0aee1u,0xb62cfaddu,0x6u}, value<68>{0xfa407f8eu,0xb22d93a0u,0x6u}, value<68>{0x0e9fa299u,0xac2e7972u,0x6u},
		value<68>{0x2ca2a519u,0xa62f6012u,0x6u}, value<68>{0xcaa34783u,0xa0304782u,0x6u}, value<68>{0x6ea1d329u,0x9c30e242u,0x6u}, value<68>{0xd7585b7du,0x9631cb11u,0x6u},
		value<68>{0xb9ee02feu,0x9032b4b5u,0x6u}, value<68>{0x1bd75471u,0x8c3350efu,0x6u}, value<68>{0x81e36fe2u,0x86343bf8u,0x6u}, value<68>{0x7915b3c7u,0x803527dau,0x6u},
		value<68>{0xdece57a9u,0x7c35c594u,0x6u}, value<68>{0x442759b5u,0x7636b2e3u,0x6u}, value<68>{0x7077b15au,0x7037a10eu,0x6u}, value<68>{0x562ff369u,0x6c384051u,0x6u},
		value<68>{0x0f3a89d9u,0x66392ff0u,0x6u}, value<68>{0x2afe3310u,0x6239d02cu,0x6u}, value<68>{0xff206a29u,0x5c3ac142u,0x6u}, value<68>{0x61a91280u,0x583b627bu,0x6u},
		value<68>{0xf4d65824u,0x523c550eu,0x6u}, value<68>{0xbd6efc54u,0x4e3cf746u,0x6u}, value<68>{0xc9b9ffccu,0x483deb5bu,0x6u}, value<68>{0x269be452u,0x443e8e96u,0x6u},
		value<68>{0x7cc414bcu,0x3e3f8431u,0x6u}, value<68>{0xab7691ceu,0x3a402871u,0x6u}, value<68>{0x337a0edfu,0x34411f98u,0x6u}, value<68>{0x8135618au,0x3041c4e1u,0x6u},
		value<68>{0xcb9b1b51u,0x2c426a95u,0x6u}, value<68>{0x04fac7bau,0x264363eeu,0x6u}, value<68>{0x28d73070u,0x22440ab0u,0x6u}, value<68>{0x3401c4edu,0x1e44b1dfu,0x6u},
		value<68>{0x2eb3edcdu,0x1845ad73u,0x6u}, value<68>{0xee6f0be9u,0x144655b4u,0x6u}, value<68>{0x8d69ae53u,0x1046fe65u,0x6u}, value<68>{0x9f3d1e9du,0x0a47fc3fu,0x6u},
		value<68>{0xefbde5ecu,0x0648a607u,0x6u}, value<68>{0x25395b1du,0x02495041u,0x6u}, value<68>{0xd6363273u,0xfe49faebu,0x5u}, value<68>{0xf3724d4eu,0xf84afbc1u,0x5u},
		value<68>{0xf3848a18u,0xf44ba78au,0x5u}, value<68>{0x874d738fu,0xf04c53c7u,0x5u}, value<68>{0x4abb2e84u,0xec4d0078u,0x5u}, value<68>{0xa15932c7u,0xe64e045cu,0x5u},
		value<68>{0x8e39717au,0xe24eb232u,0x5u}, value<68>{0xd651b6eau,0xde4f607eu,0x5u}, value<68>{0x1b3a9e6fu,0xda500f42u,0x5u}, value<68>{0xffd89906u,0xd650be7cu,0x5u},
		value<68>{0x285f7c4eu,0xd2516e30u,0x5u}, value<68>{0x3a561dc2u,0xce521e5cu,0x5u}, value<68>{0xdc99fa69u,0xca52cf01u,0x5u}, value<68>{0xaeea603fu,0xc453d8dfu,0x5u},
		value<68>{0x1ce28f5fu,0xc0548ab8u,0x5u}, value<68>{0x6def86a2u,0xbc553d0cu,0x5u}, value<68>{0x4f2347ebu,0xb855efddu,0x5u}, value<68>{0x6efb7e84u,0xb456a32bu,0x5u},
		value<68>{0x7d657cbfu,0xb05756f7u,0x5u}, value<68>{0x2bc247b0u,0xac580b42u,0x5u}, value<68>{0x2ceab125u,0xa858c00cu,0x5u}, value<68>{0x3533802bu,0xa4597556u,0x5u},
		value<68>{0xfa71a850u,0xa05a2b20u,0x5u}, value<68>{0x33fe8ff3u,0x9c5ae16du,0x5u}, value<68>{0x9abc65c8u,0x985b983bu,0x5u}, value<68>{0xe91a85eeu,0x945c4f8cu,0x5u},
		value<68>{0xdb19eec6u,0x905d0761u,0x5u}, value<68>{0x2e51c5d3u,0x8c5dbfbbu,0x5u}, value<68>{0xa1f3ecf6u,0x885e7899u,0x5u}, value<68>{0x041de91cu,0x865ed53bu,0x5u},
		value<68>{0x926b0015u,0x825f8ee2u,0x5u}, value<68>{0x2642bd8cu,0x7e604911u,0x5u}, value<68>{0x84999fc0u,0x7a6103c7u,0x5u}, value<68>{0x7414523au,0x7661bf06u,0x5u},
		value<68>{0xbd0ca1d1u,0x72627aceu,0x5u}, value<68>{0x299682f7u,0x6e633721u,0x5u}, value<68>{0x6cd26e0eu,0x6c63957eu,0x5u}, value<68>{0x8d6fda26u,0x686452a1u,0x5u},
		value<68>{0xd280c966u,0x64651050u,0x5u}, value<68>{0x0c4d5ab7u,0x6065ce8du,0x5u}, value<68>{0x0cef5ae7u,0x5c668d57u,0x5u}, value<68>{0xa857b4ecu,0x58674cafu,0x5u},
		value<68>{0xb2d3ba85u,0x5667ac91u,0x5u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
		value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u}, value<68>{0x00000000u,0x00000000u,0x8u},
	};
	std::copy(std::begin(mem_init_2), std::end(mem_init_2), &memory_p_rom1.data[0]);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:20.2-20.72
	static const value<47> mem_init_3[1024] {
		value<47>{0x00000000u,0x0000u}, value<47>{0x00008000u,0x0010u}, value<47>{0x00020000u,0x0020u}, value<47>{0x00048000u,0x0030u},
		value<47>{0x00080001u,0x0040u}, value<47>{0x000c8001u,0x0050u}, value<47>{0x00120002u,0x0060u}, value<47>{0x00188004u,0x0070u},
		value<47>{0x00200005u,0x0080u}, value<47>{0x00288008u,0x0090u}, value<47>{0x0032000au,0x00a0u}, value<47>{0x003c800eu,0x00b0u},
		value<47>{0x00480012u,0x00c0u}, value<47>{0x00548017u,0x00d0u}, value<47>{0x0062001du,0x00e0u}, value<47>{0x00708023u,0x00f0u},
		value<47>{0x0080002bu,0x0100u}, value<47>{0x00908033u,0x0110u}, value<47>{0x00a2003du,0x0120u}, value<47>{0x00b48047u,0x0130u},
		value<47>{0x00c80053u,0x0140u}, value<47>{0x00dc8060u,0x0150u}, value<47>{0x00f2006fu,0x0160u}, value<47>{0x0108807fu,0x0170u},
		value<47>{0x01200090u,0x0180u}, value<47>{0x013880a3u,0x0190u}, value<47>{0x015200b7u,0x01a0u}, value<47>{0x016c80cdu,0x01b0u},
		value<47>{0x018800e5u,0x01c0u}, value<47>{0x01a480feu,0x01d0u}, value<47>{0x01c20119u,0x01e0u}, value<47>{0x01e08136u,0x01f0u},
		value<47>{0x02000155u,0x0200u}, value<47>{0x02208176u,0x0210u}, value<47>{0x02420199u,0x0220u}, value<47>{0x026481bfu,0x0230u},
		value<47>{0x028801e6u,0x0240u}, value<47>{0x02ac8210u,0x0250u}, value<47>{0x02d2023cu,0x0260u}, value<47>{0x02f8826au,0x0270u},
		value<47>{0x0320029bu,0x0280u}, value<47>{0x034882ceu,0x0290u}, value<47>{0x03720304u,0x02a0u}, value<47>{0x039c833cu,0x02b0u},
		value<47>{0x03c80377u,0x02c0u}, value<47>{0x03f483b5u,0x02d0u}, value<47>{0x042203f6u,0x02e0u}, value<47>{0x0450843au,0x02f0u},
		value<47>{0x04800480u,0x0300u}, value<47>{0x04b084cau,0x0310u}, value<47>{0x04e20516u,0x0320u}, value<47>{0x05148566u,0x0330u},
		value<47>{0x054805b9u,0x0340u}, value<47>{0x057c860fu,0x0350u}, value<47>{0x05b20668u,0x0360u}, value<47>{0x05e886c5u,0x0370u},
		value<47>{0x06200725u,0x0380u}, value<47>{0x06588789u,0x0390u}, value<47>{0x069207f0u,0x03a0u}, value<47>{0x06cc885bu,0x03b0u},
		value<47>{0x070808cau,0x03c0u}, value<47>{0x0744893cu,0x03d0u}, value<47>{0x078209b3u,0x03e0u}, value<47>{0x07c08a2du,0x03f0u},
		value<47>{0x08000aabu,0x0400u}, value<47>{0x08408b2du,0x0410u}, value<47>{0x08820bb3u,0x0420u}, value<47>{0x08c48c3du,0x0430u},
		value<47>{0x09080ccbu,0x0440u}, value<47>{0x094c8d5eu,0x0450u}, value<47>{0x09920df5u,0x0460u}, value<47>{0x09d88e90u,0x0470u},
		value<47>{0x0a200f30u,0x0480u}, value<47>{0x0a688fd4u,0x0490u}, value<47>{0x0ab2107du,0x04a0u}, value<47>{0x0afc912bu,0x04b0u},
		value<47>{0x0b4811ddu,0x04c0u}, value<47>{0x0b949294u,0x04d0u}, value<47>{0x0be2134fu,0x04e0u}, value<47>{0x0c309410u,0x04f0u},
		value<47>{0x0c8014d5u,0x0500u}, value<47>{0x0cd095a0u,0x0510u}, value<47>{0x0d221670u,0x0520u}, value<47>{0x0d749744u,0x0530u},
		value<47>{0x0dc8181eu,0x0540u}, value<47>{0x0e1c98fdu,0x0550u}, value<47>{0x0e7219e2u,0x0560u}, value<47>{0x0ec89accu,0x0570u},
		value<47>{0x0f201bbbu,0x0580u}, value<47>{0x0f789cb0u,0x0590u}, value<47>{0x0fd21daau,0x05a0u}, value<47>{0x102c9eaau,0x05b0u},
		value<47>{0x10881fb0u,0x05c0u}, value<47>{0x10e4a0bbu,0x05d0u}, value<47>{0x114221ccu,0x05e0u}, value<47>{0x11a0a2e3u,0x05f0u},
		value<47>{0x12002400u,0x0600u}, value<47>{0x1260a523u,0x0610u}, value<47>{0x12c2264cu,0x0620u}, value<47>{0x1324a77cu,0x0630u},
		value<47>{0x138828b1u,0x0640u}, value<47>{0x13eca9edu,0x0650u}, value<47>{0x14522b2fu,0x0660u}, value<47>{0x14b8ac77u,0x0670u},
		value<47>{0x15202dc6u,0x0680u}, value<47>{0x1588af1bu,0x0690u}, value<47>{0x15f23077u,0x06a0u}, value<47>{0x165cb1d9u,0x06b0u},
		value<47>{0x16c83342u,0x06c0u}, value<47>{0x1734b4b2u,0x06d0u}, value<47>{0x17a23629u,0x06e0u}, value<47>{0x1810b7a7u,0x06f0u},
		value<47>{0x1880392bu,0x0700u}, value<47>{0x18f0bab7u,0x0710u}, value<47>{0x19623c49u,0x0720u}, value<47>{0x19d4bde3u,0x0730u},
		value<47>{0x1a483f84u,0x0740u}, value<47>{0x1abcc12cu,0x0750u}, value<47>{0x1b3242dbu,0x0760u}, value<47>{0x1ba8c492u,0x0770u},
		value<47>{0x1c204651u,0x0780u}, value<47>{0x1c98c816u,0x0790u}, value<47>{0x1d1249e4u,0x07a0u}, value<47>{0x1d8ccbb9u,0x07b0u},
		value<47>{0x1e084d95u,0x07c0u}, value<47>{0x1e84cf7au,0x07d0u}, value<47>{0x1f025166u,0x07e0u}, value<47>{0x1f80d35au,0x07f0u},
		value<47>{0x20005556u,0x0800u}, value<47>{0x2080d75au,0x0810u}, value<47>{0x21025966u,0x0820u}, value<47>{0x2184db7au,0x0830u},
		value<47>{0x22085d97u,0x0840u}, value<47>{0x228cdfbbu,0x0850u}, value<47>{0x231261e8u,0x0860u}, value<47>{0x2398e41eu,0x0870u},
		value<47>{0x2420665cu,0x0880u}, value<47>{0x24a8e8a2u,0x0890u}, value<47>{0x25326af1u,0x08a0u}, value<47>{0x25bced48u,0x08b0u},
		value<47>{0x26486fa8u,0x08c0u}, value<47>{0x26d4f211u,0x08d0u}, value<47>{0x27627483u,0x08e0u}, value<47>{0x27f0f6feu,0x08f0u},
		value<47>{0x28807981u,0x0900u}, value<47>{0x2910fc0eu,0x0910u}, value<47>{0x29a27ea3u,0x0920u}, value<47>{0x2a350142u,0x0930u},
		value<47>{0x2ac883eau,0x0940u}, value<47>{0x2b5d069bu,0x0950u}, value<47>{0x2bf28956u,0x0960u}, value<47>{0x2c890c19u,0x0970u},
		value<47>{0x2d208ee7u,0x0980u}, value<47>{0x2db911bdu,0x0990u}, value<47>{0x2e52949eu,0x09a0u}, value<47>{0x2eed1788u,0x09b0u},
		value<47>{0x2f889a7bu,0x09c0u}, value<47>{0x30251d79u,0x09d0u}, value<47>{0x30c2a080u,0x09e0u}, value<47>{0x31612391u,0x09f0u},
		value<47>{0x3200a6acu,0x0a00u}, value<47>{0x32a129d1u,0x0a10u}, value<47>{0x3342ad00u,0x0a20u}, value<47>{0x33e5303au,0x0a30u},
		value<47>{0x3488b37du,0x0a40u}, value<47>{0x352d36cbu,0x0a50u}, value<47>{0x35d2ba23u,0x0a60u}, value<47>{0x36793d85u,0x0a70u},
		value<47>{0x3720c0f2u,0x0a80u}, value<47>{0x37c94469u,0x0a90u}, value<47>{0x3872c7ebu,0x0aa0u}, value<47>{0x391d4b78u,0x0ab0u},
		value<47>{0x39c8cf0fu,0x0ac0u}, value<47>{0x3a7552b1u,0x0ad0u}, value<47>{0x3b22d65eu,0x0ae0u}, value<47>{0x3bd15a15u,0x0af0u},
		value<47>{0x3c80ddd8u,0x0b00u}, value<47>{0x3d3161a5u,0x0b10u}, value<47>{0x3de2e57eu,0x0b20u}, value<47>{0x3e956962u,0x0b30u},
		value<47>{0x3f48ed51u,0x0b40u}, value<47>{0x3ffd714bu,0x0b50u}, value<47>{0x40b2f550u,0x0b60u}, value<47>{0x41697961u,0x0b70u},
		value<47>{0x4220fd7eu,0x0b80u}, value<47>{0x42d981a5u,0x0b90u}, value<47>{0x439305d9u,0x0ba0u}, value<47>{0x444d8a18u,0x0bb0u},
		value<47>{0x45090e62u,0x0bc0u}, value<47>{0x45c592b9u,0x0bd0u}, value<47>{0x4683171bu,0x0be0u}, value<47>{0x47419b89u,0x0bf0u},
		value<47>{0x48012003u,0x0c00u}, value<47>{0x48c1a489u,0x0c10u}, value<47>{0x4983291cu,0x0c20u}, value<47>{0x4a45adbau,0x0c30u},
		value<47>{0x4b093264u,0x0c40u}, value<47>{0x4bcdb71bu,0x0c50u}, value<47>{0x4c933bdeu,0x0c60u}, value<47>{0x4d59c0adu,0x0c70u},
		value<47>{0x4e214589u,0x0c80u}, value<47>{0x4ee9ca72u,0x0c90u}, value<47>{0x4fb34f67u,0x0ca0u}, value<47>{0x507dd468u,0x0cb0u},
		value<47>{0x51495976u,0x0cc0u}, value<47>{0x5215de91u,0x0cd0u}, value<47>{0x52e363b9u,0x0ce0u}, value<47>{0x53b1e8eeu,0x0cf0u},
		value<47>{0x54816e2fu,0x0d00u}, value<47>{0x5551f37eu,0x0d10u}, value<47>{0x562378dau,0x0d20u}, value<47>{0x56f5fe42u,0x0d30u},
		value<47>{0x57c983b8u,0x0d40u}, value<47>{0x589e093cu,0x0d50u}, value<47>{0x59738eccu,0x0d60u}, value<47>{0x5a4a146au,0x0d70u},
		value<47>{0x5b219a15u,0x0d80u}, value<47>{0x5bfa1fceu,0x0d90u}, value<47>{0x5cd3a595u,0x0da0u}, value<47>{0x5dae2b69u,0x0db0u},
		value<47>{0x5e89b14au,0x0dc0u}, value<47>{0x5f66373au,0x0dd0u}, value<47>{0x6043bd37u,0x0de0u}, value<47>{0x61224342u,0x0df0u},
		value<47>{0x6201c95cu,0x0e00u}, value<47>{0x62e24f83u,0x0e10u}, value<47>{0x63c3d5b8u,0x0e20u}, value<47>{0x64a65bfbu,0x0e30u},
		value<47>{0x6589e24du,0x0e40u}, value<47>{0x666e68acu,0x0e50u}, value<47>{0x6753ef1bu,0x0e60u}, value<47>{0x683a7597u,0x0e70u},
		value<47>{0x6921fc22u,0x0e80u}, value<47>{0x6a0a82bbu,0x0e90u}, value<47>{0x6af40963u,0x0ea0u}, value<47>{0x6bde901au,0x0eb0u},
		value<47>{0x6cca16dfu,0x0ec0u}, value<47>{0x6db69db3u,0x0ed0u}, value<47>{0x6ea42496u,0x0ee0u}, value<47>{0x6f92ab88u,0x0ef0u},
		value<47>{0x70823288u,0x0f00u}, value<47>{0x7172b998u,0x0f10u}, value<47>{0x726440b7u,0x0f20u}, value<47>{0x7356c7e4u,0x0f30u},
		value<47>{0x744a4f21u,0x0f40u}, value<47>{0x753ed66eu,0x0f50u}, value<47>{0x76345dc9u,0x0f60u}, value<47>{0x772ae534u,0x0f70u},
		value<47>{0x78226cafu,0x0f80u}, value<47>{0x791af439u,0x0f90u}, value<47>{0x7a147bd2u,0x0fa0u}, value<47>{0x7b0f037bu,0x0fb0u},
		value<47>{0x7c0a8b34u,0x0fc0u}, value<47>{0x7d0712fdu,0x0fd0u}, value<47>{0x7e049ad5u,0x0fe0u}, value<47>{0x7f0322bdu,0x0ff0u},
		value<47>{0x8002aab5u,0x1000u}, value<47>{0x810332beu,0x1010u}, value<47>{0x8204bad6u,0x1020u}, value<47>{0x830742feu,0x1030u},
		value<47>{0x840acb37u,0x1040u}, value<47>{0x850f537fu,0x1050u}, value<47>{0x8614dbd9u,0x1060u}, value<47>{0x871b6442u,0x1070u},
		value<47>{0x8822ecbcu,0x1080u}, value<47>{0x892b7547u,0x1090u}, value<47>{0x8a34fde2u,0x10a0u}, value<47>{0x8b3f868du,0x10b0u},
		value<47>{0x8c4b0f49u,0x10c0u}, value<47>{0x8d579817u,0x10d0u}, value<47>{0x8e6520f4u,0x10e0u}, value<47>{0x8f73a9e3u,0x10f0u},
		value<47>{0x908332e3u,0x1100u}, value<47>{0x9193bbf4u,0x1110u}, value<47>{0x92a54515u,0x1120u}, value<47>{0x93b7ce48u,0x1130u},
		value<47>{0x94cb578cu,0x1140u}, value<47>{0x95dfe0e2u,0x1150u}, value<47>{0x96f56a48u,0x1160u}, value<47>{0x980bf3c0u,0x1170u},
		value<47>{0x99237d4au,0x1180u}, value<47>{0x9a3c06e5u,0x1190u}, value<47>{0x9b559091u,0x11a0u}, value<47>{0x9c701a50u,0x11b0u},
		value<47>{0x9d8ba41fu,0x11c0u}, value<47>{0x9ea82e01u,0x11d0u}, value<47>{0x9fc5b7f5u,0x11e0u}, value<47>{0xa0e441fau,0x11f0u},
		value<47>{0xa203cc11u,0x1200u}, value<47>{0xa324563au,0x1210u}, value<47>{0xa445e076u,0x1220u}, value<47>{0xa5686ac3u,0x1230u},
		value<47>{0xa68bf523u,0x1240u}, value<47>{0xa7b07f95u,0x1250u}, value<47>{0xa8d60a19u,0x1260u}, value<47>{0xa9fc94afu,0x1270u},
		value<47>{0xab241f58u,0x1280u}, value<47>{0xac4caa14u,0x1290u}, value<47>{0xad7634e2u,0x12a0u}, value<47>{0xaea0bfc3u,0x12b0u},
		value<47>{0xafcc4ab6u,0x12c0u}, value<47>{0xb0f8d5bcu,0x12d0u}, value<47>{0xb22660d5u,0x12e0u}, value<47>{0xb354ec01u,0x12f0u},
		value<47>{0xb4847740u,0x1300u}, value<47>{0xb5b50292u,0x1310u}, value<47>{0xb6e68df7u,0x1320u}, value<47>{0xb819196fu,0x1330u},
		value<47>{0xb94ca4fau,0x1340u}, value<47>{0xba813098u,0x1350u}, value<47>{0xbbb6bc4au,0x1360u}, value<47>{0xbced480fu,0x1370u},
		value<47>{0xbe24d3e8u,0x1380u}, value<47>{0xbf5d5fd4u,0x1390u}, value<47>{0xc096ebd3u,0x13a0u}, value<47>{0xc1d177e6u,0x13b0u},
		value<47>{0xc30d040du,0x13c0u}, value<47>{0xc4499048u,0x13d0u}, value<47>{0xc5871c97u,0x13e0u}, value<47>{0xc6c5a8f9u,0x13f0u},
		value<47>{0xc805356fu,0x1400u}, value<47>{0xc945c1fau,0x1410u}, value<47>{0xca874e98u,0x1420u}, value<47>{0xcbc9db4bu,0x1430u},
		value<47>{0xcd0d6811u,0x1440u}, value<47>{0xce51f4ecu,0x1450u}, value<47>{0xcf9781dcu,0x1460u}, value<47>{0xd0de0edfu,0x1470u},
		value<47>{0xd2259bf7u,0x1480u}, value<47>{0xd36e2924u,0x1490u}, value<47>{0xd4b7b665u,0x14a0u}, value<47>{0xd60243bbu,0x14b0u},
		value<47>{0xd74dd126u,0x14c0u}, value<47>{0xd89a5ea5u,0x14d0u}, value<47>{0xd9e7ec39u,0x14e0u}, value<47>{0xdb3679e2u,0x14f0u},
		value<47>{0xdc8607a0u,0x1500u}, value<47>{0xddd69573u,0x1510u}, value<47>{0xdf28235au,0x1520u}, value<47>{0xe07ab158u,0x1530u},
		value<47>{0xe1ce3f6au,0x1540u}, value<47>{0xe322cd91u,0x1550u}, value<47>{0xe4785bceu,0x1560u}, value<47>{0xe5ceea20u,0x1570u},
		value<47>{0xe7267888u,0x1580u}, value<47>{0xe87f0705u,0x1590u}, value<47>{0xe9d89598u,0x15a0u}, value<47>{0xeb332440u,0x15b0u},
		value<47>{0xec8eb2feu,0x15c0u}, value<47>{0xedeb41d2u,0x15d0u}, value<47>{0xef48d0bcu,0x15e0u}, value<47>{0xf0a75fbbu,0x15f0u},
		value<47>{0xf206eed1u,0x1600u}, value<47>{0xf3677dfcu,0x1610u}, value<47>{0xf4c90d3eu,0x1620u}, value<47>{0xf62b9c95u,0x1630u},
		value<47>{0xf78f2c03u,0x1640u}, value<47>{0xf8f3bb87u,0x1650u}, value<47>{0xfa594b22u,0x1660u}, value<47>{0xfbbfdad2u,0x1670u},
		value<47>{0xfd276a9au,0x1680u}, value<47>{0xfe8ffa77u,0x1690u}, value<47>{0xfff98a6cu,0x16a0u}, value<47>{0x01641a77u,0x16b1u},
		value<47>{0x02cfaa98u,0x16c1u}, value<47>{0x043c3ad1u,0x16d1u}, value<47>{0x05a9cb20u,0x16e1u}, value<47>{0x07185b86u,0x16f1u},
		value<47>{0x0887ec03u,0x1701u}, value<47>{0x09f87c97u,0x1711u}, value<47>{0x0b6a0d42u,0x1721u}, value<47>{0x0cdc9e04u,0x1731u},
		value<47>{0x0e502edeu,0x1741u}, value<47>{0x0fc4bfceu,0x1751u}, value<47>{0x113a50d6u,0x1761u}, value<47>{0x12b0e1f6u,0x1771u},
		value<47>{0x1428732cu,0x1781u}, value<47>{0x15a1047bu,0x1791u}, value<47>{0x171a95e0u,0x17a1u}, value<47>{0x1895275eu,0x17b1u},
		value<47>{0x1a10b8f3u,0x17c1u}, value<47>{0x1b8d4aa0u,0x17d1u}, value<47>{0x1d0adc65u,0x17e1u}, value<47>{0x1e896e41u,0x17f1u},
		value<47>{0x20090036u,0x1801u}, value<47>{0x21899243u,0x1811u}, value<47>{0x230b2467u,0x1821u}, value<47>{0x248db6a4u,0x1831u},
		value<47>{0x261148f9u,0x1841u}, value<47>{0x2795db66u,0x1851u}, value<47>{0x291b6decu,0x1861u}, value<47>{0x2aa2008au,0x1871u},
		value<47>{0x2c299340u,0x1881u}, value<47>{0x2db2260fu,0x1891u}, value<47>{0x2f3bb8f6u,0x18a1u}, value<47>{0x30c64bf6u,0x18b1u},
		value<47>{0x3251df0fu,0x18c1u}, value<47>{0x33de7241u,0x18d1u}, value<47>{0x356c058bu,0x18e1u}, value<47>{0x36fa98eeu,0x18f1u},
		value<47>{0x388a2c6au,0x1901u}, value<47>{0x3a1abfffu,0x1911u}, value<47>{0x3bac53aeu,0x1921u}, value<47>{0x3d3ee775u,0x1931u},
		value<47>{0x3ed27b55u,0x1941u}, value<47>{0x40670f4fu,0x1951u}, value<47>{0x41fca362u,0x1961u}, value<47>{0x4393378fu,0x1971u},
		value<47>{0x452acbd5u,0x1981u}, value<47>{0x46c36034u,0x1991u}, value<47>{0x485cf4adu,0x19a1u}, value<47>{0x49f78940u,0x19b1u},
		value<47>{0x4b931decu,0x19c1u}, value<47>{0x4d2fb2b2u,0x19d1u}, value<47>{0x4ecd4792u,0x19e1u}, value<47>{0x506bdc8cu,0x19f1u},
		value<47>{0x520b71a0u,0x1a01u}, value<47>{0x53ac06cdu,0x1a11u}, value<47>{0x554d9c15u,0x1a21u}, value<47>{0x56f03177u,0x1a31u},
		value<47>{0x5893c6f3u,0x1a41u}, value<47>{0x5a385c8au,0x1a51u}, value<47>{0x5bddf23au,0x1a61u}, value<47>{0x5d848805u,0x1a71u},
		value<47>{0x5f2c1debu,0x1a81u}, value<47>{0x60d4b3ebu,0x1a91u}, value<47>{0x627e4a06u,0x1aa1u}, value<47>{0x6428e03bu,0x1ab1u},
		value<47>{0x65d4768bu,0x1ac1u}, value<47>{0x67810cf5u,0x1ad1u}, value<47>{0x692ea37bu,0x1ae1u}, value<47>{0x6add3a1bu,0x1af1u},
		value<47>{0x6c8cd0d7u,0x1b01u}, value<47>{0x6e3d67adu,0x1b11u}, value<47>{0x6feefe9eu,0x1b21u}, value<47>{0x71a195abu,0x1b31u},
		value<47>{0x73552cd2u,0x1b41u}, value<47>{0x7509c415u,0x1b51u}, value<47>{0x76bf5b74u,0x1b61u}, value<47>{0x7875f2edu,0x1b71u},
		value<47>{0x7a2d8a82u,0x1b81u}, value<47>{0x7be62233u,0x1b91u}, value<47>{0x7d9fb9ffu,0x1ba1u}, value<47>{0x7f5a51e7u,0x1bb1u},
		value<47>{0x8115e9ebu,0x1bc1u}, value<47>{0x82d2820au,0x1bd1u}, value<47>{0x84901a45u,0x1be1u}, value<47>{0x864eb29cu,0x1bf1u},
		value<47>{0x880e4b0fu,0x1c01u}, value<47>{0x89cee39eu,0x1c11u}, value<47>{0x8b907c49u,0x1c21u}, value<47>{0x8d531510u,0x1c31u},
		value<47>{0x8f16adf3u,0x1c41u}, value<47>{0x90db46f3u,0x1c51u}, value<47>{0x92a0e00eu,0x1c61u}, value<47>{0x94677947u,0x1c71u},
		value<47>{0x962f129bu,0x1c81u}, value<47>{0x97f7ac0du,0x1c91u}, value<47>{0x99c1459au,0x1ca1u}, value<47>{0x9b8bdf45u,0x1cb1u},
		value<47>{0x9d57790cu,0x1cc1u}, value<47>{0x9f2412f0u,0x1cd1u}, value<47>{0xa0f1acf0u,0x1ce1u}, value<47>{0xa2c0470eu,0x1cf1u},
		value<47>{0xa48fe148u,0x1d01u}, value<47>{0xa6607ba0u,0x1d11u}, value<47>{0xa8321615u,0x1d21u}, value<47>{0xaa04b0a6u,0x1d31u},
		value<47>{0xabd84b55u,0x1d41u}, value<47>{0xadace621u,0x1d51u}, value<47>{0xaf82810bu,0x1d61u}, value<47>{0xb1591c12u,0x1d71u},
		value<47>{0xb330b736u,0x1d81u}, value<47>{0xb5095278u,0x1d91u}, value<47>{0xb6e2edd7u,0x1da1u}, value<47>{0xb8bd8954u,0x1db1u},
		value<47>{0xba9924efu,0x1dc1u}, value<47>{0xbc75c0a7u,0x1dd1u}, value<47>{0xbe535c7eu,0x1de1u}, value<47>{0xc031f872u,0x1df1u},
		value<47>{0xc2119484u,0x1e01u}, value<47>{0xc3f230b4u,0x1e11u}, value<47>{0xc5d3cd02u,0x1e21u}, value<47>{0xc7b6696eu,0x1e31u},
		value<47>{0xc99a05f9u,0x1e41u}, value<47>{0xcb7ea2a2u,0x1e51u}, value<47>{0xcd643f69u,0x1e61u}, value<47>{0xcf4adc4eu,0x1e71u},
		value<47>{0xd1327952u,0x1e81u}, value<47>{0xd31b1675u,0x1e91u}, value<47>{0xd504b3b6u,0x1ea1u}, value<47>{0xd6ef5115u,0x1eb1u},
		value<47>{0xd8daee94u,0x1ec1u}, value<47>{0xdac78c31u,0x1ed1u}, value<47>{0xdcb529edu,0x1ee1u}, value<47>{0xdea3c7c7u,0x1ef1u},
		value<47>{0xe09365c1u,0x1f01u}, value<47>{0xe28403dau,0x1f11u}, value<47>{0xe475a212u,0x1f21u}, value<47>{0xe6684068u,0x1f31u},
		value<47>{0xe85bdedfu,0x1f41u}, value<47>{0xea507d74u,0x1f51u}, value<47>{0xec461c29u,0x1f61u}, value<47>{0xee3cbafdu,0x1f71u},
		value<47>{0xf03459f0u,0x1f81u}, value<47>{0xf22cf903u,0x1f91u}, value<47>{0xf4269836u,0x1fa1u}, value<47>{0xf6213788u,0x1fb1u},
		value<47>{0xf81cd6fau,0x1fc1u}, value<47>{0xfa19768cu,0x1fd1u}, value<47>{0xfc17163du,0x1fe1u}, value<47>{0xfe15b60fu,0x1ff1u},
		value<47>{0x00155600u,0x2002u}, value<47>{0x0215f611u,0x2012u}, value<47>{0x04179643u,0x2022u}, value<47>{0x061a3694u,0x2032u},
		value<47>{0x081dd706u,0x2042u}, value<47>{0x0a227798u,0x2052u}, value<47>{0x0c28184au,0x2062u}, value<47>{0x0e2eb91du,0x2072u},
		value<47>{0x10365a10u,0x2082u}, value<47>{0x123efb24u,0x2092u}, value<47>{0x14489c58u,0x20a2u}, value<47>{0x16533dadu,0x20b2u},
		value<47>{0x185edf23u,0x20c2u}, value<47>{0x1a6b80b9u,0x20d2u}, value<47>{0x1c792270u,0x20e2u}, value<47>{0x1e87c448u,0x20f2u},
		value<47>{0x20976641u,0x2102u}, value<47>{0x22a8085bu,0x2112u}, value<47>{0x24b9aa96u,0x2122u}, value<47>{0x26cc4cf2u,0x2132u},
		value<47>{0x28dfef70u,0x2142u}, value<47>{0x2af4920eu,0x2152u}, value<47>{0x2d0a34ceu,0x2162u}, value<47>{0x2f20d7b0u,0x2172u},
		value<47>{0x31387ab2u,0x2182u}, value<47>{0x33511dd7u,0x2192u}, value<47>{0x356ac11du,0x21a2u}, value<47>{0x37856484u,0x21b2u},
		value<47>{0x39a1080du,0x21c2u}, value<47>{0x3bbdabb8u,0x21d2u}, value<47>{0x3ddb4f85u,0x21e2u}, value<47>{0x3ff9f374u,0x21f2u},
		value<47>{0x42199784u,0x2202u}, value<47>{0x443a3bb7u,0x2212u}, value<47>{0x465be00bu,0x2222u}, value<47>{0x487e8482u,0x2232u},
		value<47>{0x4aa2291bu,0x2242u}, value<47>{0x4cc6cdd7u,0x2252u}, value<47>{0x4eec72b4u,0x2262u}, value<47>{0x511317b4u,0x2272u},
		value<47>{0x533abcd7u,0x2282u}, value<47>{0x5563621cu,0x2292u}, value<47>{0x578d0783u,0x22a2u}, value<47>{0x59b7ad0du,0x22b2u},
		value<47>{0x5be352bau,0x22c2u}, value<47>{0x5e0ff88au,0x22d2u}, value<47>{0x603d9e7cu,0x22e2u}, value<47>{0x626c4491u,0x22f2u},
		value<47>{0x649beacau,0x2302u}, value<47>{0x66cc9125u,0x2312u}, value<47>{0x68fe37a3u,0x2322u}, value<47>{0x6b30de45u,0x2332u},
		value<47>{0x6d648509u,0x2342u}, value<47>{0x6f992bf1u,0x2352u}, value<47>{0x71ced2fcu,0x2362u}, value<47>{0x74057a2bu,0x2372u},
		value<47>{0x763d217du,0x2382u}, value<47>{0x7875c8f3u,0x2392u}, value<47>{0x7aaf708cu,0x23a2u}, value<47>{0x7cea1849u,0x23b2u},
		value<47>{0x7f25c029u,0x23c2u}, value<47>{0x8162682du,0x23d2u}, value<47>{0x83a01056u,0x23e2u}, value<47>{0x85deb8a2u,0x23f2u},
		value<47>{0x881e6111u,0x2402u}, value<47>{0x8a5f09a5u,0x2412u}, value<47>{0x8ca0b25du,0x2422u}, value<47>{0x8ee35b39u,0x2432u},
		value<47>{0x9127043au,0x2442u}, value<47>{0x936bad5eu,0x2452u}, value<47>{0x95b156a7u,0x2462u}, value<47>{0x97f80015u,0x2472u},
		value<47>{0x9a3fa9a6u,0x2482u}, value<47>{0x9c88535cu,0x2492u}, value<47>{0x9ed1fd37u,0x24a2u}, value<47>{0xa11ca737u,0x24b2u},
		value<47>{0xa368515bu,0x24c2u}, value<47>{0xa5b4fba4u,0x24d2u}, value<47>{0xa802a612u,0x24e2u}, value<47>{0xaa5150a4u,0x24f2u},
		value<47>{0xaca0fb5cu,0x2502u}, value<47>{0xaef1a638u,0x2512u}, value<47>{0xb143513au,0x2522u}, value<47>{0xb395fc61u,0x2532u},
		value<47>{0xb5e9a7adu,0x2542u}, value<47>{0xb83e531eu,0x2552u}, value<47>{0xba93feb5u,0x2562u}, value<47>{0xbceaaa71u,0x2572u},
		value<47>{0xbf425652u,0x2582u}, value<47>{0xc19b0259u,0x2592u}, value<47>{0xc3f4ae85u,0x25a2u}, value<47>{0xc64f5ad7u,0x25b2u},
		value<47>{0xc8ab074fu,0x25c2u}, value<47>{0xcb07b3edu,0x25d2u}, value<47>{0xcd6560b0u,0x25e2u}, value<47>{0xcfc40d9au,0x25f2u},
		value<47>{0xd223baa9u,0x2602u}, value<47>{0xd48467deu,0x2612u}, value<47>{0xd6e61539u,0x2622u}, value<47>{0xd948c2bbu,0x2632u},
		value<47>{0xdbac7062u,0x2642u}, value<47>{0xde111e30u,0x2652u}, value<47>{0xe076cc25u,0x2662u}, value<47>{0xe2dd7a3fu,0x2672u},
		value<47>{0xe5452880u,0x2682u}, value<47>{0xe7add6e8u,0x2692u}, value<47>{0xea178576u,0x26a2u}, value<47>{0xec82342bu,0x26b2u},
		value<47>{0xeeede306u,0x26c2u}, value<47>{0xf15a9209u,0x26d2u}, value<47>{0xf3c84132u,0x26e2u}, value<47>{0xf636f082u,0x26f2u},
		value<47>{0xf8a69ff9u,0x2702u}, value<47>{0xfb174f97u,0x2712u}, value<47>{0xfd88ff5cu,0x2722u}, value<47>{0xfffbaf48u,0x2732u},
		value<47>{0x026f5f5bu,0x2743u}, value<47>{0x04e40f96u,0x2753u}, value<47>{0x0759bff8u,0x2763u}, value<47>{0x09d07081u,0x2773u},
		value<47>{0x0c482132u,0x2783u}, value<47>{0x0ec0d20au,0x2793u}, value<47>{0x113a830au,0x27a3u}, value<47>{0x13b53431u,0x27b3u},
		value<47>{0x1630e580u,0x27c3u}, value<47>{0x18ad96f7u,0x27d3u}, value<47>{0x1b2b4896u,0x27e3u}, value<47>{0x1da9fa5du,0x27f3u},
		value<47>{0x2029ac4bu,0x2803u}, value<47>{0x22aa5e62u,0x2813u}, value<47>{0x252c10a1u,0x2823u}, value<47>{0x27aec308u,0x2833u},
		value<47>{0x2a327597u,0x2843u}, value<47>{0x2cb7284eu,0x2853u}, value<47>{0x2f3cdb2du,0x2863u}, value<47>{0x31c38e35u,0x2873u},
		value<47>{0x344b4166u,0x2883u}, value<47>{0x36d3f4bfu,0x2893u}, value<47>{0x395da840u,0x28a3u}, value<47>{0x3be85bebu,0x28b3u},
		value<47>{0x3e740fbeu,0x28c3u}, value<47>{0x4100c3b9u,0x28d3u}, value<47>{0x438e77deu,0x28e3u}, value<47>{0x461d2c2bu,0x28f3u},
		value<47>{0x48ace0a1u,0x2903u}, value<47>{0x4b3d9541u,0x2913u}, value<47>{0x4dcf4a09u,0x2923u}, value<47>{0x5061fefbu,0x2933u},
		value<47>{0x52f5b415u,0x2943u}, value<47>{0x558a6959u,0x2953u}, value<47>{0x58201ec7u,0x2963u}, value<47>{0x5ab6d45du,0x2973u},
		value<47>{0x5d4e8a1du,0x2983u}, value<47>{0x5fe74007u,0x2993u}, value<47>{0x6280f61au,0x29a3u}, value<47>{0x651bac57u,0x29b3u},
		value<47>{0x67b762beu,0x29c3u}, value<47>{0x6a54194eu,0x29d3u}, value<47>{0x6cf1d008u,0x29e3u}, value<47>{0x6f9086edu,0x29f3u},
		value<47>{0x72303dfbu,0x2a03u}, value<47>{0x74d0f533u,0x2a13u}, value<47>{0x7772ac95u,0x2a23u}, value<47>{0x7a156421u,0x2a33u},
		value<47>{0x7cb91bd7u,0x2a43u}, value<47>{0x7f5dd3b8u,0x2a53u}, value<47>{0x82038bc3u,0x2a63u}, value<47>{0x84aa43f9u,0x2a73u},
		value<47>{0x8751fc58u,0x2a83u}, value<47>{0x89fab4e3u,0x2a93u}, value<47>{0x8ca46d98u,0x2aa3u}, value<47>{0x8f4f2677u,0x2ab3u},
		value<47>{0x91fadf82u,0x2ac3u}, value<47>{0x94a798b7u,0x2ad3u}, value<47>{0x97555217u,0x2ae3u}, value<47>{0x9a040ba1u,0x2af3u},
		value<47>{0x9cb3c557u,0x2b03u}, value<47>{0x9f647f38u,0x2b13u}, value<47>{0xa2163944u,0x2b23u}, value<47>{0xa4c8f37bu,0x2b33u},
		value<47>{0xa77cadddu,0x2b43u}, value<47>{0xaa31686au,0x2b53u}, value<47>{0xace72323u,0x2b63u}, value<47>{0xaf9dde07u,0x2b73u},
		value<47>{0xb2559917u,0x2b83u}, value<47>{0xb50e5452u,0x2b93u}, value<47>{0xb7c80fb9u,0x2ba3u}, value<47>{0xba82cb4bu,0x2bb3u},
		value<47>{0xbd3e8709u,0x2bc3u}, value<47>{0xbffb42f3u,0x2bd3u}, value<47>{0xc2b8ff08u,0x2be3u}, value<47>{0xc577bb4au,0x2bf3u},
		value<47>{0xc83777b7u,0x2c03u}, value<47>{0xcaf83451u,0x2c13u}, value<47>{0xcdb9f117u,0x2c23u}, value<47>{0xd07cae08u,0x2c33u},
		value<47>{0xd3406b26u,0x2c43u}, value<47>{0xd6052870u,0x2c53u}, value<47>{0xd8cae5e7u,0x2c63u}, value<47>{0xdb91a38au,0x2c73u},
		value<47>{0xde596159u,0x2c83u}, value<47>{0xe1221f55u,0x2c93u}, value<47>{0xe3ebdd7du,0x2ca3u}, value<47>{0xe6b69bd2u,0x2cb3u},
		value<47>{0xe9825a54u,0x2cc3u}, value<47>{0xec4f1903u,0x2cd3u}, value<47>{0xef1cd7deu,0x2ce3u}, value<47>{0xf1eb96e6u,0x2cf3u},
		value<47>{0xf4bb561cu,0x2d03u}, value<47>{0xf78c157eu,0x2d13u}, value<47>{0xfa5dd50du,0x2d23u}, value<47>{0xfd3094c9u,0x2d33u},
		value<47>{0x000454b3u,0x2d44u}, value<47>{0x02d914cau,0x2d54u}, value<47>{0x05aed50eu,0x2d64u}, value<47>{0x08859580u,0x2d74u},
		value<47>{0x0b5d561fu,0x2d84u}, value<47>{0x0e3616ecu,0x2d94u}, value<47>{0x110fd7e6u,0x2da4u}, value<47>{0x13ea990eu,0x2db4u},
		value<47>{0x16c65a63u,0x2dc4u}, value<47>{0x19a31be6u,0x2dd4u}, value<47>{0x1c80dd98u,0x2de4u}, value<47>{0x1f5f9f77u,0x2df4u},
		value<47>{0x223f6184u,0x2e04u}, value<47>{0x252023bfu,0x2e14u}, value<47>{0x2801e628u,0x2e24u}, value<47>{0x2ae4a8bfu,0x2e34u},
		value<47>{0x2dc86b84u,0x2e44u}, value<47>{0x30ad2e78u,0x2e54u}, value<47>{0x3392f19au,0x2e64u}, value<47>{0x3679b4eau,0x2e74u},
		value<47>{0x39617869u,0x2e84u}, value<47>{0x3c4a3c16u,0x2e94u}, value<47>{0x3f33fff2u,0x2ea4u}, value<47>{0x421ec3fdu,0x2eb4u},
		value<47>{0x450a8836u,0x2ec4u}, value<47>{0x47f74c9eu,0x2ed4u}, value<47>{0x4ae51135u,0x2ee4u}, value<47>{0x4dd3d5fbu,0x2ef4u},
		value<47>{0x50c39af0u,0x2f04u}, value<47>{0x53b46013u,0x2f14u}, value<47>{0x56a62566u,0x2f24u}, value<47>{0x5998eae8u,0x2f34u},
		value<47>{0x5c8cb099u,0x2f44u}, value<47>{0x5f81767au,0x2f54u}, value<47>{0x62773c8au,0x2f64u}, value<47>{0x656e02c9u,0x2f74u},
		value<47>{0x6865c937u,0x2f84u}, value<47>{0x6b5e8fd5u,0x2f94u}, value<47>{0x6e5856a3u,0x2fa4u}, value<47>{0x71531da1u,0x2fb4u},
		value<47>{0x744ee4ceu,0x2fc4u}, value<47>{0x774bac2au,0x2fd4u}, value<47>{0x7a4973b7u,0x2fe4u}, value<47>{0x7d483b74u,0x2ff4u},
		value<47>{0x80480360u,0x3004u}, value<47>{0x8348cb7du,0x3014u}, value<47>{0x864a93c9u,0x3024u}, value<47>{0x894d5c46u,0x3034u},
		value<47>{0x8c5124f3u,0x3044u}, value<47>{0x8f55edd0u,0x3054u}, value<47>{0x925bb6deu,0x3064u}, value<47>{0x9562801cu,0x3074u},
		value<47>{0x986a498au,0x3084u}, value<47>{0x9b731329u,0x3094u}, value<47>{0x9e7cdcf8u,0x30a4u}, value<47>{0xa187a6f9u,0x30b4u},
		value<47>{0xa4937129u,0x30c4u}, value<47>{0xa7a03b8bu,0x30d4u}, value<47>{0xaaae061du,0x30e4u}, value<47>{0xadbcd0e1u,0x30f4u},
		value<47>{0xb0cc9bd5u,0x3104u}, value<47>{0xb3dd66fau,0x3114u}, value<47>{0xb6ef3251u,0x3124u}, value<47>{0xba01fdd8u,0x3134u},
		value<47>{0xbd15c991u,0x3144u}, value<47>{0xc02a957bu,0x3154u}, value<47>{0xc3406196u,0x3164u}, value<47>{0xc6572de3u,0x3174u},
		value<47>{0xc96efa61u,0x3184u}, value<47>{0xcc87c711u,0x3194u}, value<47>{0xcfa193f2u,0x31a4u}, value<47>{0xd2bc6105u,0x31b4u},
		value<47>{0xd5d82e4au,0x31c4u}, value<47>{0xd8f4fbc0u,0x31d4u}, value<47>{0xdc12c969u,0x31e4u}, value<47>{0xdf319743u,0x31f4u},
		value<47>{0xe251654fu,0x3204u}, value<47>{0xe572338du,0x3214u}, value<47>{0xe89401fdu,0x3224u}, value<47>{0xebb6d09fu,0x3234u},
		value<47>{0xeeda9f74u,0x3244u}, value<47>{0xf1ff6e7bu,0x3254u}, value<47>{0xf5253db4u,0x3264u}, value<47>{0xf84c0d1fu,0x3274u},
		value<47>{0xfb73dcbdu,0x3284u}, value<47>{0xfe9cac8eu,0x3294u}, value<47>{0x01c67c91u,0x32a5u}, value<47>{0x04f14cc7u,0x32b5u},
		value<47>{0x081d1d2fu,0x32c5u}, value<47>{0x0b49edcau,0x32d5u}, value<47>{0x0e77be98u,0x32e5u}, value<47>{0x11a68f99u,0x32f5u},
		value<47>{0x14d660cdu,0x3305u}, value<47>{0x18073234u,0x3315u}, value<47>{0x1b3903ceu,0x3325u}, value<47>{0x1e6bd59bu,0x3335u},
		value<47>{0x219fa79cu,0x3345u}, value<47>{0x24d479cfu,0x3355u}, value<47>{0x280a4c36u,0x3365u}, value<47>{0x2b411ed1u,0x3375u},
		value<47>{0x2e78f19eu,0x3385u}, value<47>{0x31b1c4a0u,0x3395u}, value<47>{0x34eb97d5u,0x33a5u}, value<47>{0x38266b3du,0x33b5u},
		value<47>{0x3b623edau,0x33c5u}, value<47>{0x3e9f12aau,0x33d5u}, value<47>{0x41dce6adu,0x33e5u}, value<47>{0x451bbae5u,0x33f5u},
		value<47>{0x485b8f51u,0x3405u}, value<47>{0x4b9c63f1u,0x3415u}, value<47>{0x4ede38c4u,0x3425u}, value<47>{0x52210dccu,0x3435u},
		value<47>{0x5564e309u,0x3445u}, value<47>{0x58a9b879u,0x3455u}, value<47>{0x5bef8e1eu,0x3465u}, value<47>{0x5f3663f7u,0x3475u},
		value<47>{0x627e3a05u,0x3485u}, value<47>{0x65c71047u,0x3495u}, value<47>{0x6910e6beu,0x34a5u}, value<47>{0x6c5bbd69u,0x34b5u},
		value<47>{0x6fa79449u,0x34c5u}, value<47>{0x72f46b5eu,0x34d5u}, value<47>{0x764242a8u,0x34e5u}, value<47>{0x79911a26u,0x34f5u},
		value<47>{0x7ce0f1dau,0x3505u}, value<47>{0x8031c9c2u,0x3515u}, value<47>{0x8383a1e0u,0x3525u}, value<47>{0x86d67a33u,0x3535u},
		value<47>{0x8a2a52bbu,0x3545u}, value<47>{0x8d7f2b78u,0x3555u}, value<47>{0x90d5046bu,0x3565u}, value<47>{0x942bdd93u,0x3575u},
		value<47>{0x9783b6f0u,0x3585u}, value<47>{0x9adc9083u,0x3595u}, value<47>{0x9e366a4cu,0x35a5u}, value<47>{0xa191444au,0x35b5u},
		value<47>{0xa4ed1e7eu,0x35c5u}, value<47>{0xa849f8e8u,0x35d5u}, value<47>{0xaba7d387u,0x35e5u}, value<47>{0xaf06ae5du,0x35f5u},
		value<47>{0xb2668968u,0x3605u}, value<47>{0xb5c764aau,0x3615u}, value<47>{0xb9294021u,0x3625u}, value<47>{0xbc8c1bcfu,0x3635u},
		value<47>{0xbfeff7b3u,0x3645u}, value<47>{0xc354d3cdu,0x3655u}, value<47>{0xc6bab01du,0x3665u}, value<47>{0xca218ca4u,0x3675u},
		value<47>{0xcd896962u,0x3685u}, value<47>{0xd0f24655u,0x3695u}, value<47>{0xd45c2380u,0x36a5u}, value<47>{0xd7c700e1u,0x36b5u},
		value<47>{0xdb32de79u,0x36c5u}, value<47>{0xde9fbc47u,0x36d5u}, value<47>{0xe20d9a4du,0x36e5u}, value<47>{0xe57c7889u,0x36f5u},
		value<47>{0xe8ec56fcu,0x3705u}, value<47>{0xec5d35a7u,0x3715u}, value<47>{0xefcf1488u,0x3725u}, value<47>{0xf341f3a0u,0x3735u},
		value<47>{0xf6b5d2f0u,0x3745u}, value<47>{0xfa2ab277u,0x3755u}, value<47>{0xfda09236u,0x3765u}, value<47>{0x0117722bu,0x3776u},
		value<47>{0x048f5259u,0x3786u}, value<47>{0x080832bdu,0x3796u}, value<47>{0x0b82135au,0x37a6u}, value<47>{0x0efcf42eu,0x37b6u},
		value<47>{0x1278d539u,0x37c6u}, value<47>{0x15f5b67du,0x37d6u}, value<47>{0x197397f8u,0x37e6u}, value<47>{0x1cf279abu,0x37f6u},
		value<47>{0x20725b96u,0x3806u}, value<47>{0x23f33db9u,0x3816u}, value<47>{0x27752015u,0x3826u}, value<47>{0x2af802a8u,0x3836u},
		value<47>{0x2e7be574u,0x3846u}, value<47>{0x3200c878u,0x3856u}, value<47>{0x3586abb4u,0x3866u}, value<47>{0x390d8f28u,0x3876u},
		value<47>{0x3c9572d6u,0x3886u}, value<47>{0x401e56bbu,0x3896u}, value<47>{0x43a83ad9u,0x38a6u}, value<47>{0x47331f30u,0x38b6u},
		value<47>{0x4abf03c0u,0x38c6u}, value<47>{0x4e4be888u,0x38d6u}, value<47>{0x51d9cd89u,0x38e6u}, value<47>{0x5568b2c3u,0x38f6u},
		value<47>{0x58f89836u,0x3906u}, value<47>{0x5c897de2u,0x3916u}, value<47>{0x601b63c8u,0x3926u}, value<47>{0x63ae49e6u,0x3936u},
		value<47>{0x6742303du,0x3946u}, value<47>{0x6ad716ceu,0x3956u}, value<47>{0x6e6cfd98u,0x3966u}, value<47>{0x7203e49cu,0x3976u},
		value<47>{0x759bcbd9u,0x3986u}, value<47>{0x7934b34fu,0x3996u}, value<47>{0x7cce9affu,0x39a6u}, value<47>{0x806982e9u,0x39b6u},
		value<47>{0x84056b0du,0x39c6u}, value<47>{0x87a2536au,0x39d6u}, value<47>{0x8b403c01u,0x39e6u}, value<47>{0x8edf24d2u,0x39f6u},
		value<47>{0x927f0dddu,0x3a06u}, value<47>{0x961ff722u,0x3a16u}, value<47>{0x99c1e0a1u,0x3a26u}, value<47>{0x9d64ca5au,0x3a36u},
		value<47>{0xa108b44eu,0x3a46u}, value<47>{0xa4ad9e7bu,0x3a56u}, value<47>{0xa85388e3u,0x3a66u}, value<47>{0xabfa7386u,0x3a76u},
		value<47>{0xafa25e63u,0x3a86u}, value<47>{0xb34b497au,0x3a96u}, value<47>{0xb6f534ccu,0x3aa6u}, value<47>{0xbaa02059u,0x3ab6u},
		value<47>{0xbe4c0c20u,0x3ac6u}, value<47>{0xc1f8f822u,0x3ad6u}, value<47>{0xc5a6e45fu,0x3ae6u}, value<47>{0xc955d0d7u,0x3af6u},
		value<47>{0xcd05bd8au,0x3b06u}, value<47>{0xd0b6aa78u,0x3b16u}, value<47>{0xd46897a1u,0x3b26u}, value<47>{0xd81b8505u,0x3b36u},
		value<47>{0xdbcf72a4u,0x3b46u}, value<47>{0xdf84607fu,0x3b56u}, value<47>{0xe33a4e95u,0x3b66u}, value<47>{0xe6f13ce6u,0x3b76u},
		value<47>{0xeaa92b73u,0x3b86u}, value<47>{0xee621a3bu,0x3b96u}, value<47>{0xf21c093fu,0x3ba6u}, value<47>{0xf5d6f87fu,0x3bb6u},
		value<47>{0xf992e7fau,0x3bc6u}, value<47>{0xfd4fd7b1u,0x3bd6u}, value<47>{0x010dc7a4u,0x3be7u}, value<47>{0x04ccb7d3u,0x3bf7u},
		value<47>{0x088ca83eu,0x3c07u}, value<47>{0x0c4d98e5u,0x3c17u}, value<47>{0x100f89c7u,0x3c27u}, value<47>{0x13d27ae7u,0x3c37u},
		value<47>{0x17966c42u,0x3c47u}, value<47>{0x1b5b5dd9u,0x3c57u}, value<47>{0x1f214fadu,0x3c67u}, value<47>{0x22e841beu,0x3c77u},
		value<47>{0x26b0340au,0x3c87u}, value<47>{0x2a792694u,0x3c97u}, value<47>{0x2e431959u,0x3ca7u}, value<47>{0x320e0c5cu,0x3cb7u},
		value<47>{0x35d9ff9bu,0x3cc7u}, value<47>{0x39a6f317u,0x3cd7u}, value<47>{0x3d74e6d0u,0x3ce7u}, value<47>{0x4143dac6u,0x3cf7u},
		value<47>{0x4513cef9u,0x3d07u}, value<47>{0x48e4c368u,0x3d17u}, value<47>{0x4cb6b815u,0x3d27u}, value<47>{0x5089acffu,0x3d37u},
		value<47>{0x545da226u,0x3d47u}, value<47>{0x5832978bu,0x3d57u}, value<47>{0x5c088d2du,0x3d67u}, value<47>{0x5fdf830cu,0x3d77u},
		value<47>{0x63b77929u,0x3d87u}, value<47>{0x67906f83u,0x3d97u}, value<47>{0x6b6a661bu,0x3da7u}, value<47>{0x6f455cf0u,0x3db7u},
		value<47>{0x73215404u,0x3dc7u}, value<47>{0x76fe4b55u,0x3dd7u}, value<47>{0x7adc42e3u,0x3de7u}, value<47>{0x7ebb3ab0u,0x3df7u},
		value<47>{0x829b32bbu,0x3e07u}, value<47>{0x867c2b04u,0x3e17u}, value<47>{0x8a5e238au,0x3e27u}, value<47>{0x8e411c4fu,0x3e37u},
		value<47>{0x92251552u,0x3e47u}, value<47>{0x960a0e94u,0x3e57u}, value<47>{0x99f00814u,0x3e67u}, value<47>{0x9dd701d2u,0x3e77u},
		value<47>{0xa1befbcfu,0x3e87u}, value<47>{0xa5a7f60au,0x3e97u}, value<47>{0xa991f084u,0x3ea7u}, value<47>{0xad7ceb3cu,0x3eb7u},
		value<47>{0xb168e633u,0x3ec7u}, value<47>{0xb555e169u,0x3ed7u}, value<47>{0xb943dcdeu,0x3ee7u}, value<47>{0xbd32d892u,0x3ef7u},
		value<47>{0xc122d484u,0x3f07u}, value<47>{0xc513d0b6u,0x3f17u}, value<47>{0xc905cd27u,0x3f27u}, value<47>{0xccf8c9d7u,0x3f37u},
		value<47>{0xd0ecc6c6u,0x3f47u}, value<47>{0xd4e1c3f5u,0x3f57u}, value<47>{0xd8d7c162u,0x3f67u}, value<47>{0xdccebf10u,0x3f77u},
		value<47>{0xe0c6bcfcu,0x3f87u}, value<47>{0xe4bfbb28u,0x3f97u}, value<47>{0xe8b9b994u,0x3fa7u}, value<47>{0xecb4b840u,0x3fb7u},
		value<47>{0xf0b0b72bu,0x3fc7u}, value<47>{0xf4adb656u,0x3fd7u}, value<47>{0xf8abb5c1u,0x3fe7u}, value<47>{0xfcaab56bu,0x3ff7u},
	};
	std::copy(std::begin(mem_init_3), std::end(mem_init_3), &memory_p_t2tab.data[0]);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:19.2-19.72
	static const value<47> mem_init_4[1024] {
		value<47>{0x65f8df2cu,0x26d1u}, value<47>{0x1b890276u,0x26dbu}, value<47>{0xd386d77cu,0x26e4u}, value<47>{0x8df2f9beu,0x26eeu},
		value<47>{0x4ace04e2u,0x26f8u}, value<47>{0x0a1894b6u,0x2702u}, value<47>{0xcbd3452fu,0x270bu}, value<47>{0x8ffeb268u,0x2715u},
		value<47>{0x569b78a5u,0x271fu}, value<47>{0x1faa344eu,0x2729u}, value<47>{0xeb2b81f6u,0x2732u}, value<47>{0xb91ffe53u,0x273cu},
		value<47>{0x89884646u,0x2746u}, value<47>{0x5c64f6d4u,0x2750u}, value<47>{0x31b6ad2cu,0x275au}, value<47>{0x097e06a3u,0x2764u},
		value<47>{0xe3bba0b5u,0x276du}, value<47>{0xc0701906u,0x2777u}, value<47>{0x9f9c0d61u,0x2781u}, value<47>{0x81401bbau,0x278bu},
		value<47>{0x655ce229u,0x2795u}, value<47>{0x4bf2fef2u,0x279fu}, value<47>{0x3503107du,0x27a9u}, value<47>{0x208db55cu,0x27b3u},
		value<47>{0x0e938c47u,0x27bdu}, value<47>{0xff15341eu,0x27c6u}, value<47>{0xf2134beau,0x27d0u}, value<47>{0xe78e72dau,0x27dau},
		value<47>{0xdf874847u,0x27e4u}, value<47>{0xd9fe6bb0u,0x27eeu}, value<47>{0xd6f47cbcu,0x27f8u}, value<47>{0xd66a1b3au,0x2802u},
		value<47>{0xd85fe722u,0x280cu}, value<47>{0xdcd68094u,0x2816u}, value<47>{0xe3ce87d6u,0x2820u}, value<47>{0xed489d59u,0x282au},
		value<47>{0xf94561b4u,0x2834u}, value<47>{0x07c575a6u,0x283fu}, value<47>{0x18c97a18u,0x2849u}, value<47>{0x2c52101au,0x2853u},
		value<47>{0x425fd8e4u,0x285du}, value<47>{0x5af375d8u,0x2867u}, value<47>{0x760d887eu,0x2871u}, value<47>{0x93aeb289u,0x287bu},
		value<47>{0xb3d795d2u,0x2885u}, value<47>{0xd688d45bu,0x288fu}, value<47>{0xfbc31051u,0x2899u}, value<47>{0x2386ec06u,0x28a4u},
		value<47>{0x4dd509f7u,0x28aeu}, value<47>{0x7aae0cc9u,0x28b8u}, value<47>{0xaa129749u,0x28c2u}, value<47>{0xdc034c6du,0x28ccu},
		value<47>{0x1080cf55u,0x28d7u}, value<47>{0x478bc349u,0x28e1u}, value<47>{0x8124cbb9u,0x28ebu}, value<47>{0xbd4c8c3eu,0x28f5u},
		value<47>{0xfc03a89cu,0x28ffu}, value<47>{0x3d4ac4bdu,0x290au}, value<47>{0x812284b7u,0x2914u}, value<47>{0xc78b8cc6u,0x291eu},
		value<47>{0x10868151u,0x2929u}, value<47>{0x5c1406e8u,0x2933u}, value<47>{0xaa34c243u,0x293du}, value<47>{0xfae95846u,0x2947u},
		value<47>{0x4e326dfau,0x2952u}, value<47>{0xa410a895u,0x295cu}, value<47>{0xfc84ad75u,0x2966u}, value<47>{0x578f2220u,0x2971u},
		value<47>{0xb530ac47u,0x297bu}, value<47>{0x1569f1c6u,0x2986u}, value<47>{0x783b989eu,0x2990u}, value<47>{0xdda646fdu,0x299au},
		value<47>{0x45aaa33au,0x29a5u}, value<47>{0xb04953d6u,0x29afu}, value<47>{0x1d82ff79u,0x29bau}, value<47>{0x8d584cf8u,0x29c4u},
		value<47>{0xffc9e350u,0x29ceu}, value<47>{0x74d869a9u,0x29d9u}, value<47>{0xec848752u,0x29e3u}, value<47>{0x66cee3c7u,0x29eeu},
		value<47>{0xe3b826acu,0x29f8u}, value<47>{0x6340f7d1u,0x2a03u}, value<47>{0xe569ff2du,0x2a0du}, value<47>{0x6a33e4e3u,0x2a18u},
		value<47>{0xf19f5140u,0x2a22u}, value<47>{0x7bacecbau,0x2a2du}, value<47>{0x085d5ff3u,0x2a38u}, value<47>{0x97b153b5u,0x2a42u},
		value<47>{0x29a970f5u,0x2a4du}, value<47>{0xbe4660d4u,0x2a57u}, value<47>{0x5588cc9bu,0x2a62u}, value<47>{0xef715dbeu,0x2a6cu},
		value<47>{0x8c00bddbu,0x2a77u}, value<47>{0x2b3796bcu,0x2a82u}, value<47>{0xcd169254u,0x2a8cu}, value<47>{0x719e5ac1u,0x2a97u},
		value<47>{0x18cf9a4bu,0x2aa2u}, value<47>{0xc2aafb66u,0x2aacu}, value<47>{0x6f3128afu,0x2ab7u}, value<47>{0x1e62ccefu,0x2ac2u},
		value<47>{0xd0409318u,0x2accu}, value<47>{0x84cb264au,0x2ad7u}, value<47>{0x3c0331cbu,0x2ae2u}, value<47>{0xf5e96110u,0x2aecu},
		value<47>{0xb27e5fb7u,0x2af7u}, value<47>{0x71c2d98au,0x2b02u}, value<47>{0x33b77a7du,0x2b0du}, value<47>{0xf85ceeaeu,0x2b17u},
		value<47>{0xbfb3e269u,0x2b22u}, value<47>{0x89bd0223u,0x2b2du}, value<47>{0x5678fa7du,0x2b38u}, value<47>{0x25e87841u,0x2b43u},
		value<47>{0xf80c2868u,0x2b4du}, value<47>{0xcce4b812u,0x2b58u}, value<47>{0xa472d48fu,0x2b63u}, value<47>{0x7eb72b57u,0x2b6eu},
		value<47>{0x5bb26a0eu,0x2b79u}, value<47>{0x3b653e83u,0x2b84u}, value<47>{0x1dd056b3u,0x2b8fu}, value<47>{0x02f460c3u,0x2b9au},
		value<47>{0xead20b06u,0x2ba4u}, value<47>{0xd56a03f9u,0x2bafu}, value<47>{0xc2bcfa47u,0x2bbau}, value<47>{0xb2cb9cc5u,0x2bc5u},
		value<47>{0xa5969a73u,0x2bd0u}, value<47>{0x9b1ea27eu,0x2bdbu}, value<47>{0x9364643eu,0x2be6u}, value<47>{0x8e688f39u,0x2bf1u},
		value<47>{0x8c2bd31du,0x2bfcu}, value<47>{0x8caedfc8u,0x2c07u}, value<47>{0x8ff26542u,0x2c12u}, value<47>{0x95f713beu,0x2c1du},
		value<47>{0x9ebd9b9eu,0x2c28u}, value<47>{0xaa46ad6du,0x2c33u}, value<47>{0xb892f9e4u,0x2c3eu}, value<47>{0xc9a331e8u,0x2c49u},
		value<47>{0xdd78068au,0x2c54u}, value<47>{0xf4122907u,0x2c5fu}, value<47>{0x0d724ac9u,0x2c6bu}, value<47>{0x29991d66u,0x2c76u},
		value<47>{0x488752a0u,0x2c81u}, value<47>{0x6a3d9c66u,0x2c8cu}, value<47>{0x8ebcacd4u,0x2c97u}, value<47>{0xb6053631u,0x2ca2u},
		value<47>{0xe017eaf3u,0x2cadu}, value<47>{0x0cf57db9u,0x2cb9u}, value<47>{0x3c9ea153u,0x2cc4u}, value<47>{0x6f1408bau,0x2ccfu},
		value<47>{0xa4566717u,0x2cdau}, value<47>{0xdc666fbcu,0x2ce5u}, value<47>{0x1744d62cu,0x2cf1u}, value<47>{0x54f24e13u,0x2cfcu},
		value<47>{0x956f8b4eu,0x2d07u}, value<47>{0xd8bd41e3u,0x2d12u}, value<47>{0x1edc2608u,0x2d1eu}, value<47>{0x67ccec1eu,0x2d29u},
		value<47>{0xb39048b5u,0x2d34u}, value<47>{0x0226f089u,0x2d40u}, value<47>{0x53919883u,0x2d4bu}, value<47>{0xa7d0f5bau,0x2d56u},
		value<47>{0xfee5bd71u,0x2d61u}, value<47>{0x58d0a51bu,0x2d6du}, value<47>{0xb5926256u,0x2d78u}, value<47>{0x152baaedu,0x2d84u},
		value<47>{0x779d34dbu,0x2d8fu}, value<47>{0xdce7b647u,0x2d9au}, value<47>{0x450be585u,0x2da6u}, value<47>{0xb00a7917u,0x2db1u},
		value<47>{0x1de427aeu,0x2dbdu}, value<47>{0x8e99a827u,0x2dc8u}, value<47>{0x022bb18eu,0x2dd4u}, value<47>{0x789afb1bu,0x2ddfu},
		value<47>{0xf1e83c35u,0x2deau}, value<47>{0x6e142c72u,0x2df6u}, value<47>{0xed1f8394u,0x2e01u}, value<47>{0x6f0af98cu,0x2e0du},
		value<47>{0xf3d74678u,0x2e18u}, value<47>{0x7b8522a6u,0x2e24u}, value<47>{0x0615468fu,0x2e30u}, value<47>{0x93886adeu,0x2e3bu},
		value<47>{0x23df486au,0x2e47u}, value<47>{0xb71a9837u,0x2e52u}, value<47>{0x4d3b1379u,0x2e5eu}, value<47>{0xe6417393u,0x2e69u},
		value<47>{0x822e7216u,0x2e75u}, value<47>{0x2102c8bfu,0x2e81u}, value<47>{0xc2bf317bu,0x2e8cu}, value<47>{0x67646668u,0x2e98u},
		value<47>{0x0ef321cfu,0x2ea4u}, value<47>{0xb96c1e29u,0x2eafu}, value<47>{0x66d0161eu,0x2ebbu}, value<47>{0x171fc484u,0x2ec7u},
		value<47>{0xca5be45fu,0x2ed2u}, value<47>{0x808530e4u,0x2edeu}, value<47>{0x399c6575u,0x2eeau}, value<47>{0xf5a23da4u,0x2ef5u},
		value<47>{0xb4977532u,0x2f01u}, value<47>{0x767cc80cu,0x2f0du}, value<47>{0x3b52f252u,0x2f19u}, value<47>{0x031ab051u,0x2f25u},
		value<47>{0xcdd4be86u,0x2f30u}, value<47>{0x9b81d99cu,0x2f3cu}, value<47>{0x6c22be6fu,0x2f48u}, value<47>{0x3fb82a07u,0x2f54u},
		value<47>{0x1642d99fu,0x2f60u}, value<47>{0xefc38a9fu,0x2f6bu}, value<47>{0xcc3afa9fu,0x2f77u}, value<47>{0xaba9e766u,0x2f83u},
		value<47>{0x8e110eecu,0x2f8fu}, value<47>{0x73712f58u,0x2f9bu}, value<47>{0x5bcb06feu,0x2fa7u}, value<47>{0x471f5465u,0x2fb3u},
		value<47>{0x356ed642u,0x2fbfu}, value<47>{0x26ba4b7au,0x2fcbu}, value<47>{0x1b027321u,0x2fd7u}, value<47>{0x12480c7du,0x2fe3u},
		value<47>{0x0c8bd701u,0x2fefu}, value<47>{0x09ce9252u,0x2ffbu}, value<47>{0x0a10fe43u,0x3007u}, value<47>{0x0d53dadau,0x3013u},
		value<47>{0x1397e84au,0x301fu}, value<47>{0x1cdde6f8u,0x302bu}, value<47>{0x29269777u,0x3037u}, value<47>{0x3872ba8du,0x3043u},
		value<47>{0x4ac3112eu,0x304fu}, value<47>{0x60185c7fu,0x305bu}, value<47>{0x78735dd6u,0x3067u}, value<47>{0x93d4d6b8u,0x3073u},
		value<47>{0xb23d88dcu,0x307fu}, value<47>{0xd3ae3627u,0x308bu}, value<47>{0xf827a0b1u,0x3097u}, value<47>{0x1faa8ac2u,0x30a4u},
		value<47>{0x4a37b6d1u,0x30b0u}, value<47>{0x77cfe788u,0x30bcu}, value<47>{0xa873dfc1u,0x30c8u}, value<47>{0xdc246284u,0x30d4u},
		value<47>{0x12e2330eu,0x30e1u}, value<47>{0x4cae14c9u,0x30edu}, value<47>{0x8988cb54u,0x30f9u}, value<47>{0xc9731a7cu,0x3105u},
		value<47>{0x0c6dc63fu,0x3112u}, value<47>{0x527992ccu,0x311eu}, value<47>{0x9b974486u,0x312au}, value<47>{0xe7c79ffdu,0x3136u},
		value<47>{0x370b69f4u,0x3143u}, value<47>{0x89636761u,0x314fu}, value<47>{0xded05d67u,0x315bu}, value<47>{0x3753115fu,0x3168u},
		value<47>{0x92ec48d0u,0x3174u}, value<47>{0xf19cc974u,0x3180u}, value<47>{0x53655936u,0x318du}, value<47>{0xb846be33u,0x3199u},
		value<47>{0x2041beb8u,0x31a6u}, value<47>{0x8b572145u,0x31b2u}, value<47>{0xf987ac8cu,0x31beu}, value<47>{0x6ad4276fu,0x31cbu},
		value<47>{0xdf3d5904u,0x31d7u}, value<47>{0x56c40891u,0x31e4u}, value<47>{0xd168fd8eu,0x31f0u}, value<47>{0x4f2cffa6u,0x31fdu},
		value<47>{0xd010d6b5u,0x3209u}, value<47>{0x54154ac9u,0x3216u}, value<47>{0xdb3b2423u,0x3222u}, value<47>{0x65832b34u,0x322fu},
		value<47>{0xf2ee28a2u,0x323bu}, value<47>{0x837ce543u,0x3248u}, value<47>{0x17302a20u,0x3255u}, value<47>{0xae08c075u,0x3261u},
		value<47>{0x480771adu,0x326eu}, value<47>{0xe52d076bu,0x327au}, value<47>{0x857a4b80u,0x3287u}, value<47>{0x28f007f0u,0x3294u},
		value<47>{0xcf8f06f4u,0x32a0u}, value<47>{0x795812f5u,0x32adu}, value<47>{0x264bf68fu,0x32bau}, value<47>{0xd66b7c93u,0x32c6u},
		value<47>{0x89b77001u,0x32d3u}, value<47>{0x40309c10u,0x32e0u}, value<47>{0xf9d7cc25u,0x32ecu}, value<47>{0xb6adcbdcu,0x32f9u},
		value<47>{0x76b36703u,0x3306u}, value<47>{0x39e96998u,0x3313u}, value<47>{0x00509fd1u,0x3320u}, value<47>{0xc9e9d613u,0x332cu},
		value<47>{0x96b5d8f8u,0x3339u}, value<47>{0x66b5754cu,0x3346u}, value<47>{0x39e97810u,0x3353u}, value<47>{0x1052ae77u,0x3360u},
		value<47>{0xe9f1e5e8u,0x336cu}, value<47>{0xc6c7ebfbu,0x3379u}, value<47>{0xa6d58e80u,0x3386u}, value<47>{0x8a1b9b76u,0x3393u},
		value<47>{0x709ae112u,0x33a0u}, value<47>{0x5a542dbdu,0x33adu}, value<47>{0x47485011u,0x33bau}, value<47>{0x377816ddu,0x33c7u},
		value<47>{0x2ae45126u,0x33d4u}, value<47>{0x218dce21u,0x33e1u}, value<47>{0x1b755d39u,0x33eeu}, value<47>{0x189bce0du,0x33fbu},
		value<47>{0x1901f06fu,0x3408u}, value<47>{0x1ca89465u,0x3415u}, value<47>{0x23908a2au,0x3422u}, value<47>{0x2dbaa22du,0x342fu},
		value<47>{0x3b27ad10u,0x343cu}, value<47>{0x4bd87ba9u,0x3449u}, value<47>{0x5fcddf05u,0x3456u}, value<47>{0x7708a861u,0x3463u},
		value<47>{0x9189a933u,0x3470u}, value<47>{0xaf51b321u,0x347du}, value<47>{0xd0619809u,0x348au}, value<47>{0xf4ba29fcu,0x3497u},
		value<47>{0x1c5c3b3eu,0x34a5u}, value<47>{0x47489e4bu,0x34b2u}, value<47>{0x758025d0u,0x34bfu}, value<47>{0xa703a4b2u,0x34ccu},
		value<47>{0xdbd3ee09u,0x34d9u}, value<47>{0x13f1d521u,0x34e7u}, value<47>{0x4f5e2d7du,0x34f4u}, value<47>{0x8e19cad3u,0x3501u},
		value<47>{0xd025810fu,0x350eu}, value<47>{0x15822452u,0x351cu}, value<47>{0x5e3088f1u,0x3529u}, value<47>{0xaa318378u,0x3536u},
		value<47>{0xf985e8a7u,0x3543u}, value<47>{0x4c2e8d72u,0x3551u}, value<47>{0xa22c4704u,0x355eu}, value<47>{0xfb7feabeu,0x356bu},
		value<47>{0x582a4e34u,0x3579u}, value<47>{0xb82c4732u,0x3586u}, value<47>{0x1b86abb6u,0x3594u}, value<47>{0x823a51f8u,0x35a1u},
		value<47>{0xec481061u,0x35aeu}, value<47>{0x59b0bd94u,0x35bcu}, value<47>{0xca753066u,0x35c9u}, value<47>{0x3e963fe4u,0x35d7u},
		value<47>{0xb614c34fu,0x35e4u}, value<47>{0x30f19221u,0x35f2u}, value<47>{0xaf2d8406u,0x35ffu}, value<47>{0x30c970e3u,0x360du},
		value<47>{0xb5c630d0u,0x361au}, value<47>{0x3e249c1fu,0x3628u}, value<47>{0xc9e58b54u,0x3635u}, value<47>{0x5909d72cu,0x3643u},
		value<47>{0xeb925899u,0x3650u}, value<47>{0x817fe8c4u,0x365eu}, value<47>{0x1ad3610cu,0x366cu}, value<47>{0xb78d9b05u,0x3679u},
		value<47>{0x57af707bu,0x3687u}, value<47>{0xfb39bb71u,0x3694u}, value<47>{0xa22d5620u,0x36a2u}, value<47>{0x4c8b1af5u,0x36b0u},
		value<47>{0xfa53e498u,0x36bdu}, value<47>{0xab888de5u,0x36cbu}, value<47>{0x6029f1efu,0x36d9u}, value<47>{0x1838ec00u,0x36e7u},
		value<47>{0xd3b65799u,0x36f4u}, value<47>{0x92a31072u,0x3702u}, value<47>{0x54fff27au,0x3710u}, value<47>{0x1acdd9d6u,0x371eu},
		value<47>{0xe40da2e4u,0x372bu}, value<47>{0xb0c02a38u,0x3739u}, value<47>{0x80e64c9cu,0x3747u}, value<47>{0x5480e713u,0x3755u},
		value<47>{0x2b90d6d6u,0x3763u}, value<47>{0x0616f958u,0x3771u}, value<47>{0xe4142c3fu,0x377eu}, value<47>{0xc5894d6cu,0x378cu},
		value<47>{0xaa773af7u,0x379au}, value<47>{0x92ded32du,0x37a8u}, value<47>{0x7ec0f496u,0x37b6u}, value<47>{0x6e1e7df0u,0x37c4u},
		value<47>{0x60f84e31u,0x37d2u}, value<47>{0x574f4485u,0x37e0u}, value<47>{0x51244053u,0x37eeu}, value<47>{0x4e782138u,0x37fcu},
		value<47>{0x4f4bc70au,0x380au}, value<47>{0x53a011d4u,0x3818u}, value<47>{0x5b75e1deu,0x3826u}, value<47>{0x66ce17a3u,0x3834u},
		value<47>{0x75a993dau,0x3842u}, value<47>{0x88093770u,0x3850u}, value<47>{0x9dede38cu,0x385eu}, value<47>{0xb758798bu,0x386cu},
		value<47>{0xd449db04u,0x387au}, value<47>{0xf4c2e9c7u,0x3888u}, value<47>{0x18c487dau,0x3897u}, value<47>{0x404f977fu,0x38a5u},
		value<47>{0x6b64fb2du,0x38b3u}, value<47>{0x9a059596u,0x38c1u}, value<47>{0xcc3249a5u,0x38cfu}, value<47>{0x01ebfa7bu,0x38deu},
		value<47>{0x3b338b75u,0x38ecu}, value<47>{0x7809e026u,0x38fau}, value<47>{0xb86fdc5du,0x3908u}, value<47>{0xfc666420u,0x3916u},
		value<47>{0x43ee5baeu,0x3925u}, value<47>{0x8f08a780u,0x3933u}, value<47>{0xddb62c47u,0x3941u}, value<47>{0x2ff7ceeeu,0x3950u},
		value<47>{0x85ce7499u,0x395eu}, value<47>{0xdf3b02a6u,0x396cu}, value<47>{0x3c3e5eabu,0x397bu}, value<47>{0x9cd96e7au,0x3989u},
		value<47>{0x010d181au,0x3998u}, value<47>{0x68da41d0u,0x39a6u}, value<47>{0xd441d219u,0x39b4u}, value<47>{0x4344afabu,0x39c3u},
		value<47>{0xb5e3c175u,0x39d1u}, value<47>{0x2c1feea3u,0x39e0u}, value<47>{0xa5fa1e97u,0x39eeu}, value<47>{0x237338f0u,0x39fdu},
		value<47>{0xa48c2585u,0x3a0bu}, value<47>{0x2945cc68u,0x3a1au}, value<47>{0xb1a115e4u,0x3a28u}, value<47>{0x3d9eea7fu,0x3a37u},
		value<47>{0xcd4032f8u,0x3a45u}, value<47>{0x6085d84au,0x3a54u}, value<47>{0xf770c3aau,0x3a62u}, value<47>{0x9201de86u,0x3a71u},
		value<47>{0x303a1286u,0x3a80u}, value<47>{0xd21a498fu,0x3a8eu}, value<47>{0x77a36dbfu,0x3a9du}, value<47>{0x20d6696du,0x3aacu},
		value<47>{0xcdb4272eu,0x3abau}, value<47>{0x7e3d91cfu,0x3ac9u}, value<47>{0x32739459u,0x3ad8u}, value<47>{0xea571a0fu,0x3ae6u},
		value<47>{0xa5e90e6fu,0x3af5u}, value<47>{0x652a5d33u,0x3b04u}, value<47>{0x281bf24eu,0x3b13u}, value<47>{0xeebeb9f0u,0x3b21u},
		value<47>{0xb913a083u,0x3b30u}, value<47>{0x871b92acu,0x3b3fu}, value<47>{0x58d77d4cu,0x3b4eu}, value<47>{0x2e484d7eu,0x3b5du},
		value<47>{0x076ef09au,0x3b6cu}, value<47>{0xe44c5431u,0x3b7au}, value<47>{0xc4e16612u,0x3b89u}, value<47>{0xa92f1446u,0x3b98u},
		value<47>{0x91364d13u,0x3ba7u}, value<47>{0x7cf7fef7u,0x3bb6u}, value<47>{0x6c7518b0u,0x3bc5u}, value<47>{0x5fae8935u,0x3bd4u},
		value<47>{0x56a53fbbu,0x3be3u}, value<47>{0x515a2bafu,0x3bf2u}, value<47>{0x4fce3cbeu,0x3c01u}, value<47>{0x520262cfu,0x3c10u},
		value<47>{0x57f78e05u,0x3c1fu}, value<47>{0x61aeaec0u,0x3c2eu}, value<47>{0x6f28b59au,0x3c3du}, value<47>{0x8066936du,0x3c4cu},
		value<47>{0x9569394au,0x3c5bu}, value<47>{0xae319883u,0x3c6au}, value<47>{0xcac0a2a5u,0x3c79u}, value<47>{0xeb174977u,0x3c88u},
		value<47>{0x0f367f00u,0x3c98u}, value<47>{0x371f3581u,0x3ca7u}, value<47>{0x62d25f7au,0x3cb6u}, value<47>{0x9250efa4u,0x3cc5u},
		value<47>{0xc59bd8f9u,0x3cd4u}, value<47>{0xfcb40eacu,0x3ce3u}, value<47>{0x379a8430u,0x3cf3u}, value<47>{0x76502d33u,0x3d02u},
		value<47>{0xb8d5fd9fu,0x3d11u}, value<47>{0xff2ce99fu,0x3d20u}, value<47>{0x4955e596u,0x3d30u}, value<47>{0x9751e627u,0x3d3fu},
		value<47>{0xe921e033u,0x3d4eu}, value<47>{0x3ec6c8d6u,0x3d5eu}, value<47>{0x9841956au,0x3d6du}, value<47>{0xf5933b88u,0x3d7cu},
		value<47>{0x56bcb104u,0x3d8cu}, value<47>{0xbbbeebf1u,0x3d9bu}, value<47>{0x249ae29fu,0x3dabu}, value<47>{0x91518b9cu,0x3dbau},
		value<47>{0x01e3ddb3u,0x3dcau}, value<47>{0x7652cfedu,0x3dd9u}, value<47>{0xee9f5992u,0x3de8u}, value<47>{0x6aca7226u,0x3df8u},
		value<47>{0xead5116cu,0x3e07u}, value<47>{0x6ec02f64u,0x3e17u}, value<47>{0xf68cc44du,0x3e26u}, value<47>{0x823bc8a5u,0x3e36u},
		value<47>{0x11ce3525u,0x3e46u}, value<47>{0xa54502c7u,0x3e55u}, value<47>{0x3ca12ac3u,0x3e65u}, value<47>{0xd7e3a68eu,0x3e74u},
		value<47>{0x770d6fddu,0x3e84u}, value<47>{0x1a1f80a2u,0x3e94u}, value<47>{0xc11ad30du,0x3ea3u}, value<47>{0x6c006190u,0x3eb3u},
		value<47>{0x1ad126d8u,0x3ec3u}, value<47>{0xcd8e1dd2u,0x3ed2u}, value<47>{0x843841abu,0x3ee2u}, value<47>{0x3ed08dccu,0x3ef2u},
		value<47>{0xfd57fddfu,0x3f01u}, value<47>{0xbfcf8dcdu,0x3f11u}, value<47>{0x863839beu,0x3f21u}, value<47>{0x5092fe17u,0x3f31u},
		value<47>{0x1ee0d77fu,0x3f41u}, value<47>{0xf122c2dau,0x3f50u}, value<47>{0xc759bd4cu,0x3f60u}, value<47>{0xa186c439u,0x3f70u},
		value<47>{0x7faad544u,0x3f80u}, value<47>{0x61c6ee4fu,0x3f90u}, value<47>{0x47dc0d7cu,0x3fa0u}, value<47>{0x31eb312cu,0x3fb0u},
		value<47>{0x1ff557ffu,0x3fc0u}, value<47>{0x11fb80d8u,0x3fd0u}, value<47>{0x07feaad5u,0x3fe0u}, value<47>{0x01ffd558u,0x3ff0u},
		value<47>{0x00000000u,0x4000u}, value<47>{0x02002aadu,0x4010u}, value<47>{0x08015580u,0x4020u}, value<47>{0x120480d8u,0x4030u},
		value<47>{0x200aad56u,0x4040u}, value<47>{0x3214dbdau,0x4050u}, value<47>{0x48240d84u,0x4060u}, value<47>{0x623943b6u,0x4070u},
		value<47>{0x80558011u,0x4080u}, value<47>{0xa279c477u,0x4090u}, value<47>{0xc8a7130au,0x40a0u}, value<47>{0xf2de6e2cu,0x40b0u},
		value<47>{0x2120d882u,0x40c1u}, value<47>{0x536f54efu,0x40d1u}, value<47>{0x89cae699u,0x40e1u}, value<47>{0xc43490e4u,0x40f1u},
		value<47>{0x02ad5779u,0x4102u}, value<47>{0x45363e3eu,0x4112u}, value<47>{0x8bd0495bu,0x4122u}, value<47>{0xd67c7d3bu,0x4132u},
		value<47>{0x253bde88u,0x4143u}, value<47>{0x780f722eu,0x4153u}, value<47>{0xcef83d5bu,0x4163u}, value<47>{0x29f7457du,0x4174u},
		value<47>{0x890d9043u,0x4184u}, value<47>{0xec3c23a0u,0x4194u}, value<47>{0x538405c6u,0x41a5u}, value<47>{0xbee63d2au,0x41b5u},
		value<47>{0x2e63d082u,0x41c6u}, value<47>{0xa1fdc6c6u,0x41d6u}, value<47>{0x19b5272eu,0x41e7u}, value<47>{0x958af938u,0x41f7u},
		value<47>{0x158044a0u,0x4208u}, value<47>{0x99961165u,0x4218u}, value<47>{0x21cd67c9u,0x4229u}, value<47>{0xae275050u,0x4239u},
		value<47>{0x3ea4d3beu,0x424au}, value<47>{0xd346fb1du,0x425au}, value<47>{0x6c0ecfb5u,0x426bu}, value<47>{0x08fd5b14u,0x427cu},
		value<47>{0xaa13a708u,0x428cu}, value<47>{0x4f52bda3u,0x429du}, value<47>{0xf8bba938u,0x42adu}, value<47>{0xa64f745fu,0x42beu},
		value<47>{0x580f29f1u,0x42cfu}, value<47>{0x0dfbd509u,0x42e0u}, value<47>{0xc8168106u,0x42f0u}, value<47>{0x8660398au,0x4301u},
		value<47>{0x48da0a7au,0x4312u}, value<47>{0x0f84fffdu,0x4323u}, value<47>{0xda62267eu,0x4333u}, value<47>{0xa9728aabu,0x4344u},
		value<47>{0x7cb73974u,0x4355u}, value<47>{0x5431400fu,0x4366u}, value<47>{0x2fe1abf2u,0x4377u}, value<47>{0x0fc98ad9u,0x4388u},
		value<47>{0xf3e9eac2u,0x4398u}, value<47>{0xdc43d9f0u,0x43a9u}, value<47>{0xc8d866e7u,0x43bau}, value<47>{0xb9a8a072u,0x43cbu},
		value<47>{0xaeb5959cu,0x43dcu}, value<47>{0xa80055b8u,0x43edu}, value<47>{0xa589f059u,0x43feu}, value<47>{0xa7537559u,0x440fu},
		value<47>{0xad5df4d4u,0x4420u}, value<47>{0xb7aa7f2au,0x4431u}, value<47>{0xc63a2500u,0x4442u}, value<47>{0xd90df740u,0x4453u},
		value<47>{0xf0270716u,0x4464u}, value<47>{0x0b8665f5u,0x4476u}, value<47>{0x2b2d2591u,0x4487u}, value<47>{0x4f1c57e6u,0x4498u},
		value<47>{0x77550f33u,0x44a9u}, value<47>{0xa3d85dfbu,0x44bau}, value<47>{0xd4a75706u,0x44cbu}, value<47>{0x09c30d61u,0x44ddu},
		value<47>{0x432c945eu,0x44eeu}, value<47>{0x80e4ff93u,0x44ffu}, value<47>{0xc2ed62ddu,0x4510u}, value<47>{0x0946d25bu,0x4522u},
		value<47>{0x53f26273u,0x4533u}, value<47>{0xa2f127d1u,0x4544u}, value<47>{0xf6443763u,0x4555u}, value<47>{0x4deca65fu,0x4567u},
		value<47>{0xa9eb8a40u,0x4578u}, value<47>{0x0a41f8c5u,0x458au}, value<47>{0x6ef107f4u,0x459bu}, value<47>{0xd7f9ce18u,0x45acu},
		value<47>{0x455d61c2u,0x45beu}, value<47>{0xb71cd9c7u,0x45cfu}, value<47>{0x2d394d43u,0x45e1u}, value<47>{0xa7b3d39au,0x45f2u},
		value<47>{0x268d8471u,0x4604u}, value<47>{0xa9c777b7u,0x4615u}, value<47>{0x3162c59fu,0x4627u}, value<47>{0xbd6086a3u,0x4638u},
		value<47>{0x4dc1d383u,0x464au}, value<47>{0xe287c545u,0x465bu}, value<47>{0x7bb37536u,0x466du}, value<47>{0x1945fce7u,0x467fu},
		value<47>{0xbb407633u,0x4690u}, value<47>{0x61a3fb39u,0x46a2u}, value<47>{0x0c71a65eu,0x46b4u}, value<47>{0xbbaa9251u,0x46c5u},
		value<47>{0x6f4fda05u,0x46d7u}, value<47>{0x276298b3u,0x46e9u}, value<47>{0xe3e3e9ddu,0x46fau}, value<47>{0xa4d4e94cu,0x470cu},
		value<47>{0x6a36b30du,0x471eu}, value<47>{0x340a6378u,0x4730u}, value<47>{0x0251172au,0x4742u}, value<47>{0xd50beb07u,0x4753u},
		value<47>{0xac3bfc3au,0x4765u}, value<47>{0x87e26837u,0x4777u}, value<47>{0x68004cb8u,0x4789u}, value<47>{0x4c96c7bfu,0x479bu},
		value<47>{0x35a6f796u,0x47adu}, value<47>{0x2331facdu,0x47bfu}, value<47>{0x1538f03du,0x47d1u}, value<47>{0x0bbcf706u,0x47e3u},
		value<47>{0x06bf2e91u,0x47f5u}, value<47>{0x0640b68fu,0x4807u}, value<47>{0x0a42aef6u,0x4819u}, value<47>{0x12c63808u,0x482bu},
		value<47>{0x1fcc724cu,0x483du}, value<47>{0x31567e92u,0x484fu}, value<47>{0x47657df4u,0x4861u}, value<47>{0x61fa91d3u,0x4873u},
		value<47>{0x8116dbd7u,0x4885u}, value<47>{0xa4bb7df3u,0x4897u}, value<47>{0xcce99a60u,0x48a9u}, value<47>{0xf9a253a2u,0x48bbu},
		value<47>{0x2ae6cc85u,0x48ceu}, value<47>{0x60b8281cu,0x48e0u}, value<47>{0x9b1789c4u,0x48f2u}, value<47>{0xda061524u,0x4904u},
		value<47>{0x1d84ee2au,0x4917u}, value<47>{0x6595390fu,0x4929u}, value<47>{0xb2381a53u,0x493bu}, value<47>{0x036eb6c1u,0x494eu},
		value<47>{0x593a336cu,0x4960u}, value<47>{0xb39bb5b1u,0x4972u}, value<47>{0x12946335u,0x4985u}, value<47>{0x762561e9u,0x4997u},
		value<47>{0xde4fd806u,0x49a9u}, value<47>{0x4b14ec0du,0x49bcu}, value<47>{0xbc75c4ccu,0x49ceu}, value<47>{0x32738958u,0x49e1u},
		value<47>{0xad0f6112u,0x49f3u}, value<47>{0x2c4a73a3u,0x4a06u}, value<47>{0xb025e8ffu,0x4a18u}, value<47>{0x38a2e963u,0x4a2bu},
		value<47>{0xc5c29d58u,0x4a3du}, value<47>{0x57862dafu,0x4a50u}, value<47>{0xedeec385u,0x4a62u}, value<47>{0x88fd883fu,0x4a75u},
		value<47>{0x28b3a590u,0x4a88u}, value<47>{0xcd124572u,0x4a9au}, value<47>{0x761a922cu,0x4aadu}, value<47>{0x23cdb64du,0x4ac0u},
		value<47>{0xd62cdcb2u,0x4ad2u}, value<47>{0x8d39307fu,0x4ae5u}, value<47>{0x48f3dd27u,0x4af8u}, value<47>{0x095e0e64u,0x4b0bu},
		value<47>{0xce78f03du,0x4b1du}, value<47>{0x9845af04u,0x4b30u}, value<47>{0x66c57755u,0x4b43u}, value<47>{0x39f97619u,0x4b56u},
		value<47>{0x11e2d883u,0x4b69u}, value<47>{0xee82cc12u,0x4b7bu}, value<47>{0xcfda7e8eu,0x4b8eu}, value<47>{0xb5eb1e0fu,0x4ba1u},
		value<47>{0xa0b5d8f5u,0x4bb4u}, value<47>{0x903bddedu,0x4bc7u}, value<47>{0x847e5beeu,0x4bdau}, value<47>{0x7d7e823eu,0x4bedu},
		value<47>{0x7b3d806cu,0x4c00u}, value<47>{0x7dbc8654u,0x4c13u}, value<47>{0x84fcc41eu,0x4c26u}, value<47>{0x90ff6a3fu,0x4c39u},
		value<47>{0xa1c5a976u,0x4c4cu}, value<47>{0xb750b2cfu,0x4c5fu}, value<47>{0xd1a1b7a4u,0x4c72u}, value<47>{0xf0b9e999u,0x4c85u},
		value<47>{0x149a7aa1u,0x4c99u}, value<47>{0x3d449cf8u,0x4cacu}, value<47>{0x6ab9832au,0x4cbfu}, value<47>{0x9cfa600eu,0x4cd2u},
		value<47>{0xd40866c8u,0x4ce5u}, value<47>{0x0fe4cac9u,0x4cf9u}, value<47>{0x5090bfcfu,0x4d0cu}, value<47>{0x960d79e4u,0x4d1fu},
		value<47>{0xe05c2d61u,0x4d32u}, value<47>{0x2f7e0eeau,0x4d46u}, value<47>{0x83745371u,0x4d59u}, value<47>{0xdc403035u,0x4d6cu},
		value<47>{0x39e2dac4u,0x4d80u}, value<47>{0x9c5d88f8u,0x4d93u}, value<47>{0x03b170f8u,0x4da7u}, value<47>{0x6fdfc93au,0x4dbau},
		value<47>{0xe0e9c880u,0x4dcdu}, value<47>{0x56d0a5dcu,0x4de1u}, value<47>{0xd19598aau,0x4df4u}, value<47>{0x5139d899u,0x4e08u},
		value<47>{0xd5be9da2u,0x4e1bu}, value<47>{0x5f25200du,0x4e2fu}, value<47>{0xed6e9871u,0x4e42u}, value<47>{0x809c3fb2u,0x4e56u},
		value<47>{0x18af4f04u,0x4e6au}, value<47>{0xb5a8ffe7u,0x4e7du}, value<47>{0x578a8c2cu,0x4e91u}, value<47>{0xfe552defu,0x4ea4u},
		value<47>{0xaa0a1f9fu,0x4eb8u}, value<47>{0x5aaa9bf5u,0x4eccu}, value<47>{0x1037ddfdu,0x4ee0u}, value<47>{0xcab3210fu,0x4ef3u},
		value<47>{0x8a1da0d3u,0x4f07u}, value<47>{0x4e78993fu,0x4f1bu}, value<47>{0x17c54699u,0x4f2fu}, value<47>{0xe604e576u,0x4f42u},
		value<47>{0xb938b2bau,0x4f56u}, value<47>{0x9161eb99u,0x4f6au}, value<47>{0x6e81cd94u,0x4f7eu}, value<47>{0x5099967du,0x4f92u},
		value<47>{0x37aa8477u,0x4fa6u}, value<47>{0x23b5d5f2u,0x4fbau}, value<47>{0x14bcc9b0u,0x4fceu}, value<47>{0x0ac09ebfu,0x4fe2u},
		value<47>{0x05c29482u,0x4ff6u}, value<47>{0x05c3eaa7u,0x500au}, value<47>{0x0ac5e12fu,0x501eu}, value<47>{0x14c9b86au,0x5032u},
		value<47>{0x23d0b0f9u,0x5046u}, value<47>{0x37dc0bcbu,0x505au}, value<47>{0x50ed0a22u,0x506eu}, value<47>{0x6f04ed8eu,0x5082u},
		value<47>{0x9224f7f1u,0x5096u}, value<47>{0xba4e6b7du,0x50aau}, value<47>{0xe7828ab5u,0x50beu}, value<47>{0x19c2986cu,0x50d3u},
		value<47>{0x510fd7c5u,0x50e7u}, value<47>{0x8d6b8c37u,0x50fbu}, value<47>{0xced6f986u,0x510fu}, value<47>{0x155363c9u,0x5124u},
		value<47>{0x60e20f68u,0x5138u}, value<47>{0xb184411bu,0x514cu}, value<47>{0x073b3deeu,0x5161u}, value<47>{0x62084b3cu,0x5175u},
		value<47>{0xc1ecaeb1u,0x5189u}, value<47>{0x26e9ae4bu,0x519eu}, value<47>{0x9100905bu,0x51b2u}, value<47>{0x00329b81u,0x51c7u},
		value<47>{0x748116b2u,0x51dbu}, value<47>{0xeded4931u,0x51efu}, value<47>{0x6c787a96u,0x5204u}, value<47>{0xf023f2cau,0x5218u},
		value<47>{0x78f0fa06u,0x522du}, value<47>{0x06e0d8d9u,0x5242u}, value<47>{0x99f4d820u,0x5256u}, value<47>{0x322e410du,0x526bu},
		value<47>{0xcf8e5d25u,0x527fu}, value<47>{0x7216763cu,0x5294u}, value<47>{0x19c7d67bu,0x52a9u}, value<47>{0xc6a3c85eu,0x52bdu},
		value<47>{0x78ab96b2u,0x52d2u}, value<47>{0x2fe08c97u,0x52e7u}, value<47>{0xec43f581u,0x52fbu}, value<47>{0xadd71d37u,0x5310u},
		value<47>{0x749b4fd1u,0x5325u}, value<47>{0x4091d9bcu,0x533au}, value<47>{0x11bc07b6u,0x534fu}, value<47>{0xe81b26d4u,0x5363u},
		value<47>{0xc3b0847au,0x5378u}, value<47>{0xa47d6e61u,0x538du}, value<47>{0x8a833298u,0x53a2u}, value<47>{0x75c31f7eu,0x53b7u},
		value<47>{0x663e83c7u,0x53ccu}, value<47>{0x5bf6ae7bu,0x53e1u}, value<47>{0x56eceef6u,0x53f6u}, value<47>{0x572294e6u,0x540bu},
		value<47>{0x5c98f04fu,0x5420u}, value<47>{0x67515189u,0x5435u}, value<47>{0x774d093fu,0x544au}, value<47>{0x8c8d6871u,0x545fu},
		value<47>{0xa713c073u,0x5474u}, value<47>{0xc6e162edu,0x5489u}, value<47>{0xebf7a1dcu,0x549eu}, value<47>{0x1657cf92u,0x54b4u},
		value<47>{0x46033eb4u,0x54c9u}, value<47>{0x7afb423du,0x54deu}, value<47>{0xb5412d7eu,0x54f3u}, value<47>{0xf4d65419u,0x5508u},
		value<47>{0x39bc0a09u,0x551eu}, value<47>{0x83f3a39cu,0x5533u}, value<47>{0xd37e7575u,0x5548u}, value<47>{0x285dd48du,0x555eu},
		value<47>{0x82931632u,0x5573u}, value<47>{0xe21f9007u,0x5588u}, value<47>{0x47049806u,0x559eu}, value<47>{0xb143847cu,0x55b3u},
		value<47>{0x20ddac0du,0x55c9u}, value<47>{0x95d465b3u,0x55deu}, value<47>{0x102908beu,0x55f4u}, value<47>{0x8fdcecd2u,0x5609u},
		value<47>{0x14f169ecu,0x561fu}, value<47>{0x9f67d85bu,0x5634u}, value<47>{0x2f4190c9u,0x564au}, value<47>{0xc47fec31u,0x565fu},
		value<47>{0x5f2443e9u,0x5675u}, value<47>{0xff2ff19bu,0x568au}, value<47>{0xa4a44f46u,0x56a0u}, value<47>{0x4f82b743u,0x56b6u},
		value<47>{0xffcc843fu,0x56cbu}, value<47>{0xb5831140u,0x56e1u}, value<47>{0x70a7b9a0u,0x56f7u}, value<47>{0x313bd911u,0x570du},
		value<47>{0xf740cb9eu,0x5722u}, value<47>{0xc2b7eda6u,0x5738u}, value<47>{0x93a29be0u,0x574eu}, value<47>{0x6a02335cu,0x5764u},
		value<47>{0x45d81180u,0x577au}, value<47>{0x27259408u,0x5790u}, value<47>{0x0dec190au,0x57a6u}, value<47>{0xfa2cfef2u,0x57bbu},
		value<47>{0xebe9a484u,0x57d1u}, value<47>{0xe32368dcu,0x57e7u}, value<47>{0xdfdbab6eu,0x57fdu}, value<47>{0xe213cc04u,0x5813u},
		value<47>{0xe9cd2ac4u,0x5829u}, value<47>{0xf7092827u,0x583fu}, value<47>{0x09c92502u,0x5856u}, value<47>{0x220e8282u,0x586cu},
		value<47>{0x3fdaa229u,0x5882u}, value<47>{0x632ee5d6u,0x5898u}, value<47>{0x8c0cafbdu,0x58aeu}, value<47>{0xba75626cu,0x58c4u},
		value<47>{0xee6a60c9u,0x58dau}, value<47>{0x27ed0e15u,0x58f1u}, value<47>{0x66fecde7u,0x5907u}, value<47>{0xaba10431u,0x591du},
		value<47>{0xf5d5153cu,0x5933u}, value<47>{0x459c65abu,0x594au}, value<47>{0x9af85a7cu,0x5960u}, value<47>{0xf5ea5904u,0x5976u},
		value<47>{0x5673c6f2u,0x598du}, value<47>{0xbc960a4fu,0x59a3u}, value<47>{0x2852897cu,0x59bau}, value<47>{0x99aaab36u,0x59d0u},
		value<47>{0x109fd692u,0x59e7u}, value<47>{0x8d337300u,0x59fdu}, value<47>{0x0f66e849u,0x5a14u}, value<47>{0x973b9e8fu,0x5a2au},
		value<47>{0x24b2fe51u,0x5a41u}, value<47>{0xb7ce7065u,0x5a57u}, value<47>{0x508f5dfeu,0x5a6eu}, value<47>{0xeef730a7u,0x5a84u},
		value<47>{0x93075248u,0x5a9bu}, value<47>{0x3cc12d20u,0x5ab2u}, value<47>{0xec262bccu,0x5ac8u}, value<47>{0xa137b942u,0x5adfu},
		value<47>{0x5bf740d3u,0x5af6u}, value<47>{0x1c662e2bu,0x5b0du}, value<47>{0xe285ed50u,0x5b23u}, value<47>{0xae57eaa6u,0x5b3au},
		value<47>{0x7fdd92e9u,0x5b51u}, value<47>{0x57185332u,0x5b68u}, value<47>{0x340998f3u,0x5b7fu}, value<47>{0x16b2d1fdu,0x5b96u},
		value<47>{0xff156c7au,0x5bacu}, value<47>{0xed32d6efu,0x5bc3u}, value<47>{0xe10c8040u,0x5bdau}, value<47>{0xdaa3d7a9u,0x5bf1u},
		value<47>{0xd9fa4cc4u,0x5c08u}, value<47>{0xdf114f86u,0x5c1fu}, value<47>{0xe9ea5040u,0x5c36u}, value<47>{0xfa86bfa2u,0x5c4du},
		value<47>{0x10e80eb3u,0x5c65u}, value<47>{0x2d0faedau,0x5c7cu}, value<47>{0x4eff11dbu,0x5c93u}, value<47>{0x76b7a9d2u,0x5caau},
		value<47>{0xa43ae93du,0x5cc1u}, value<47>{0xd78a42f4u,0x5cd8u}, value<47>{0x10a72a2bu,0x5cf0u}, value<47>{0x4f931274u,0x5d07u},
		value<47>{0x944f6fbeu,0x5d1eu}, value<47>{0xdeddb654u,0x5d35u}, value<47>{0x2f3f5ae1u,0x5d4du}, value<47>{0x8575d269u,0x5d64u},
		value<47>{0xe1829250u,0x5d7bu}, value<47>{0x43671057u,0x5d93u}, value<47>{0xab24c29cu,0x5daau}, value<47>{0x18bd1f9cu,0x5dc2u},
		value<47>{0x8c319e2fu,0x5dd9u}, value<47>{0x0583b58du,0x5df1u}, value<47>{0x84b4dd4bu,0x5e08u}, value<47>{0x09c68d5cu,0x5e20u},
		value<47>{0x94ba3e12u,0x5e37u}, value<47>{0x2591681bu,0x5e4fu}, value<47>{0xbc4d8485u,0x5e66u}, value<47>{0x58f00cbbu,0x5e7eu},
		value<47>{0xfb7a7a89u,0x5e95u}, value<47>{0xa3ee4816u,0x5eadu}, value<47>{0x524cefeau,0x5ec5u}, value<47>{0x0697eceau,0x5eddu},
		value<47>{0xc0d0ba5cu,0x5ef4u}, value<47>{0x80f8d3e3u,0x5f0cu}, value<47>{0x4711b582u,0x5f24u}, value<47>{0x131cdb99u,0x5f3cu},
		value<47>{0xe51bc2eau,0x5f53u}, value<47>{0xbd0fe895u,0x5f6bu}, value<47>{0x9afaca19u,0x5f83u}, value<47>{0x7edde554u,0x5f9bu},
		value<47>{0x68bab885u,0x5fb3u}, value<47>{0x5892c24au,0x5fcbu}, value<47>{0x4e6781a0u,0x5fe3u}, value<47>{0x4a3a75e5u,0x5ffbu},
		value<47>{0x4c0d1ed5u,0x6013u}, value<47>{0x53e0fc8eu,0x602bu}, value<47>{0x61b78f8du,0x6043u}, value<47>{0x759258b0u,0x605bu},
		value<47>{0x8f72d933u,0x6073u}, value<47>{0xaf5a92b6u,0x608bu}, value<47>{0xd54b0737u,0x60a3u}, value<47>{0x0145b914u,0x60bcu},
		value<47>{0x334c2b0eu,0x60d4u}, value<47>{0x6b5fe045u,0x60ecu}, value<47>{0xa9825c3au,0x6104u}, value<47>{0xedb522cfu,0x611cu},
		value<47>{0x37f9b847u,0x6135u}, value<47>{0x8851a147u,0x614du}, value<47>{0xdebe62d4u,0x6165u}, value<47>{0x3b418256u,0x617eu},
		value<47>{0x9ddc8593u,0x6196u}, value<47>{0x0690f2b7u,0x61afu}, value<47>{0x7560504bu,0x61c7u}, value<47>{0xea4c253eu,0x61dfu},
		value<47>{0x6555f8deu,0x61f8u}, value<47>{0xe67f52dbu,0x6210u}, value<47>{0x6dc9bb48u,0x6229u}, value<47>{0xfb36ba9au,0x6241u},
		value<47>{0x8ec7d9a8u,0x625au}, value<47>{0x287ea1abu,0x6273u}, value<47>{0xc85c9c3du,0x628bu}, value<47>{0x6e63535eu,0x62a4u},
		value<47>{0x1a94516du,0x62bdu}, value<47>{0xccf1212du,0x62d5u}, value<47>{0x857b4dc5u,0x62eeu}, value<47>{0x443462bdu,0x6307u},
		value<47>{0x091dec00u,0x6320u}, value<47>{0xd43975deu,0x6338u}, value<47>{0xa5888d07u,0x6351u}, value<47>{0x7d0cbe91u,0x636au},
		value<47>{0x5ac797f4u,0x6383u}, value<47>{0x3ebaa70cu,0x639cu}, value<47>{0x28e77a18u,0x63b5u}, value<47>{0x194f9fbbu,0x63ceu},
		value<47>{0x0ff4a6fbu,0x63e7u}, value<47>{0x0cd81f42u,0x6400u}, value<47>{0x0ffb9860u,0x6419u}, value<47>{0x1960a285u,0x6432u},
		value<47>{0x2908ce49u,0x644bu}, value<47>{0x3ef5aca6u,0x6464u}, value<47>{0x5b28cefau,0x647du}, value<47>{0x7da3c70au,0x6496u},
		value<47>{0xa66826fcu,0x64afu}, value<47>{0xd577815du,0x64c8u}, value<47>{0x0ad3691eu,0x64e2u}, value<47>{0x467d7194u,0x64fbu},
		value<47>{0x88772e7bu,0x6514u}, value<47>{0xd0c233f2u,0x652du}, value<47>{0x1f60167du,0x6547u}, value<47>{0x74526b06u,0x6560u},
		value<47>{0xcf9ac6ddu,0x6579u}, value<47>{0x313abfb7u,0x6593u}, value<47>{0x9933ebacu,0x65acu}, value<47>{0x0787e13du,0x65c6u},
		value<47>{0x7c383750u,0x65dfu}, value<47>{0xf746852eu,0x65f8u}, value<47>{0x78b46289u,0x6612u}, value<47>{0x00836778u,0x662cu},
		value<47>{0x8eb52c77u,0x6645u}, value<47>{0x234b4a6bu,0x665fu}, value<47>{0xbe475a9bu,0x6678u}, value<47>{0x5faaf6b9u,0x6692u},
		value<47>{0x0777b8dau,0x66acu}, value<47>{0xb5af3b7bu,0x66c5u}, value<47>{0x6a53197fu,0x66dfu}, value<47>{0x2564ee31u,0x66f9u},
		value<47>{0xe6e65542u,0x6712u}, value<47>{0xaed8eacbu,0x672cu}, value<47>{0x7d3e4b49u,0x6746u}, value<47>{0x521813a3u,0x6760u},
		value<47>{0x2d67e128u,0x677au}, value<47>{0x0f2f518cu,0x6794u}, value<47>{0xf77002ecu,0x67adu}, value<47>{0xe62b93cbu,0x67c7u},
		value<47>{0xdb63a316u,0x67e1u}, value<47>{0xd719d01fu,0x67fbu}, value<47>{0xd94fbaa3u,0x6815u}, value<47>{0xe20702c4u,0x682fu},
		value<47>{0xf141490fu,0x6849u}, value<47>{0x07002e76u,0x6864u}, value<47>{0x23455456u,0x687eu}, value<47>{0x46125c73u,0x6898u},
		value<47>{0x6f68e8fau,0x68b2u}, value<47>{0x9f4a9c80u,0x68ccu}, value<47>{0xd5b91a04u,0x68e6u}, value<47>{0x12b604ecu,0x6901u},
		value<47>{0x56430108u,0x691bu}, value<47>{0xa061b290u,0x6935u}, value<47>{0xf113be28u,0x694fu}, value<47>{0x485ac8dau,0x696au},
	};
	std::copy(std::begin(mem_init_4), std::end(mem_init_4), &memory_p_t1tab.data[0]);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:18.2-18.72
	static const value<56> mem_init_5[256] {
		value<56>{0x00000000u,0x000000u}, value<56>{0x17f7d1cfu,0x00b172u}, value<56>{0x2fefa39fu,0x0162e4u}, value<56>{0x47e7756eu,0x021456u},
		value<56>{0x5fdf473eu,0x02c5c8u}, value<56>{0x77d7190du,0x03773au}, value<56>{0x8fceeaddu,0x0428acu}, value<56>{0xa7c6bcacu,0x04da1eu},
		value<56>{0xbfbe8e7cu,0x058b90u}, value<56>{0xd7b6604bu,0x063d02u}, value<56>{0xefae321bu,0x06ee74u}, value<56>{0x07a603eau,0x079fe7u},
		value<56>{0x1f9dd5bau,0x085159u}, value<56>{0x3795a789u,0x0902cbu}, value<56>{0x4f8d7959u,0x09b43du}, value<56>{0x67854b28u,0x0a65afu},
		value<56>{0x7f7d1cf8u,0x0b1721u}, value<56>{0x9774eec7u,0x0bc893u}, value<56>{0xaf6cc097u,0x0c7a05u}, value<56>{0xc7649266u,0x0d2b77u},
		value<56>{0xdf5c6436u,0x0ddce9u}, value<56>{0xf7543605u,0x0e8e5bu}, value<56>{0x0f4c07d4u,0x0f3fceu}, value<56>{0x2743d9a4u,0x0ff140u},
		value<56>{0x3f3bab73u,0x10a2b2u}, value<56>{0x57337d43u,0x115424u}, value<56>{0x6f2b4f12u,0x120596u}, value<56>{0x872320e2u,0x12b708u},
		value<56>{0x9f1af2b1u,0x13687au}, value<56>{0xb712c481u,0x1419ecu}, value<56>{0xcf0a9650u,0x14cb5eu}, value<56>{0xe7026820u,0x157cd0u},
		value<56>{0xfefa39efu,0x162e42u}, value<56>{0x16f20bbfu,0x16dfb5u}, value<56>{0x2ee9dd8eu,0x179127u}, value<56>{0x46e1af5eu,0x184299u},
		value<56>{0x5ed9812du,0x18f40bu}, value<56>{0x76d152fdu,0x19a57du}, value<56>{0x8ec924ccu,0x1a56efu}, value<56>{0xa6c0f69cu,0x1b0861u},
		value<56>{0xbeb8c86bu,0x1bb9d3u}, value<56>{0xd6b09a3au,0x1c6b45u}, value<56>{0xeea86c0au,0x1d1cb7u}, value<56>{0x06a03dd9u,0x1dce2au},
		value<56>{0x1e980fa9u,0x1e7f9cu}, value<56>{0x368fe178u,0x1f310eu}, value<56>{0x4e87b348u,0x1fe280u}, value<56>{0x667f8517u,0x2093f2u},
		value<56>{0x7e7756e7u,0x214564u}, value<56>{0x966f28b6u,0x21f6d6u}, value<56>{0xae66fa86u,0x22a848u}, value<56>{0xc65ecc55u,0x2359bau},
		value<56>{0xde569e25u,0x240b2cu}, value<56>{0xf64e6ff4u,0x24bc9eu}, value<56>{0x0e4641c4u,0x256e11u}, value<56>{0x263e1393u,0x261f83u},
		value<56>{0x3e35e563u,0x26d0f5u}, value<56>{0x562db732u,0x278267u}, value<56>{0x6e258902u,0x2833d9u}, value<56>{0x861d5ad1u,0x28e54bu},
		value<56>{0x9e152ca1u,0x2996bdu}, value<56>{0xb60cfe70u,0x2a482fu}, value<56>{0xce04d03fu,0x2af9a1u}, value<56>{0xe5fca20fu,0x2bab13u},
		value<56>{0xfdf473deu,0x2c5c85u}, value<56>{0x15ec45aeu,0x2d0df8u}, value<56>{0x2de4177du,0x2dbf6au}, value<56>{0x45dbe94du,0x2e70dcu},
		value<56>{0x5dd3bb1cu,0x2f224eu}, value<56>{0x75cb8cecu,0x2fd3c0u}, value<56>{0x8dc35ebbu,0x308532u}, value<56>{0xa5bb308bu,0x3136a4u},
		value<56>{0xbdb3025au,0x31e816u}, value<56>{0xd5aad42au,0x329988u}, value<56>{0xeda2a5f9u,0x334afau}, value<56>{0x059a77c9u,0x33fc6du},
		value<56>{0x1d924998u,0x34addfu}, value<56>{0x358a1b68u,0x355f51u}, value<56>{0x4d81ed37u,0x3610c3u}, value<56>{0x6579bf07u,0x36c235u},
		value<56>{0x7d7190d6u,0x3773a7u}, value<56>{0x956962a5u,0x382519u}, value<56>{0xad613475u,0x38d68bu}, value<56>{0xc5590644u,0x3987fdu},
		value<56>{0xdd50d814u,0x3a396fu}, value<56>{0xf548a9e3u,0x3aeae1u}, value<56>{0x0d407bb3u,0x3b9c54u}, value<56>{0x25384d82u,0x3c4dc6u},
		value<56>{0x3d301f52u,0x3cff38u}, value<56>{0x5527f121u,0x3db0aau}, value<56>{0x6d1fc2f1u,0x3e621cu}, value<56>{0x851794c0u,0x3f138eu},
		value<56>{0x9d0f6690u,0x3fc500u}, value<56>{0xb507385fu,0x407672u}, value<56>{0xccff0a2fu,0x4127e4u}, value<56>{0xe4f6dbfeu,0x41d956u},
		value<56>{0xfceeadceu,0x428ac8u}, value<56>{0x14e67f9du,0x433c3bu}, value<56>{0x2cde516du,0x43edadu}, value<56>{0x44d6233cu,0x449f1fu},
		value<56>{0x5ccdf50cu,0x455091u}, value<56>{0x74c5c6dbu,0x460203u}, value<56>{0x8cbd98aau,0x46b375u}, value<56>{0xa4b56a7au,0x4764e7u},
		value<56>{0xbcad3c49u,0x481659u}, value<56>{0xd4a50e19u,0x48c7cbu}, value<56>{0xec9cdfe8u,0x49793du}, value<56>{0x0494b1b8u,0x4a2ab0u},
		value<56>{0x1c8c8387u,0x4adc22u}, value<56>{0x34845557u,0x4b8d94u}, value<56>{0x4c7c2726u,0x4c3f06u}, value<56>{0x6473f8f6u,0x4cf078u},
		value<56>{0x7c6bcac5u,0x4da1eau}, value<56>{0x94639c95u,0x4e535cu}, value<56>{0xac5b6e64u,0x4f04ceu}, value<56>{0xc4534034u,0x4fb640u},
		value<56>{0xdc4b1203u,0x5067b2u}, value<56>{0xf442e3d3u,0x511924u}, value<56>{0x0c3ab5a2u,0x51ca97u}, value<56>{0x24328772u,0x527c09u},
		value<56>{0x3c2a5941u,0x532d7bu}, value<56>{0x54222b11u,0x53deedu}, value<56>{0x6c19fce0u,0x54905fu}, value<56>{0x8411ceafu,0x5541d1u},
		value<56>{0x9c09a07fu,0x55f343u}, value<56>{0xb401724eu,0x56a4b5u}, value<56>{0xcbf9441eu,0x575627u}, value<56>{0xe3f115edu,0x580799u},
		value<56>{0xfbe8e7bdu,0x58b90bu}, value<56>{0x13e0b98cu,0x596a7eu}, value<56>{0x2bd88b5cu,0x5a1bf0u}, value<56>{0x43d05d2bu,0x5acd62u},
		value<56>{0x5bc82efbu,0x5b7ed4u}, value<56>{0x73c000cau,0x5c3046u}, value<56>{0x8bb7d29au,0x5ce1b8u}, value<56>{0xa3afa469u,0x5d932au},
		value<56>{0xbba77639u,0x5e449cu}, value<56>{0xd39f4808u,0x5ef60eu}, value<56>{0xeb9719d8u,0x5fa780u}, value<56>{0x038eeba7u,0x6058f3u},
		value<56>{0x1b86bd77u,0x610a65u}, value<56>{0x337e8f46u,0x61bbd7u}, value<56>{0x4b766115u,0x626d49u}, value<56>{0x636e32e5u,0x631ebbu},
		value<56>{0x7b6604b4u,0x63d02du}, value<56>{0x935dd684u,0x64819fu}, value<56>{0xab55a853u,0x653311u}, value<56>{0xc34d7a23u,0x65e483u},
		value<56>{0xdb454bf2u,0x6695f5u}, value<56>{0xf33d1dc2u,0x674767u}, value<56>{0x0b34ef91u,0x67f8dau}, value<56>{0x232cc161u,0x68aa4cu},
		value<56>{0x3b249330u,0x695bbeu}, value<56>{0x531c6500u,0x6a0d30u}, value<56>{0x6b1436cfu,0x6abea2u}, value<56>{0x830c089fu,0x6b7014u},
		value<56>{0x9b03da6eu,0x6c2186u}, value<56>{0xb2fbac3eu,0x6cd2f8u}, value<56>{0xcaf37e0du,0x6d846au}, value<56>{0xe2eb4fddu,0x6e35dcu},
		value<56>{0xfae321acu,0x6ee74eu}, value<56>{0x12daf37cu,0x6f98c1u}, value<56>{0x2ad2c54bu,0x704a33u}, value<56>{0x42ca971au,0x70fba5u},
		value<56>{0x5ac268eau,0x71ad17u}, value<56>{0x72ba3ab9u,0x725e89u}, value<56>{0x8ab20c89u,0x730ffbu}, value<56>{0xa2a9de58u,0x73c16du},
		value<56>{0xbaa1b028u,0x7472dfu}, value<56>{0xd29981f7u,0x752451u}, value<56>{0xea9153c7u,0x75d5c3u}, value<56>{0x02892596u,0x768736u},
		value<56>{0x1a80f766u,0x7738a8u}, value<56>{0x3278c935u,0x77ea1au}, value<56>{0x4a709b05u,0x789b8cu}, value<56>{0x62686cd4u,0x794cfeu},
		value<56>{0x7a603ea4u,0x79fe70u}, value<56>{0x92581073u,0x7aafe2u}, value<56>{0xaa4fe243u,0x7b6154u}, value<56>{0xc247b412u,0x7c12c6u},
		value<56>{0xda3f85e2u,0x7cc438u}, value<56>{0xf23757b1u,0x7d75aau}, value<56>{0x0a2f2981u,0x7e271du}, value<56>{0x2226fb50u,0x7ed88fu},
		value<56>{0x3a1ecd1fu,0x7f8a01u}, value<56>{0x52169eefu,0x803b73u}, value<56>{0x6a0e70beu,0x80ece5u}, value<56>{0x8206428eu,0x819e57u},
		value<56>{0x99fe145du,0x824fc9u}, value<56>{0xb1f5e62du,0x83013bu}, value<56>{0xc9edb7fcu,0x83b2adu}, value<56>{0xe1e589ccu,0x84641fu},
		value<56>{0xf9dd5b9bu,0x851591u}, value<56>{0x11d52d6bu,0x85c704u}, value<56>{0x29ccff3au,0x867876u}, value<56>{0x41c4d10au,0x8729e8u},
		value<56>{0x59bca2d9u,0x87db5au}, value<56>{0x71b474a9u,0x888cccu}, value<56>{0x89ac4678u,0x893e3eu}, value<56>{0xa1a41848u,0x89efb0u},
		value<56>{0xb99bea17u,0x8aa122u}, value<56>{0xd193bbe7u,0x8b5294u}, value<56>{0xe98b8db6u,0x8c0406u}, value<56>{0x01835f85u,0x8cb579u},
		value<56>{0x197b3155u,0x8d66ebu}, value<56>{0x31730324u,0x8e185du}, value<56>{0x496ad4f4u,0x8ec9cfu}, value<56>{0x6162a6c3u,0x8f7b41u},
		value<56>{0x795a7893u,0x902cb3u}, value<56>{0x91524a62u,0x90de25u}, value<56>{0xa94a1c32u,0x918f97u}, value<56>{0xc141ee01u,0x924109u},
		value<56>{0xd939bfd1u,0x92f27bu}, value<56>{0xf13191a0u,0x93a3edu}, value<56>{0x09296370u,0x945560u}, value<56>{0x2121353fu,0x9506d2u},
		value<56>{0x3919070fu,0x95b844u}, value<56>{0x5110d8deu,0x9669b6u}, value<56>{0x6908aaaeu,0x971b28u}, value<56>{0x81007c7du,0x97cc9au},
		value<56>{0x98f84e4du,0x987e0cu}, value<56>{0xb0f0201cu,0x992f7eu}, value<56>{0xc8e7f1ecu,0x99e0f0u}, value<56>{0xe0dfc3bbu,0x9a9262u},
		value<56>{0xf8d7958au,0x9b43d4u}, value<56>{0x10cf675au,0x9bf547u}, value<56>{0x28c73929u,0x9ca6b9u}, value<56>{0x40bf0af9u,0x9d582bu},
		value<56>{0x58b6dcc8u,0x9e099du}, value<56>{0x70aeae98u,0x9ebb0fu}, value<56>{0x88a68067u,0x9f6c81u}, value<56>{0xa09e5237u,0xa01df3u},
		value<56>{0xb8962406u,0xa0cf65u}, value<56>{0xd08df5d6u,0xa180d7u}, value<56>{0xe885c7a5u,0xa23249u}, value<56>{0x007d9975u,0xa2e3bcu},
		value<56>{0x18756b44u,0xa3952eu}, value<56>{0x306d3d14u,0xa446a0u}, value<56>{0x48650ee3u,0xa4f812u}, value<56>{0x605ce0b3u,0xa5a984u},
		value<56>{0x7854b282u,0xa65af6u}, value<56>{0x904c8452u,0xa70c68u}, value<56>{0xa8445621u,0xa7bddau}, value<56>{0xc03c27f0u,0xa86f4cu},
		value<56>{0xd833f9c0u,0xa920beu}, value<56>{0xf02bcb8fu,0xa9d230u}, value<56>{0x08239d5fu,0xaa83a3u}, value<56>{0x201b6f2eu,0xab3515u},
		value<56>{0x381340feu,0xabe687u}, value<56>{0x500b12cdu,0xac97f9u}, value<56>{0x6802e49du,0xad496bu}, value<56>{0x7ffab66cu,0xadfaddu},
		value<56>{0x97f2883cu,0xaeac4fu}, value<56>{0xafea5a0bu,0xaf5dc1u}, value<56>{0xc7e22bdbu,0xb00f33u}, value<56>{0xdfd9fdaau,0xb0c0a5u},
	};
	std::copy(std::begin(mem_init_5), std::end(mem_init_5), &memory_p_nltab.data[0]);
}

bool p_eml45__cell::eval(performer *performer) {
	bool converged = true;
	bool posedge_p_clk = this->posedge_p_clk();
	value<128> i_procmux_24_1041__Y;
	value<128> i_procmux_24_1038__Y;
	value<128> i_procmux_24_1035__Y;
	value<128> i_procmux_24_1032__Y;
	value<128> i_procmux_24_1029__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:306.11-306.25
	value<1> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_306_24_le_24_983__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:305.11-305.27
	value<1> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_305_24_ge_24_982__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:299.27-299.60
	value<12> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_299_24_add_24_979__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:65.14-65.21
	value<1> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_65_24_reduce__or_24_964__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	value<128> i_5_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_962;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:64.14-64.21
	value<1> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_64_24_reduce__or_24_961__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	value<128> i_4_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_959;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:63.14-63.22
	value<1> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_63_24_reduce__or_24_958__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	value<128> i_3_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_956;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:62.14-62.23
	value<1> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_62_24_reduce__or_24_955__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	value<128> i_2_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_953;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:61.14-61.23
	value<1> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_61_24_reduce__or_24_952__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	value<128> i_1_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_950;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:60.14-60.24
	value<1> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_60_24_reduce__or_24_949__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:252.7-252.14
	value<1> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_252_24_ge_24_915__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:241.24-241.39
	value<10> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_241_24_add_24_907__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:224.20-224.40
	value<58> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_224_24_add_24_897__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:223.21-223.39
	value<58> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_223_24_add_24_895__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:222.20-222.36
	value<58> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_222_24_add_24_893__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_14_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_886;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_13_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_883;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_12_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_880;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_11_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_877;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_10_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_874;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_9_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_871;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_8_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_868;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_7_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_865;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_6_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_862;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_5_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_859;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_4_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_856;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_3_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_853;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_2_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_850;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	value<44> i_1_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_847;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_14_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_834;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_13_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_831;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_12_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_828;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_11_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_825;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_10_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_822;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_9_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_819;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_8_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_816;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_7_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_813;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_6_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_810;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_5_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_807;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_4_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_804;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_3_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_801;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_2_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_798;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<30> i_1_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_795;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_27_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_788;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_26_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_784;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_25_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_780;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_24_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_776;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_23_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_772;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_22_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_768;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_21_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_764;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_20_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_760;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_19_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_756;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_17_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_636;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_16_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_632;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_15_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_628;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_14_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_624;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_13_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_620;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_12_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_616;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_11_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_612;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_10_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_608;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_8_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_488;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_7_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_484;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_6_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_480;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_5_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_476;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_4_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_472;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_3_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_468;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_2_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_464;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	value<56> i_1_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_460;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_6_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_431;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_5_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_428;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_4_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_425;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_3_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_422;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_2_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_419;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_1_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_416;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_6_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_410;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_5_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_407;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_4_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_404;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_3_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_401;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_2_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_398;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	value<55> i_1_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_395;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:188.37-188.41
	value<72> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_188_24_memrd_24_385_24__5c_rom2__DATA;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	value<43> i_4_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_371;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	value<43> i_3_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_368;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	value<43> i_2_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_365;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	value<43> i_1_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_362;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	value<44> i_5_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_356;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	value<44> i_4_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_353;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	value<44> i_3_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_350;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	value<44> i_2_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_347;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	value<44> i_1_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_344;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:166.30-166.35
	value<56> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_166_24_memrd_24_334_24__5c_nltab__DATA;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:166.10-166.14
	value<68> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_166_24_memrd_24_333_24__5c_rom1__DATA;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:152.18-152.53
	value<38> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_152_24_ternary_24_320__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_11_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_294;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_10_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_291;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_9_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_288;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_8_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_285;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_7_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_282;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_6_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_279;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_5_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_276;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_4_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_273;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_3_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_270;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_2_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_267;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_1_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_264;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_11_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_258;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_10_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_255;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_9_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_252;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_8_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_249;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_7_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_246;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_6_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_243;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_5_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_240;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_4_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_237;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_3_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_234;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_2_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_231;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<49> i_1_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_228;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_12_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_222;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_11_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_219;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_10_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_216;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_9_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_213;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_8_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_210;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_7_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_207;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_6_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_204;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_5_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_201;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_4_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_198;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_3_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_195;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_2_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_192;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	value<50> i_1_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_189;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_9_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_162;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_8_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_159;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_7_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_156;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_6_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_153;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_5_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_150;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_4_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_147;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_3_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_144;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_2_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_141;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_1_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_138;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_9_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_132;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_8_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_129;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_7_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_126;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_6_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_123;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_5_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_120;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_4_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_117;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_3_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_114;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_2_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_111;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<31> i_1_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_108;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<20> i_9_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_101;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<20> i_8_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_98;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<20> i_7_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_95;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<20> i_6_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_92;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<20> i_5_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_89;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<20> i_4_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_86;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<20> i_3_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_83;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<20> i_2_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_80;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	value<20> i_1_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_77;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:102.36-102.41
	value<47> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_102_24_memrd_24_63_24__5c_t2tab__DATA;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:102.10-102.15
	value<47> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_102_24_memrd_24_62_24__5c_t1tab__DATA;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:92.18-92.81
	value<57> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_92_24_ternary_24_56__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:90.37-90.42
	value<56> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_90_24_memrd_24_53_24__5c_nltab__DATA;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:74.20-74.32
	value<1> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_74_24_ge_24_28__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:299.20-299.24
	value<12> p_be19;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:298.13-298.15
	value<38> p_q1;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:296.13-296.14
	value<37> p_q;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.63-266.65
	value<92> p_cz;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.32-266.34
	value<92> p_cy;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.13-266.15
	value<92> p_cx;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:242.19-242.24
	value<10> p_slraw;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:241.19-241.21
	value<10> p_se;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:240.13-240.18
	value<1> p_usehi;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:239.19-239.24
	value<10> p_ee11s;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:206.13-206.15
	value<15> p_hh;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:151.13-151.15
	value<1> p_hi;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:150.13-150.15
	value<36> p_fb;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:147.13-147.16
	value<8> p_eb0;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:76.13-76.16
	value<8> p_rsh;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:73.13-73.15
	value<37> p_ma;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:72.13-72.15
	value<8> p_ea;
	// cells $procmux$1413 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$462
	i_1_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_460 = (p_r2__8.curr.slice<24>().val() ? add_uu<56>(value<56>{0u,0u}, p_r2__8.curr.slice<51>().val().repeat<28>().concat(p_r2__8.curr.slice<51,24>()).val()) : value<56>{0u,0u});
	// cells $procmux$1410 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$466
	i_2_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_464 = (p_r2__8.curr.slice<25>().val() ? add_uu<56>(i_1_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_460, p_r2__8.curr.slice<51>().val().repeat<27>().concat(p_r2__8.curr.slice<51,24>()).concat(value<1>{0u}).val()) : i_1_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_460);
	// cells $procmux$1407 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$470
	i_3_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_468 = (p_r2__8.curr.slice<26>().val() ? add_uu<56>(i_2_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_464, p_r2__8.curr.slice<51>().val().repeat<26>().concat(p_r2__8.curr.slice<51,24>()).concat(value<2>{0u}).val()) : i_2_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_464);
	// cells $procmux$1404 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$474
	i_4_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_472 = (p_r2__8.curr.slice<27>().val() ? add_uu<56>(i_3_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_468, p_r2__8.curr.slice<51>().val().repeat<25>().concat(p_r2__8.curr.slice<51,24>()).concat(value<3>{0u}).val()) : i_3_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_468);
	// cells $procmux$1401 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$478
	i_5_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_476 = (p_r2__8.curr.slice<28>().val() ? add_uu<56>(i_4_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_472, p_r2__8.curr.slice<51>().val().repeat<24>().concat(p_r2__8.curr.slice<51,24>()).concat(value<4>{0u}).val()) : i_4_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_472);
	// cells $procmux$1398 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$482
	i_6_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_480 = (p_r2__8.curr.slice<29>().val() ? add_uu<56>(i_5_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_476, p_r2__8.curr.slice<51>().val().repeat<23>().concat(p_r2__8.curr.slice<51,24>()).concat(value<5>{0u}).val()) : i_5_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_476);
	// connection
	p_hh = p_r2__8.curr.slice<51,37>().val();
	// cells $procmux$1395 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$486
	i_7_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_484 = (p_r2__8.curr.slice<30>().val() ? add_uu<56>(i_6_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_480, p_r2__8.curr.slice<51>().val().repeat<22>().concat(p_r2__8.curr.slice<51,24>()).concat(value<6>{0u}).val()) : i_6_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_480);
	// cells $procmux$1302 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$610
	i_10_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_608 = (p_r2__8.curr.slice<33>().val() ? add_uu<56>(value<56>{0u,0u}, p_r2__8.curr.slice<51>().val().repeat<19>().concat(p_r2__8.curr.slice<51,24>()).concat(value<9>{0u}).val()) : value<56>{0u,0u});
	// cells $procmux$1161 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$797
	i_1_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_795 = (p_hh.slice<0>().val() ? add_uu<30>(value<30>{0u}, p_r2__8.curr.slice<51>().val().repeat<15>().concat(p_r2__8.curr.slice<51,37>()).val()) : value<30>{0u});
	// cells $procmux$1116 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$849
	i_1_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_847 = (p_h__9.curr.slice<0>().val() ? add_uu<44>(value<44>{0u,0u}, value<14>{0u}.concat(p_h2__9.curr).val()) : value<44>{0u,0u});
	// cells $procmux$1392 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$490
	i_8_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_488 = (p_r2__8.curr.slice<31>().val() ? add_uu<56>(i_7_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_484, p_r2__8.curr.slice<51>().val().repeat<21>().concat(p_r2__8.curr.slice<51,24>()).concat(value<7>{0u}).val()) : i_7_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_484);
	// cells $procmux$1299 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$614
	i_11_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_612 = (p_r2__8.curr.slice<34>().val() ? add_uu<56>(i_10_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_608, p_r2__8.curr.slice<51>().val().repeat<18>().concat(p_r2__8.curr.slice<51,24>()).concat(value<10>{0u}).val()) : i_10_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_608);
	// cells $procmux$1158 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$800
	i_2_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_798 = (p_hh.slice<1>().val() ? add_uu<30>(i_1_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_795, p_r2__8.curr.slice<51>().val().repeat<14>().concat(p_r2__8.curr.slice<51,37>()).concat(value<1>{0u}).val()) : i_1_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_795);
	// cells $procmux$1113 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$852
	i_2_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_850 = (p_h__9.curr.slice<1>().val() ? add_uu<44>(i_1_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_847, value<13>{0u}.concat(p_h2__9.curr).concat(value<1>{0u}).val()) : i_1_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_847);
	// cells $procmux$1296 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$618
	i_12_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_616 = (p_r2__8.curr.slice<35>().val() ? add_uu<56>(i_11_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_612, p_r2__8.curr.slice<51>().val().repeat<17>().concat(p_r2__8.curr.slice<51,24>()).concat(value<11>{0u}).val()) : i_11_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_612);
	// cells $procmux$1599 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$191
	i_1_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_189 = (p_w8.curr.slice<34>().val() ? add_uu<50>(value<50>{0u,0u}, value<13>{0u}.concat(p_t1__8.curr.slice<46,10>()).val()) : value<50>{0u,0u});
	// cells $procmux$1155 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$803
	i_3_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_801 = (p_hh.slice<2>().val() ? add_uu<30>(i_2_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_798, p_r2__8.curr.slice<51>().val().repeat<13>().concat(p_r2__8.curr.slice<51,37>()).concat(value<2>{0u}).val()) : i_2_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_798);
	// cells $procmux$1110 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$855
	i_3_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_853 = (p_h__9.curr.slice<2>().val() ? add_uu<44>(i_2_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_850, value<12>{0u}.concat(p_h2__9.curr).concat(value<2>{0u}).val()) : i_2_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_850);
	// cells $procmux$1293 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$622
	i_13_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_620 = (p_r2__8.curr.slice<36>().val() ? add_uu<56>(i_12_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_616, p_r2__8.curr.slice<51>().val().repeat<16>().concat(p_r2__8.curr.slice<51,24>()).concat(value<12>{0u}).val()) : i_12_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_616);
	// cells $procmux$1596 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$194
	i_2_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_192 = (p_w8.curr.slice<35>().val() ? add_uu<50>(i_1_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_189, value<12>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<1>{0u}).val()) : i_1_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_189);
	// cells $procmux$1560 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$230
	i_1_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_228 = (p_w8.curr.slice<22>().val() ? add_uu<49>(value<49>{0u,0u}, value<12>{0u}.concat(p_t1__8.curr.slice<46,10>()).val()) : value<49>{0u,0u});
	// cells $procmux$1524 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$266
	i_1_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_264 = (p_w8.curr.slice<10>().val() ? add_uu<49>(value<49>{0u,0u}, value<12>{0u}.concat(p_t1__8.curr.slice<46,10>()).val()) : value<49>{0u,0u});
	// cells $procmux$1152 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$806
	i_4_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_804 = (p_hh.slice<3>().val() ? add_uu<30>(i_3_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_801, p_r2__8.curr.slice<51>().val().repeat<12>().concat(p_r2__8.curr.slice<51,37>()).concat(value<3>{0u}).val()) : i_3_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_801);
	// cells $procmux$1107 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$858
	i_4_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_856 = (p_h__9.curr.slice<3>().val() ? add_uu<44>(i_3_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_853, value<11>{0u}.concat(p_h2__9.curr).concat(value<3>{0u}).val()) : i_3_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_853);
	// cells $procmux$1290 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$626
	i_14_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_624 = (p_r2__8.curr.slice<37>().val() ? add_uu<56>(i_13_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_620, p_r2__8.curr.slice<51>().val().repeat<15>().concat(p_r2__8.curr.slice<51,24>()).concat(value<13>{0u}).val()) : i_13_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_620);
	// cells $procmux$1593 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$197
	i_3_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_195 = (p_w8.curr.slice<36>().val() ? add_uu<50>(i_2_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_192, value<11>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<2>{0u}).val()) : i_2_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_192);
	// cells $procmux$1557 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$233
	i_2_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_231 = (p_w8.curr.slice<23>().val() ? add_uu<49>(i_1_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_228, value<11>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<1>{0u}).val()) : i_1_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_228);
	// cells $procmux$1521 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$269
	i_2_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_267 = (p_w8.curr.slice<11>().val() ? add_uu<49>(i_1_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_264, value<11>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<1>{0u}).val()) : i_1_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_264);
	// cells $procmux$1149 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$809
	i_5_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_807 = (p_hh.slice<4>().val() ? add_uu<30>(i_4_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_804, p_r2__8.curr.slice<51>().val().repeat<11>().concat(p_r2__8.curr.slice<51,37>()).concat(value<4>{0u}).val()) : i_4_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_804);
	// cells $procmux$1104 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$861
	i_5_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_859 = (p_h__9.curr.slice<4>().val() ? add_uu<44>(i_4_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_856, value<10>{0u}.concat(p_h2__9.curr).concat(value<4>{0u}).val()) : i_4_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_856);
	// cells $procmux$1287 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$630
	i_15_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_628 = (p_r2__8.curr.slice<38>().val() ? add_uu<56>(i_14_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_624, p_r2__8.curr.slice<51>().val().repeat<14>().concat(p_r2__8.curr.slice<51,24>()).concat(value<14>{0u}).val()) : i_14_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_624);
	// cells $procmux$1689 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:31$add$79
	i_1_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_77 = (p_sig5.curr.slice<18>().val() ? add_uu<20>(value<20>{0u}, value<10>{0u}.concat(p_sig5.curr.slice<27,18>()).val()) : value<20>{0u});
	// cells $procmux$1659 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$110
	i_1_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_108 = (p_sig5.curr.slice<18>().val() ? add_uu<31>(value<31>{0u}, value<10>{0u}.concat(p_t2__5.curr.slice<46,26>()).val()) : value<31>{0u});
	// cells $procmux$1629 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$140
	i_1_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_138 = (p_sig5.curr.slice<8>().val() ? add_uu<31>(value<31>{0u}, value<10>{0u}.concat(p_t2__5.curr.slice<46,26>()).val()) : value<31>{0u});
	// cells $procmux$1590 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$200
	i_4_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_198 = (p_w8.curr.slice<37>().val() ? add_uu<50>(i_3_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_195, value<10>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<3>{0u}).val()) : i_3_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_195);
	// cells $procmux$1554 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$236
	i_3_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_234 = (p_w8.curr.slice<24>().val() ? add_uu<49>(i_2_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_231, value<10>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<2>{0u}).val()) : i_2_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_231);
	// cells $procmux$1518 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$272
	i_3_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_270 = (p_w8.curr.slice<12>().val() ? add_uu<49>(i_2_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_267, value<10>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<2>{0u}).val()) : i_2_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_267);
	// cells $procmux$1191 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$758
	i_19_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_756 = (p_r2__8.curr.slice<42>().val() ? add_uu<56>(value<56>{0u,0u}, p_r2__8.curr.slice<51>().val().repeat<10>().concat(p_r2__8.curr.slice<51,24>()).concat(value<18>{0u}).val()) : value<56>{0u,0u});
	// cells $procmux$1146 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$812
	i_6_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_810 = (p_hh.slice<5>().val() ? add_uu<30>(i_5_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_807, p_r2__8.curr.slice<51>().val().repeat<10>().concat(p_r2__8.curr.slice<51,37>()).concat(value<5>{0u}).val()) : i_5_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_807);
	// cells $procmux$1101 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$864
	i_6_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_862 = (p_h__9.curr.slice<5>().val() ? add_uu<44>(i_5_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_859, value<9>{0u}.concat(p_h2__9.curr).concat(value<5>{0u}).val()) : i_5_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_859);
	// cells $procmux$1284 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$634
	i_16_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_632 = (p_r2__8.curr.slice<39>().val() ? add_uu<56>(i_15_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_628, p_r2__8.curr.slice<51>().val().repeat<13>().concat(p_r2__8.curr.slice<51,24>()).concat(value<15>{0u}).val()) : i_15_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_628);
	// cells $procmux$1686 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:31$add$82
	i_2_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_80 = (p_sig5.curr.slice<19>().val() ? add_uu<20>(i_1_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_77, value<9>{0u}.concat(p_sig5.curr.slice<27,18>()).concat(value<1>{0u}).val()) : i_1_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_77);
	// cells $procmux$1656 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$113
	i_2_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_111 = (p_sig5.curr.slice<19>().val() ? add_uu<31>(i_1_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_108, value<9>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<1>{0u}).val()) : i_1_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_108);
	// cells $procmux$1626 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$143
	i_2_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_141 = (p_sig5.curr.slice<9>().val() ? add_uu<31>(i_1_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_138, value<9>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<1>{0u}).val()) : i_1_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_138);
	// cells $procmux$1587 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$203
	i_5_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_201 = (p_w8.curr.slice<38>().val() ? add_uu<50>(i_4_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_198, value<9>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<4>{0u}).val()) : i_4_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_198);
	// cells $procmux$1551 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$239
	i_4_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_237 = (p_w8.curr.slice<25>().val() ? add_uu<49>(i_3_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_234, value<9>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<3>{0u}).val()) : i_3_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_234);
	// cells $procmux$1515 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$275
	i_4_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_273 = (p_w8.curr.slice<13>().val() ? add_uu<49>(i_3_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_270, value<9>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<3>{0u}).val()) : i_3_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_270);
	// cells $procmux$1188 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$762
	i_20_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_760 = (p_r2__8.curr.slice<43>().val() ? add_uu<56>(i_19_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_756, p_r2__8.curr.slice<51>().val().repeat<9>().concat(p_r2__8.curr.slice<51,24>()).concat(value<19>{0u}).val()) : i_19_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_756);
	// cells $procmux$1143 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$815
	i_7_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_813 = (p_hh.slice<6>().val() ? add_uu<30>(i_6_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_810, p_r2__8.curr.slice<51>().val().repeat<9>().concat(p_r2__8.curr.slice<51,37>()).concat(value<6>{0u}).val()) : i_6_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_810);
	// cells $procmux$1098 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$867
	i_7_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_865 = (p_h__9.curr.slice<6>().val() ? add_uu<44>(i_6_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_862, value<8>{0u}.concat(p_h2__9.curr).concat(value<6>{0u}).val()) : i_6_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_862);
	// cells $procmux$1281 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$638
	i_17_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_636 = (p_r2__8.curr.slice<40>().val() ? add_uu<56>(i_16_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_632, p_r2__8.curr.slice<51>().val().repeat<12>().concat(p_r2__8.curr.slice<51,24>()).concat(value<16>{0u}).val()) : i_16_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_632);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:60.14-60.24
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:60$reduce_or$949
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_60_24_reduce__or_24_949__Y = reduce_or<1>(value<38>{0u,0u}.concat(p_mr16.curr.slice<89,64>()).val());
	// cells $procmux$1683 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:31$add$85
	i_3_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_83 = (p_sig5.curr.slice<20>().val() ? add_uu<20>(i_2_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_80, value<8>{0u}.concat(p_sig5.curr.slice<27,18>()).concat(value<2>{0u}).val()) : i_2_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_80);
	// cells $procmux$1653 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$116
	i_3_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_114 = (p_sig5.curr.slice<20>().val() ? add_uu<31>(i_2_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_111, value<8>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<2>{0u}).val()) : i_2_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_111);
	// cells $procmux$1623 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$146
	i_3_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_144 = (p_sig5.curr.slice<10>().val() ? add_uu<31>(i_2_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_141, value<8>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<2>{0u}).val()) : i_2_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_141);
	// cells $procmux$1584 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$206
	i_6_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_204 = (p_w8.curr.slice<39>().val() ? add_uu<50>(i_5_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_201, value<8>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<5>{0u}).val()) : i_5_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_201);
	// cells $procmux$1548 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$242
	i_5_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_240 = (p_w8.curr.slice<26>().val() ? add_uu<49>(i_4_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_237, value<8>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<4>{0u}).val()) : i_4_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_237);
	// cells $procmux$1512 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$278
	i_5_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_276 = (p_w8.curr.slice<14>().val() ? add_uu<49>(i_4_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_273, value<8>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<4>{0u}).val()) : i_4_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_273);
	// cells $procmux$1185 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$766
	i_21_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_764 = (p_r2__8.curr.slice<44>().val() ? add_uu<56>(i_20_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_760, p_r2__8.curr.slice<51>().val().repeat<8>().concat(p_r2__8.curr.slice<51,24>()).concat(value<20>{0u}).val()) : i_20_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_760);
	// cells $procmux$1140 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$818
	i_8_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_816 = (p_hh.slice<7>().val() ? add_uu<30>(i_7_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_813, p_r2__8.curr.slice<51>().val().repeat<8>().concat(p_r2__8.curr.slice<51,37>()).concat(value<7>{0u}).val()) : i_7_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_813);
	// cells $procmux$1095 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$870
	i_8_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_868 = (p_h__9.curr.slice<7>().val() ? add_uu<44>(i_7_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_865, value<7>{0u}.concat(p_h2__9.curr).concat(value<7>{0u}).val()) : i_7_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_865);
	// \full_case: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:60.30-60.38|hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:60.26-60.52
	// cell $procmux$1041
	i_procmux_24_1041__Y = (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_60_24_reduce__or_24_949__Y ? value<102>{0u,0u,0u,0u}.concat(p_mr16.curr.slice<89,64>()).val() : value<38>{0u,0u}.concat(p_mr16.curr).val());
	// connection
	i_1_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_950 = i_procmux_24_1041__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:61.14-61.23
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:61$reduce_or$952
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_61_24_reduce__or_24_952__Y = reduce_or<1>(i_1_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_950.slice<63,32>().val());
	// cells $procmux$1680 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:31$add$88
	i_4_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_86 = (p_sig5.curr.slice<21>().val() ? add_uu<20>(i_3_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_83, value<7>{0u}.concat(p_sig5.curr.slice<27,18>()).concat(value<3>{0u}).val()) : i_3_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_83);
	// cells $procmux$1650 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$119
	i_4_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_117 = (p_sig5.curr.slice<21>().val() ? add_uu<31>(i_3_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_114, value<7>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<3>{0u}).val()) : i_3_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_114);
	// cells $procmux$1620 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$149
	i_4_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_147 = (p_sig5.curr.slice<11>().val() ? add_uu<31>(i_3_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_144, value<7>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<3>{0u}).val()) : i_3_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_144);
	// cells $procmux$1581 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$209
	i_7_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_207 = (p_w8.curr.slice<40>().val() ? add_uu<50>(i_6_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_204, value<7>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<6>{0u}).val()) : i_6_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_204);
	// cells $procmux$1545 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$245
	i_6_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_243 = (p_w8.curr.slice<27>().val() ? add_uu<49>(i_5_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_240, value<7>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<5>{0u}).val()) : i_5_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_240);
	// cells $procmux$1509 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$281
	i_6_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_279 = (p_w8.curr.slice<15>().val() ? add_uu<49>(i_5_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_276, value<7>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<5>{0u}).val()) : i_5_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_276);
	// cells $procmux$1455 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:41$add$397
	i_1_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_395 = (p_r2q5.curr.slice<58>().val() ? add_uu<55>(value<55>{0u,0u}, p_r1__5.curr.slice<40>().val().repeat<14>().concat(p_r1__5.curr).val()) : value<55>{0u,0u});
	// cells $procmux$1434 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:43$add$418
	i_1_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_416 = (p_r2q5.curr.slice<65>().val() ? add_uu<55>(value<55>{0u,0u}, p_r1__5.curr.slice<40>().val().repeat<7>().concat(p_r1__5.curr).concat(value<7>{0u}).val()) : value<55>{0u,0u});
	// cells $procmux$1182 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$770
	i_22_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_768 = (p_r2__8.curr.slice<45>().val() ? add_uu<56>(i_21_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_764, p_r2__8.curr.slice<51>().val().repeat<7>().concat(p_r2__8.curr.slice<51,24>()).concat(value<21>{0u}).val()) : i_21_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_764);
	// cells $procmux$1137 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$821
	i_9_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_819 = (p_hh.slice<8>().val() ? add_uu<30>(i_8_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_816, p_r2__8.curr.slice<51>().val().repeat<7>().concat(p_r2__8.curr.slice<51,37>()).concat(value<8>{0u}).val()) : i_8_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_816);
	// cells $procmux$1092 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$873
	i_9_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_871 = (p_h__9.curr.slice<8>().val() ? add_uu<44>(i_8_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_868, value<6>{0u}.concat(p_h2__9.curr).concat(value<8>{0u}).val()) : i_8_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_868);
	// \full_case: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:61.30-61.38|hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:61.26-61.52
	// cell $procmux$1038
	i_procmux_24_1038__Y = (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_61_24_reduce__or_24_952__Y ? value<32>{0u}.concat(i_procmux_24_1041__Y.slice<127,32>()).val() : i_1_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_950);
	// connection
	i_2_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_953 = i_procmux_24_1038__Y;
	// cells $procmux$1677 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:31$add$91
	i_5_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_89 = (p_sig5.curr.slice<22>().val() ? add_uu<20>(i_4_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_86, value<6>{0u}.concat(p_sig5.curr.slice<27,18>()).concat(value<4>{0u}).val()) : i_4_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_86);
	// cells $procmux$1647 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$122
	i_5_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_120 = (p_sig5.curr.slice<22>().val() ? add_uu<31>(i_4_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_117, value<6>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<4>{0u}).val()) : i_4_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_117);
	// cells $procmux$1617 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$152
	i_5_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_150 = (p_sig5.curr.slice<12>().val() ? add_uu<31>(i_4_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_147, value<6>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<4>{0u}).val()) : i_4_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_147);
	// cells $procmux$1578 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$212
	i_8_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_210 = (p_w8.curr.slice<41>().val() ? add_uu<50>(i_7_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_207, value<6>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<7>{0u}).val()) : i_7_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_207);
	// cells $procmux$1542 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$248
	i_7_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_246 = (p_w8.curr.slice<28>().val() ? add_uu<49>(i_6_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_243, value<6>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<6>{0u}).val()) : i_6_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_243);
	// cells $procmux$1506 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$284
	i_7_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_282 = (p_w8.curr.slice<16>().val() ? add_uu<49>(i_6_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_279, value<6>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<6>{0u}).val()) : i_6_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_279);
	// cells $procmux$1488 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:27$add$346
	i_1_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_344 = (p_r1q2.curr.slice<62>().val() ? add_uu<44>(value<44>{0u,0u}, value<6>{0u}.concat(p_y2.curr).val()) : value<44>{0u,0u});
	// cells $procmux$1452 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:41$add$400
	i_2_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_398 = (p_r2q5.curr.slice<59>().val() ? add_uu<55>(i_1_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_395, p_r1__5.curr.slice<40>().val().repeat<13>().concat(p_r1__5.curr).concat(value<1>{0u}).val()) : i_1_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_395);
	// cells $procmux$1431 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:43$add$421
	i_2_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_419 = (p_r2q5.curr.slice<66>().val() ? add_uu<55>(i_1_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_416, p_r1__5.curr.slice<40>().val().repeat<6>().concat(p_r1__5.curr).concat(value<8>{0u}).val()) : i_1_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_416);
	// cells $procmux$1179 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$774
	i_23_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_772 = (p_r2__8.curr.slice<46>().val() ? add_uu<56>(i_22_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_768, p_r2__8.curr.slice<51>().val().repeat<6>().concat(p_r2__8.curr.slice<51,24>()).concat(value<22>{0u}).val()) : i_22_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_768);
	// cells $procmux$1134 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$824
	i_10_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_822 = (p_hh.slice<9>().val() ? add_uu<30>(i_9_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_819, p_r2__8.curr.slice<51>().val().repeat<6>().concat(p_r2__8.curr.slice<51,37>()).concat(value<9>{0u}).val()) : i_9_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_819);
	// cells $procmux$1089 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$876
	i_10_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_874 = (p_h__9.curr.slice<9>().val() ? add_uu<44>(i_9_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_871, value<5>{0u}.concat(p_h2__9.curr).concat(value<9>{0u}).val()) : i_9_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_871);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:62.14-62.23
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:62$reduce_or$955
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_62_24_reduce__or_24_955__Y = reduce_or<1>(i_2_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_953.slice<31,16>().val());
	// connection
	p_q = p_nrm18.curr.slice<89,53>().val();
	// \full_case: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:62.30-62.38|hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:62.26-62.52
	// cell $procmux$1035
	i_procmux_24_1035__Y = (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_62_24_reduce__or_24_955__Y ? value<16>{0u}.concat(i_procmux_24_1038__Y.slice<127,16>()).val() : i_2_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_953);
	// cells $procmux$1674 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:31$add$94
	i_6_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_92 = (p_sig5.curr.slice<23>().val() ? add_uu<20>(i_5_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_89, value<5>{0u}.concat(p_sig5.curr.slice<27,18>()).concat(value<5>{0u}).val()) : i_5_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_89);
	// cells $procmux$1644 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$125
	i_6_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_123 = (p_sig5.curr.slice<23>().val() ? add_uu<31>(i_5_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_120, value<5>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<5>{0u}).val()) : i_5_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_120);
	// cells $procmux$1614 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$155
	i_6_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_153 = (p_sig5.curr.slice<13>().val() ? add_uu<31>(i_5_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_150, value<5>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<5>{0u}).val()) : i_5_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_150);
	// cells $procmux$1575 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$215
	i_9_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_213 = (p_w8.curr.slice<42>().val() ? add_uu<50>(i_8_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_210, value<5>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<8>{0u}).val()) : i_8_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_210);
	// cells $procmux$1539 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$251
	i_8_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_249 = (p_w8.curr.slice<29>().val() ? add_uu<49>(i_7_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_246, value<5>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<7>{0u}).val()) : i_7_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_246);
	// cells $procmux$1503 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$287
	i_8_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_285 = (p_w8.curr.slice<17>().val() ? add_uu<49>(i_7_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_282, value<5>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<7>{0u}).val()) : i_7_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_282);
	// cells $procmux$1485 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:27$add$349
	i_2_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_347 = (p_r1q2.curr.slice<63>().val() ? add_uu<44>(i_1_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_344, value<5>{0u}.concat(p_y2.curr).concat(value<1>{0u}).val()) : i_1_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_344);
	// cells $procmux$1470 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:29$add$364
	i_1_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_362 = (p_r1q2.curr.slice<57>().val() ? add_uu<43>(value<43>{0u,0u}, value<5>{0u}.concat(p_y2.curr).val()) : value<43>{0u,0u});
	// cells $procmux$1449 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:41$add$403
	i_3_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_401 = (p_r2q5.curr.slice<60>().val() ? add_uu<55>(i_2_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_398, p_r1__5.curr.slice<40>().val().repeat<12>().concat(p_r1__5.curr).concat(value<2>{0u}).val()) : i_2_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_398);
	// cells $procmux$1428 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:43$add$424
	i_3_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_422 = (p_r2q5.curr.slice<67>().val() ? add_uu<55>(i_2_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_419, p_r1__5.curr.slice<40>().val().repeat<5>().concat(p_r1__5.curr).concat(value<9>{0u}).val()) : i_2_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_419);
	// cells $procmux$1176 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$778
	i_24_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_776 = (p_r2__8.curr.slice<47>().val() ? add_uu<56>(i_23_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_772, p_r2__8.curr.slice<51>().val().repeat<5>().concat(p_r2__8.curr.slice<51,24>()).concat(value<23>{0u}).val()) : i_23_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_772);
	// cells $procmux$1131 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$827
	i_11_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_825 = (p_hh.slice<10>().val() ? add_uu<30>(i_10_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_822, p_r2__8.curr.slice<51>().val().repeat<5>().concat(p_r2__8.curr.slice<51,37>()).concat(value<10>{0u}).val()) : i_10_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_822);
	// cells $procmux$1086 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$879
	i_11_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_877 = (p_h__9.curr.slice<10>().val() ? add_uu<44>(i_10_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_874, value<4>{0u}.concat(p_h2__9.curr).concat(value<10>{0u}).val()) : i_10_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_874);
	// connection
	i_3_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_956 = i_procmux_24_1035__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:63.14-63.22
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:63$reduce_or$958
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_63_24_reduce__or_24_958__Y = reduce_or<1>(i_3_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_956.slice<15,8>().val());
	// connection
	p_eb0 = p_b.slice<43,36>().val();
	// cells $procmux$1671 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:31$add$97
	i_7_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_95 = (p_sig5.curr.slice<24>().val() ? add_uu<20>(i_6_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_92, value<4>{0u}.concat(p_sig5.curr.slice<27,18>()).concat(value<6>{0u}).val()) : i_6_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_92);
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:298$add$977 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297$and$976 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297$or$975 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297$reduce_or$974
	p_q1 = add_uu<38>(value<1>{0u}.concat(p_q).val(), value<37>{0u,0u}.concat(and_uu<1>(p_nrm18.curr.slice<52>().val(), or_uu<1>(reduce_or<1>(p_nrm18.curr.slice<51,0>().val()), p_q.slice<0>().val()))).val());
	// cells $procmux$1641 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$128
	i_7_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_126 = (p_sig5.curr.slice<24>().val() ? add_uu<31>(i_6_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_123, value<4>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<6>{0u}).val()) : i_6_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_123);
	// cells $procmux$1611 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$158
	i_7_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_156 = (p_sig5.curr.slice<14>().val() ? add_uu<31>(i_6_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_153, value<4>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<6>{0u}).val()) : i_6_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_153);
	// cells $procmux$1572 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$218
	i_10_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_216 = (p_w8.curr.slice<43>().val() ? add_uu<50>(i_9_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_213, value<4>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<9>{0u}).val()) : i_9_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_213);
	// cells $procmux$1536 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$254
	i_9_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_252 = (p_w8.curr.slice<30>().val() ? add_uu<49>(i_8_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_249, value<4>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<8>{0u}).val()) : i_8_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_249);
	// cells $procmux$1500 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$290
	i_9_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_288 = (p_w8.curr.slice<18>().val() ? add_uu<49>(i_8_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_285, value<4>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<8>{0u}).val()) : i_8_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_285);
	// cells $procmux$1482 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:27$add$352
	i_3_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_350 = (p_r1q2.curr.slice<64>().val() ? add_uu<44>(i_2_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_347, value<4>{0u}.concat(p_y2.curr).concat(value<2>{0u}).val()) : i_2_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_347);
	// cells $procmux$1467 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:29$add$367
	i_2_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_365 = (p_r1q2.curr.slice<58>().val() ? add_uu<43>(i_1_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_362, value<4>{0u}.concat(p_y2.curr).concat(value<1>{0u}).val()) : i_1_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_362);
	// cells $procmux$1446 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:41$add$406
	i_4_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_404 = (p_r2q5.curr.slice<61>().val() ? add_uu<55>(i_3_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_401, p_r1__5.curr.slice<40>().val().repeat<11>().concat(p_r1__5.curr).concat(value<3>{0u}).val()) : i_3_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_401);
	// cells $procmux$1425 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:43$add$427
	i_4_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_425 = (p_r2q5.curr.slice<68>().val() ? add_uu<55>(i_3_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_422, p_r1__5.curr.slice<40>().val().repeat<4>().concat(p_r1__5.curr).concat(value<10>{0u}).val()) : i_3_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_422);
	// cells $procmux$1173 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$782
	i_25_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_780 = (p_r2__8.curr.slice<48>().val() ? add_uu<56>(i_24_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_776, p_r2__8.curr.slice<51>().val().repeat<4>().concat(p_r2__8.curr.slice<51,24>()).concat(value<24>{0u}).val()) : i_24_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_776);
	// cells $procmux$1128 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$830
	i_12_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_828 = (p_hh.slice<11>().val() ? add_uu<30>(i_11_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_825, p_r2__8.curr.slice<51>().val().repeat<4>().concat(p_r2__8.curr.slice<51,37>()).concat(value<11>{0u}).val()) : i_11_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_825);
	// cells $procmux$1083 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$882
	i_12_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_880 = (p_h__9.curr.slice<11>().val() ? add_uu<44>(i_11_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_877, value<3>{0u}.concat(p_h2__9.curr).concat(value<11>{0u}).val()) : i_11_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_877);
	// \full_case: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:63.30-63.38|hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:63.26-63.51
	// cell $procmux$1032
	i_procmux_24_1032__Y = (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_63_24_reduce__or_24_958__Y ? value<8>{0u}.concat(i_procmux_24_1035__Y.slice<127,8>()).val() : i_3_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_956);
	// connection
	i_4_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_959 = i_procmux_24_1032__Y;
	// connection
	p_ea = p_a.slice<43,36>().val();
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:150$ternary$319 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:150$eq$318
	p_fb = (logic_not<1>(p_eb0) ? value<36>{0u,0u} : p_b.slice<35,0>().val());
	// connection
	p_ee11s = p_ee11.curr;
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:299$add$979 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:299$ternary$978
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_299_24_add_24_979__Y = add_ss<12>(p_be18.curr, (p_q1.slice<37>().val() ? value<12>{0x1u} : value<12>{0u}));
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:64.14-64.21
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:64$reduce_or$961
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_64_24_reduce__or_24_961__Y = reduce_or<1>(i_4_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_959.slice<7,4>().val());
	// cells $procmux$1668 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:31$add$100
	i_8_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_98 = (p_sig5.curr.slice<25>().val() ? add_uu<20>(i_7_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_95, value<3>{0u}.concat(p_sig5.curr.slice<27,18>()).concat(value<7>{0u}).val()) : i_7_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_95);
	// connection
	p_hi = p_fb.slice<35>().val();
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:241.24-241.39
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:241$add$907
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_241_24_add_24_907__Y = add_ss<10>(p_ee11s, value<10>{0x22u});
	// connection
	p_be19 = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_299_24_add_24_979__Y;
	// cells $procmux$1638 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$131
	i_8_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_129 = (p_sig5.curr.slice<25>().val() ? add_uu<31>(i_7_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_126, value<3>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<7>{0u}).val()) : i_7_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_126);
	// cells $procmux$1608 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$161
	i_8_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_159 = (p_sig5.curr.slice<15>().val() ? add_uu<31>(i_7_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_156, value<3>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<7>{0u}).val()) : i_7_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_156);
	// cells $procmux$1569 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$221
	i_11_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_219 = (p_w8.curr.slice<44>().val() ? add_uu<50>(i_10_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_216, value<3>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<10>{0u}).val()) : i_10_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_216);
	// cells $procmux$1533 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$257
	i_10_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_255 = (p_w8.curr.slice<31>().val() ? add_uu<49>(i_9_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_252, value<3>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<9>{0u}).val()) : i_9_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_252);
	// cells $procmux$1497 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$293
	i_10_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_291 = (p_w8.curr.slice<19>().val() ? add_uu<49>(i_9_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_288, value<3>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<9>{0u}).val()) : i_9_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_288);
	// cells $procmux$1479 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:27$add$355
	i_4_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_353 = (p_r1q2.curr.slice<65>().val() ? add_uu<44>(i_3_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_350, value<3>{0u}.concat(p_y2.curr).concat(value<3>{0u}).val()) : i_3_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_350);
	// cells $procmux$1464 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:29$add$370
	i_3_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_368 = (p_r1q2.curr.slice<59>().val() ? add_uu<43>(i_2_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_365, value<3>{0u}.concat(p_y2.curr).concat(value<2>{0u}).val()) : i_2_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_365);
	// cells $procmux$1443 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:41$add$409
	i_5_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_407 = (p_r2q5.curr.slice<62>().val() ? add_uu<55>(i_4_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_404, p_r1__5.curr.slice<40>().val().repeat<10>().concat(p_r1__5.curr).concat(value<4>{0u}).val()) : i_4_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_404);
	// cells $procmux$1422 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:43$add$430
	i_5_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_428 = (p_r2q5.curr.slice<69>().val() ? add_uu<55>(i_4_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_425, p_r1__5.curr.slice<40>().val().repeat<3>().concat(p_r1__5.curr).concat(value<11>{0u}).val()) : i_4_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_425);
	// cells $procmux$1170 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$786
	i_26_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_784 = (p_r2__8.curr.slice<49>().val() ? add_uu<56>(i_25_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_780, p_r2__8.curr.slice<51>().val().repeat<3>().concat(p_r2__8.curr.slice<51,24>()).concat(value<25>{0u}).val()) : i_25_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_780);
	// cells $procmux$1125 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$833
	i_13_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_831 = (p_hh.slice<12>().val() ? add_uu<30>(i_12_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_828, p_r2__8.curr.slice<51>().val().repeat<3>().concat(p_r2__8.curr.slice<51,37>()).concat(value<12>{0u}).val()) : i_12_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_828);
	// cells $procmux$1080 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$885
	i_13_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_883 = (p_h__9.curr.slice<12>().val() ? add_uu<44>(i_12_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_880, value<2>{0u}.concat(p_h2__9.curr).concat(value<12>{0u}).val()) : i_12_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_880);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:76.19-76.30
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:76$sub$31
	p_rsh = sub_uu<8>(value<8>{0x73u}, p_ea);
	// connection
	p_ma = value<1>{0x1u}.concat(p_a.slice<35,0>()).val();
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:152.18-152.53
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:152$ternary$320
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_152_24_ternary_24_320__Y = (p_hi ? value<2>{0x1u}.concat(p_fb).val() : value<1>{0x1u}.concat(p_fb).concat(value<1>{0u}).val());
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:242.27-242.41
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:242$sub$908
	p_slraw = sub_ss<10>(p_ee11s, value<10>{0x7u});
	// connection
	p_se = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_241_24_add_24_907__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:306.11-306.25
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:306$le$983
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_306_24_le_24_983__Y = le_ss<1>(p_be19, value<12>{0u});
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:222.20-222.36
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:222$add$893
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_222_24_add_24_893__Y = add_uu<58>(p_h3__10.curr.slice<43>().val().repeat<14>().concat(p_h3__10.curr).val(), p_h3__10.curr.slice<43>().val().repeat<12>().concat(p_h3__10.curr).concat(value<2>{0u}).val());
	// \full_case: 1
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:64.30-64.38|hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:64.26-64.51
	// cell $procmux$1029
	i_procmux_24_1029__Y = (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_64_24_reduce__or_24_961__Y ? value<4>{0u}.concat(i_procmux_24_1032__Y.slice<127,4>()).val() : i_4_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_959);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:252.7-252.14
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:252$ge$915
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_252_24_ge_24_915__Y = ge_ss<1>(p_se, value<32>{0u});
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.37-266.61
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266$not$928
	p_cy = not_u<92>(p_nlw13.curr.slice<89>().val().repeat<2>().concat(p_nlw13.curr).val());
	// connection
	p_cx = value<2>{0u}.concat(p_ew13.curr).val();
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.68-266.94
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266$not$929
	p_cz = not_u<92>(p_lnyw13.curr.slice<89>().val().repeat<2>().concat(p_lnyw13.curr).val());
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:305.11-305.27
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:305$ge$982
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_305_24_ge_24_982__Y = ge_ss<1>(p_be19, value<12>{0xffu});
	// connection
	i_5_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_962 = i_procmux_24_1029__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:74.20-74.32
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:74$ge$28
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_74_24_ge_24_28__Y = ge_uu<1>(p_ea, value<8>{0x86u});
	// cells $procmux$1665 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:31$add$103
	i_9_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_101 = (p_sig5.curr.slice<26>().val() ? add_uu<20>(i_8_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_98, value<2>{0u}.concat(p_sig5.curr.slice<27,18>()).concat(value<8>{0u}).val()) : i_8_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_98);
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:240$or$906 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:240$ge$905
	p_usehi = or_uu<1>(p_lz11.curr, ge_ss<1>(p_ee11s, value<10>{0x7u}));
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:223.21-223.39
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:223$add$895
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_223_24_add_24_895__Y = add_uu<58>(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_222_24_add_24_893__Y, i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_222_24_add_24_893__Y.slice<53,0>().concat(value<4>{0u}).val());
	// cells $procmux$1635 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$134
	i_9_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_132 = (p_sig5.curr.slice<26>().val() ? add_uu<31>(i_8_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_129, value<2>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<8>{0u}).val()) : i_8_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_129);
	// cells $procmux$1605 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$164
	i_9_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_162 = (p_sig5.curr.slice<16>().val() ? add_uu<31>(i_8_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_159, value<2>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<8>{0u}).val()) : i_8_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_159);
	// cells $procmux$1566 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$224
	i_12_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_222 = (p_w8.curr.slice<45>().val() ? add_uu<50>(i_11_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_219, value<2>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<11>{0u}).val()) : i_11_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_219);
	// cells $procmux$1530 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$260
	i_11_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_258 = (p_w8.curr.slice<32>().val() ? add_uu<49>(i_10_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_255, value<2>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<10>{0u}).val()) : i_10_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_255);
	// cells $procmux$1494 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$296
	i_11_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_294 = (p_w8.curr.slice<20>().val() ? add_uu<49>(i_10_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_291, value<2>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<10>{0u}).val()) : i_10_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_291);
	// cells $procmux$1476 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:27$add$358
	i_5_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_356 = (p_r1q2.curr.slice<66>().val() ? add_uu<44>(i_4_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_353, value<2>{0u}.concat(p_y2.curr).concat(value<4>{0u}).val()) : i_4_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_353);
	// cells $procmux$1461 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:29$add$373
	i_4_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_371 = (p_r1q2.curr.slice<60>().val() ? add_uu<43>(i_3_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_368, value<2>{0u}.concat(p_y2.curr).concat(value<3>{0u}).val()) : i_3_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_368);
	// cells $procmux$1440 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:41$add$412
	i_6_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_410 = (p_r2q5.curr.slice<63>().val() ? add_uu<55>(i_5_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_407, p_r1__5.curr.slice<40>().val().repeat<9>().concat(p_r1__5.curr).concat(value<5>{0u}).val()) : i_5_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_407);
	// cells $procmux$1419 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:43$add$433
	i_6_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_431 = (p_r2q5.curr.slice<70>().val() ? add_uu<55>(i_5_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_428, p_r1__5.curr.slice<40>().val().repeat<2>().concat(p_r1__5.curr).concat(value<12>{0u}).val()) : i_5_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_428);
	// cells $procmux$1167 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$790
	i_27_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_788 = (p_r2__8.curr.slice<50>().val() ? add_uu<56>(i_26_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_784, p_r2__8.curr.slice<51>().val().repeat<2>().concat(p_r2__8.curr.slice<51,24>()).concat(value<26>{0u}).val()) : i_26_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_784);
	// cells $procmux$1122 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:51$add$836
	i_14_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_834 = (p_hh.slice<13>().val() ? add_uu<30>(i_13_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_831, p_r2__8.curr.slice<51>().val().repeat<2>().concat(p_r2__8.curr.slice<51,37>()).concat(value<13>{0u}).val()) : i_13_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_831);
	// cells $procmux$1077 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:54$add$888
	i_14_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_886 = (p_h__9.curr.slice<13>().val() ? add_uu<44>(i_13_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_883, value<1>{0u}.concat(p_h2__9.curr).concat(value<13>{0u}).val()) : i_13_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_883);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:65.14-65.21
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:65$reduce_or$964
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_65_24_reduce__or_24_964__Y = reduce_or<1>(i_5_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_962.slice<3,2>().val());
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:92$ternary$56 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:92$sub$54 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:92$sub$55
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_92_24_ternary_24_56__Y = (p_sa3.curr ? sub_uu<57>(value<1>{0u}.concat(p_nlx3.curr).val(), value<2>{0u}.concat(p_x3.curr).val()) : sub_uu<57>(value<2>{0u}.concat(p_x3.curr).val(), value<1>{0u}.concat(p_nlx3.curr).val()));
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:224.20-224.40
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:224$add$897
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_224_24_add_24_897__Y = add_uu<58>(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_223_24_add_24_895__Y, i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_223_24_add_24_895__Y.slice<49,0>().concat(value<8>{0u}).val());
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:90.37-90.42
	// memory \nltab read port 0
	auto tmp_0 = memory_index(p_nabs2.curr, 0, 256);
	CXXRTL_ASSERT(tmp_0.valid && "out of bounds read");
	if(tmp_0.valid) {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_90_24_memrd_24_53_24__5c_nltab__DATA = memory_p_nltab[tmp_0.index];
	} else {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_90_24_memrd_24_53_24__5c_nltab__DATA = value<56> {};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:102.36-102.41
	// memory \t2tab read port 0
	auto tmp_1 = memory_index(p_v4.curr.slice<37,28>().val(), 0, 1024);
	CXXRTL_ASSERT(tmp_1.valid && "out of bounds read");
	if(tmp_1.valid) {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_102_24_memrd_24_63_24__5c_t2tab__DATA = memory_p_t2tab[tmp_1.index];
	} else {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_102_24_memrd_24_63_24__5c_t2tab__DATA = value<47> {};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:102.10-102.15
	// memory \t1tab read port 0
	auto tmp_2 = memory_index(p_v4.curr.slice<47,38>().val(), 0, 1024);
	CXXRTL_ASSERT(tmp_2.valid && "out of bounds read");
	if(tmp_2.valid) {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_102_24_memrd_24_62_24__5c_t1tab__DATA = memory_p_t1tab[tmp_2.index];
	} else {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_102_24_memrd_24_62_24__5c_t1tab__DATA = value<47> {};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:166.30-166.35
	// memory \nltab read port 1
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:163$ternary$331 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:163$neg$330
	auto tmp_3 = memory_index((p_ep1.curr.slice<9>().val() ? neg_u<10>(p_ep1.curr) : p_ep1.curr).slice<7,0>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_3.valid && "out of bounds read");
	if(tmp_3.valid) {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_166_24_memrd_24_334_24__5c_nltab__DATA = memory_p_nltab[tmp_3.index];
	} else {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_166_24_memrd_24_334_24__5c_nltab__DATA = value<56> {};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:166.10-166.14
	// memory \rom1 read port 0
	auto tmp_4 = memory_index(p_a1__1.curr, 0, 256);
	CXXRTL_ASSERT(tmp_4.valid && "out of bounds read");
	if(tmp_4.valid) {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_166_24_memrd_24_333_24__5c_rom1__DATA = memory_p_rom1[tmp_4.index];
	} else {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_166_24_memrd_24_333_24__5c_rom1__DATA = value<68> {};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:188.37-188.41
	// memory \rom2 read port 0
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:185.26-185.47
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:185$add$383
	auto tmp_5 = memory_index(add_ss<41>(p_r1__4.curr.slice<40>().val().repeat<30>().concat(p_r1__4.curr.slice<40,30>()).val(), value<11>{0x1u}).slice<9,1>().val(), 0, 512);
	CXXRTL_ASSERT(tmp_5.valid && "out of bounds read");
	if(tmp_5.valid) {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_188_24_memrd_24_385_24__5c_rom2__DATA = memory_p_rom2[tmp_5.index];
	} else {
		i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_188_24_memrd_24_385_24__5c_rom2__DATA = value<72> {};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:79.1-82.4
	// cell $procdff$1945
	if (posedge_p_clk) {
		p_big1.next = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_74_24_ge_24_28__Y;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:79.1-82.4
	// cell $procdff$1944
	if (posedge_p_clk) {
		p_sa1.next = p_a.slice<44>().val();
	}
	// cells $procdff$1943 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:80$ternary$40 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:80$logic_or$37 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:80$eq$36 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:80$ternary$39 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:80$ge$38 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:75$shl$30 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:75$sub$29 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:77$ternary$34 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:77$ge$32 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:77$shr$33
	if (posedge_p_clk) {
		p_x1.next = (logic_or<1>(logic_not<1>(p_ea), i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_74_24_ge_24_28__Y) ? value<55>{0u,0u} : (ge_uu<1>(p_ea, value<8>{0x73u}) ? shl_uu<55>(value<18>{0u}.concat(p_ma).val(), sub_uu<8>(p_ea, value<8>{0x73u})) : (ge_uu<1>(p_rsh, value<8>{0x37u}) ? value<55>{0u,0u} : shr_uu<55>(value<18>{0u}.concat(p_ma).val(), p_rsh))));
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:87.1-87.101
	// cell $procdff$1942
	if (posedge_p_clk) {
		p_big2.next = p_big1.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:87.1-87.101
	// cell $procdff$1941
	if (posedge_p_clk) {
		p_sa2.next = p_sa1.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:87.1-87.101
	// cell $procdff$1940
	if (posedge_p_clk) {
		p_x2.next = p_x1.curr;
	}
	// cells $procdff$1939 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:87$add$50 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:85$sub$48 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:85$add$46 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:85$add$45 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:85$add$43
	if (posedge_p_clk) {
		p_nabs2.next = add_uu<26>(sub_uu<26>(add_uu<26>(add_uu<26>(add_uu<26>(value<3>{0u}.concat(p_x1.curr.slice<54,42>()).concat(value<10>{0u}).val(), value<4>{0u}.concat(p_x1.curr.slice<54,42>()).concat(value<9>{0u}).val()), value<11>{0u}.concat(p_x1.curr.slice<54,42>()).concat(value<2>{0u}).val()), value<13>{0u}.concat(p_x1.curr.slice<54,42>()).val()), value<7>{0u}.concat(p_x1.curr.slice<54,42>()).concat(value<6>{0u}).val()), value<26>{0x8000u}).slice<23,16>().val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:90.1-90.106
	// cell $procdff$1938
	if (posedge_p_clk) {
		p_big3.next = p_big2.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:90.1-90.106
	// cell $procdff$1937
	if (posedge_p_clk) {
		p_sa3.next = p_sa2.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:90.1-90.106
	// cell $procdff$1936
	if (posedge_p_clk) {
		p_nabs3.next = p_nabs2.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:90.1-90.106
	// cell $procdff$1935
	if (posedge_p_clk) {
		p_x3.next = p_x2.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:90.1-90.106
	// cell $procdff$1934
	if (posedge_p_clk) {
		p_nlx3.next = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_90_24_memrd_24_53_24__5c_nltab__DATA;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:94.1-98.4
	// cell $procdff$1933
	if (posedge_p_clk) {
		p_big4.next = p_big3.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:94.1-98.4
	// cell $procdff$1932
	if (posedge_p_clk) {
		p_sa4.next = p_sa3.curr;
	}
	// cells $procdff$1931 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:96$ternary$60 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:96$neg$59
	if (posedge_p_clk) {
		p_n4.next = (p_sa3.curr ? neg_u<10>(value<2>{0u}.concat(p_nabs3.curr).val()) : value<2>{0u}.concat(p_nabs3.curr).val());
	}
	// cells $procdff$1930 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:95$not$58
	if (posedge_p_clk) {
		p_v4.next = not_u<1>(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_92_24_ternary_24_56__Y.slice<47>().val()).concat(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_92_24_ternary_24_56__Y.slice<46,0>()).val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:101.1-104.4
	// cell $procdff$1929
	if (posedge_p_clk) {
		p_big5.next = p_big4.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:101.1-104.4
	// cell $procdff$1928
	if (posedge_p_clk) {
		p_sa5.next = p_sa4.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:101.1-104.4
	// cell $procdff$1927
	if (posedge_p_clk) {
		p_n5.next = p_n4.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:101.1-104.4
	// cell $procdff$1926
	if (posedge_p_clk) {
		p_sig5.next = p_v4.curr.slice<27,0>().val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:101.1-104.4
	// cell $procdff$1925
	if (posedge_p_clk) {
		p_t2__5.next = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_102_24_memrd_24_63_24__5c_t2tab__DATA;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:101.1-104.4
	// cell $procdff$1924
	if (posedge_p_clk) {
		p_t1__5.next = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_102_24_memrd_24_62_24__5c_t1tab__DATA;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1923
	if (posedge_p_clk) {
		p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1922
	if (posedge_p_clk) {
		p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_y.next = value<10>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1921
	if (posedge_p_clk) {
		p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_x.next = value<21>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1920
	if (posedge_p_clk) {
		p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result.next = value<31>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1919
	if (posedge_p_clk) {
		p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1918
	if (posedge_p_clk) {
		p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_y.next = value<10>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1917
	if (posedge_p_clk) {
		p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_x.next = value<21>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1916
	if (posedge_p_clk) {
		p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result.next = value<31>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1915
	if (posedge_p_clk) {
		p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1914
	if (posedge_p_clk) {
		p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_y.next = value<10>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1913
	if (posedge_p_clk) {
		p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_x.next = value<10>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1912
	if (posedge_p_clk) {
		p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result.next = value<20>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1911
	if (posedge_p_clk) {
		p_big6.next = p_big5.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1910
	if (posedge_p_clk) {
		p_sa6.next = p_sa5.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1909
	if (posedge_p_clk) {
		p_n6.next = p_n5.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1908
	if (posedge_p_clk) {
		p_sig6.next = p_sig5.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1907
	if (posedge_p_clk) {
		p_t2__6.next = p_t2__5.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:107.1-112.4
	// cell $procdff$1906
	if (posedge_p_clk) {
		p_t1__6.next = p_t1__5.curr;
	}
	// cells $procdff$1905 $procmux$1602 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$167
	if (posedge_p_clk) {
		p_tsb6.next = (p_sig5.curr.slice<17>().val() ? add_uu<31>(i_9_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_162, value<1>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<9>{0u}).val()) : i_9_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result_5b_30_3a_0_5d__24_162);
	}
	// cells $procdff$1904 $procmux$1632 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:33$add$137
	if (posedge_p_clk) {
		p_tsa6.next = (p_sig5.curr.slice<27>().val() ? add_uu<31>(i_9_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_132, value<1>{0u}.concat(p_t2__5.curr.slice<46,26>()).concat(value<9>{0u}).val()) : i_9_5c_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result_5b_30_3a_0_5d__24_132);
	}
	// cells $procdff$1903 $procmux$1662 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:31$add$106
	if (posedge_p_clk) {
		p_sq6.next = (p_sig5.curr.slice<27>().val() ? add_uu<20>(i_9_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_101, value<1>{0u}.concat(p_sig5.curr.slice<27,18>()).concat(value<9>{0u}).val()) : i_9_5c_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result_5b_19_3a_0_5d__24_101).slice<19,5>().val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:116.1-120.4
	// cell $procdff$1902
	if (posedge_p_clk) {
		p_big7.next = p_big6.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:116.1-120.4
	// cell $procdff$1901
	if (posedge_p_clk) {
		p_sa7.next = p_sa6.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:116.1-120.4
	// cell $procdff$1900
	if (posedge_p_clk) {
		p_n7.next = p_n6.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:116.1-120.4
	// cell $procdff$1899
	if (posedge_p_clk) {
		p_t1__7.next = p_t1__6.curr;
	}
	// cells $procdff$1898 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:115$add$169
	if (posedge_p_clk) {
		p_ts7.next = add_uu<41>(p_tsa6.curr.concat(value<10>{0u}).val(), value<10>{0u}.concat(p_tsb6.curr).val()).slice<40,14>().val();
	}
	// cells $procdff$1897 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:117$add$172 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:117$add$171
	if (posedge_p_clk) {
		p_wp7.next = add_uu<48>(add_uu<48>(value<1>{0u}.concat(p_t2__6.curr).val(), value<12>{0u}.concat(p_sig6.curr).concat(value<8>{0u}).val()), value<33>{0u,0u}.concat(p_sq6.curr).val());
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:123.1-123.108
	// cell $procdff$1896
	if (posedge_p_clk) {
		p_big8.next = p_big7.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:123.1-123.108
	// cell $procdff$1895
	if (posedge_p_clk) {
		p_sa8.next = p_sa7.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:123.1-123.108
	// cell $procdff$1894
	if (posedge_p_clk) {
		p_n8.next = p_n7.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:123.1-123.108
	// cell $procdff$1893
	if (posedge_p_clk) {
		p_t1__8.next = p_t1__7.curr;
	}
	// cells $procdff$1892 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:123$add$175
	if (posedge_p_clk) {
		p_w8.next = add_uu<48>(p_wp7.curr, value<21>{0u}.concat(p_ts7.curr).val());
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1891
	if (posedge_p_clk) {
		p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1890
	if (posedge_p_clk) {
		p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_y.next = value<12>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1889
	if (posedge_p_clk) {
		p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_x.next = value<37>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1888
	if (posedge_p_clk) {
		p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result.next = value<49>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1887
	if (posedge_p_clk) {
		p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1886
	if (posedge_p_clk) {
		p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_y.next = value<12>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1885
	if (posedge_p_clk) {
		p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_x.next = value<37>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1884
	if (posedge_p_clk) {
		p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result.next = value<49>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1883
	if (posedge_p_clk) {
		p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1882
	if (posedge_p_clk) {
		p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_y.next = value<13>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1881
	if (posedge_p_clk) {
		p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_x.next = value<37>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1880
	if (posedge_p_clk) {
		p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result.next = value<50>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1879
	if (posedge_p_clk) {
		p_big9.next = p_big8.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1878
	if (posedge_p_clk) {
		p_sa9.next = p_sa8.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1877
	if (posedge_p_clk) {
		p_n9.next = p_n8.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:126.1-131.4
	// cell $procdff$1876
	if (posedge_p_clk) {
		p_t1__9.next = p_t1__8.curr;
	}
	// cells $procdff$1875 $procmux$1491 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$299
	if (posedge_p_clk) {
		p_pc9.next = (p_w8.curr.slice<21>().val() ? add_uu<49>(i_11_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_294, value<1>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<11>{0u}).val()) : i_11_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result_5b_48_3a_0_5d__24_294);
	}
	// cells $procdff$1874 $procmux$1527 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:37$add$263
	if (posedge_p_clk) {
		p_pb9.next = (p_w8.curr.slice<33>().val() ? add_uu<49>(i_11_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_258, value<1>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<11>{0u}).val()) : i_11_5c_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result_5b_48_3a_0_5d__24_258);
	}
	// cells $procdff$1873 $procmux$1563 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:35$add$227
	if (posedge_p_clk) {
		p_pa9.next = (p_w8.curr.slice<46>().val() ? add_uu<50>(i_12_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_222, value<1>{0u}.concat(p_t1__8.curr.slice<46,10>()).concat(value<12>{0u}).val()) : i_12_5c_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result_5b_49_3a_0_5d__24_222);
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:135.1-135.92
	// cell $procdff$1872
	if (posedge_p_clk) {
		p_big10.next = p_big9.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:135.1-135.92
	// cell $procdff$1871
	if (posedge_p_clk) {
		p_sa10.next = p_sa9.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:135.1-135.92
	// cell $procdff$1870
	if (posedge_p_clk) {
		p_n10.next = p_n9.curr;
	}
	// cells $procdff$1869 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:133$add$305 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:133$add$304 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:133$add$302
	if (posedge_p_clk) {
		p_em10.next = add_uu<84>(add_uu<84>(add_uu<84>(value<1>{0u}.concat(p_t1__9.curr).concat(value<36>{0u,0u}).val(), value<10>{0u}.concat(p_pa9.curr).concat(value<24>{0u}).val()), value<23>{0u}.concat(p_pb9.curr).concat(value<12>{0u}).val()), value<35>{0u,0u}.concat(p_pc9.curr).val()).slice<82,36>().val();
	}
	// cells $procdff$1868 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:141$and$313 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:141$not$312
	if (posedge_p_clk) {
		p_eover11.next = and_uu<1>(p_big10.curr, not_u<1>(p_sa10.curr));
	}
	// cells $procdff$1867 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:141$and$311
	if (posedge_p_clk) {
		p_ezero11.next = and_uu<1>(p_big10.curr, p_sa10.curr);
	}
	// cells $procdff$1866 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:140$ternary$310 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:140$sub$309
	if (posedge_p_clk) {
		p_ee11.next = (p_em10.curr.slice<46>().val() ? p_n10.curr : sub_uu<10>(p_n10.curr, value<10>{0x1u}));
	}
	// cells $procdff$1865 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:139$ternary$308
	if (posedge_p_clk) {
		p_me11.next = (p_em10.curr.slice<46>().val() ? p_em10.curr : p_em10.curr.slice<45,0>().concat(value<1>{0u}).val());
	}
	// cells $procdff$1864 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:160$and$329 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:160$eq$328 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:160$eq$327
	if (posedge_p_clk) {
		p_lz1.next = and_uu<1>(eq_uu<1>(p_eb0, value<8>{0x7fu}), logic_not<1>(p_b.slice<35,0>().val()));
	}
	// cells $procdff$1863 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:148$or$315 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:148$eq$314
	if (posedge_p_clk) {
		p_dom1.next = or_uu<1>(p_b.slice<44>().val(), logic_not<1>(p_eb0));
	}
	// cells $procdff$1862 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:158$sub$326 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:153$add$321
	if (posedge_p_clk) {
		p_a1__1.next = sub_uu<10>(value<1>{0u}.concat(add_uu<10>(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_152_24_ternary_24_320__Y.slice<37,28>().val(), value<10>{0x1u}).slice<9,1>()).val(), value<10>{0xc0u}).slice<7,0>().val();
	}
	// cells $procdff$1861 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:157$add$325 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:157$sub$324 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:149$ternary$317 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:149$eq$316
	if (posedge_p_clk) {
		p_ep1.next = add_uu<10>(sub_uu<10>(value<2>{0u}.concat((logic_not<1>(p_eb0) ? value<8>{0x1u} : p_eb0)).val(), value<10>{0x7fu}), value<9>{0u}.concat(p_hi).val());
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:155.1-161.4
	// cell $procdff$1860
	if (posedge_p_clk) {
		p_y1.next = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_152_24_ternary_24_320__Y;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:165.1-168.4
	// cell $procdff$1859
	if (posedge_p_clk) {
		p_lz2.next = p_lz1.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:165.1-168.4
	// cell $procdff$1858
	if (posedge_p_clk) {
		p_dom2.next = p_dom1.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:165.1-168.4
	// cell $procdff$1857
	if (posedge_p_clk) {
		p_epneg2.next = p_ep1.curr.slice<9>().val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:165.1-168.4
	// cell $procdff$1856
	if (posedge_p_clk) {
		p_y2.next = p_y1.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:165.1-168.4
	// cell $procdff$1855
	if (posedge_p_clk) {
		p_nll2.next = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_166_24_memrd_24_334_24__5c_nltab__DATA;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:165.1-168.4
	// cell $procdff$1854
	if (posedge_p_clk) {
		p_r1q2.next = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_166_24_memrd_24_333_24__5c_rom1__DATA;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1853
	if (posedge_p_clk) {
		p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1852
	if (posedge_p_clk) {
		p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_y.next = value<5>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1851
	if (posedge_p_clk) {
		p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_x.next = value<38>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1850
	if (posedge_p_clk) {
		p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result.next = value<43>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1849
	if (posedge_p_clk) {
		p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1848
	if (posedge_p_clk) {
		p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_y.next = value<6>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1847
	if (posedge_p_clk) {
		p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_x.next = value<38>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1846
	if (posedge_p_clk) {
		p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result.next = value<44>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1845
	if (posedge_p_clk) {
		p_lz3.next = p_lz2.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1844
	if (posedge_p_clk) {
		p_dom3.next = p_dom2.curr;
	}
	// cells $procdff$1843 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:175$ternary$378 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:175$neg$377
	if (posedge_p_clk) {
		p_nls3.next = (p_epneg2.curr ? neg_u<89>(value<1>{0u}.concat(p_nll2.curr).concat(value<32>{0u}).val()) : value<1>{0u}.concat(p_nll2.curr).concat(value<32>{0u}).val());
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:171.1-177.4
	// cell $procdff$1842
	if (posedge_p_clk) {
		p_l1__3.next = p_r1q2.curr.slice<56,0>().val();
	}
	// cells $procdff$1841 $procmux$1458 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:29$add$376
	if (posedge_p_clk) {
		p_pyb3.next = (p_r1q2.curr.slice<61>().val() ? add_uu<43>(i_4_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_371, value<1>{0u}.concat(p_y2.curr).concat(value<4>{0u}).val()) : i_4_5c_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result_5b_42_3a_0_5d__24_371);
	}
	// cells $procdff$1840 $procmux$1473 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:27$add$361
	if (posedge_p_clk) {
		p_pya3.next = (p_r1q2.curr.slice<67>().val() ? add_uu<44>(i_5_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_356, value<1>{0u}.concat(p_y2.curr).concat(value<5>{0u}).val()) : i_5_5c_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result_5b_43_3a_0_5d__24_356);
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:182.1-182.105
	// cell $procdff$1839
	if (posedge_p_clk) {
		p_lz4.next = p_lz3.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:182.1-182.105
	// cell $procdff$1838
	if (posedge_p_clk) {
		p_dom4.next = p_dom3.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:182.1-182.105
	// cell $procdff$1837
	if (posedge_p_clk) {
		p_nls4.next = p_nls3.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:182.1-182.105
	// cell $procdff$1836
	if (posedge_p_clk) {
		p_l1__4.next = p_l1__3.curr;
	}
	// cells $procdff$1835 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:179$add$380
	if (posedge_p_clk) {
		p_r1__4.next = add_uu<50>(value<1>{0u}.concat(p_pya3.curr).concat(value<5>{0u}).val(), value<7>{0u}.concat(p_pyb3.curr).val()).slice<40,0>().val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:188.1-188.120
	// cell $procdff$1834
	if (posedge_p_clk) {
		p_lz5.next = p_lz4.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:188.1-188.120
	// cell $procdff$1833
	if (posedge_p_clk) {
		p_dom5.next = p_dom4.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:188.1-188.120
	// cell $procdff$1832
	if (posedge_p_clk) {
		p_nls5.next = p_nls4.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:188.1-188.120
	// cell $procdff$1831
	if (posedge_p_clk) {
		p_l1__5.next = p_l1__4.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:188.1-188.120
	// cell $procdff$1830
	if (posedge_p_clk) {
		p_r1__5.next = p_r1__4.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:188.1-188.120
	// cell $procdff$1829
	if (posedge_p_clk) {
		p_r2q5.next = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_188_24_memrd_24_385_24__5c_rom2__DATA;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1828
	if (posedge_p_clk) {
		p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1827
	if (posedge_p_clk) {
		p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_y.next = value<14>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1826
	if (posedge_p_clk) {
		p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_x.next = value<55>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1825
	if (posedge_p_clk) {
		p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result.next = value<55>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1824
	if (posedge_p_clk) {
		p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1823
	if (posedge_p_clk) {
		p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_y.next = value<14>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1822
	if (posedge_p_clk) {
		p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_x.next = value<55>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1821
	if (posedge_p_clk) {
		p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result.next = value<55>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1820
	if (posedge_p_clk) {
		p_lz6.next = p_lz5.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1819
	if (posedge_p_clk) {
		p_dom6.next = p_dom5.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1818
	if (posedge_p_clk) {
		p_nls6.next = p_nls5.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1816
	if (posedge_p_clk) {
		p_l2__6.next = p_r2q5.curr.slice<57,0>().val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1815
	if (posedge_p_clk) {
		p_d2__6.next = p_r2q5.curr.slice<71,58>().val();
	}
	// cells $procdff$1813 $procmux$1416 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:44$sub$436
	if (posedge_p_clk) {
		p_pdb6.next = (p_r2q5.curr.slice<71>().val() ? sub_uu<55>(i_6_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_431, p_r1__5.curr.slice<40>().concat(p_r1__5.curr).concat(value<13>{0u}).val()) : i_6_5c_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result_5b_54_3a_0_5d__24_431);
	}
	// cells $procdff$1812 $procmux$1437 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:41$add$415
	if (posedge_p_clk) {
		p_pda6.next = (p_r2q5.curr.slice<64>().val() ? add_uu<55>(i_6_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_410, p_r1__5.curr.slice<40>().val().repeat<8>().concat(p_r1__5.curr).concat(value<6>{0u}).val()) : i_6_5c_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result_5b_54_3a_0_5d__24_410);
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:198.1-198.148
	// cell $procdff$1810
	if (posedge_p_clk) {
		p_dom7.next = p_dom6.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:198.1-198.148
	// cell $procdff$1809
	if (posedge_p_clk) {
		p_nls7.next = p_nls6.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:198.1-198.148
	// cell $procdff$1807
	if (posedge_p_clk) {
		p_l2__7.next = p_l2__6.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:198.1-198.148
	// cell $procdff$1806
	if (posedge_p_clk) {
		p_d2__7.next = p_d2__6.curr;
	}
	// cells $procdff$1804 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:198$add$438
	if (posedge_p_clk) {
		p_rd7.next = add_uu<55>(p_pda6.curr, p_pdb6.curr);
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:202.1-202.119
	// cell $procdff$1803
	if (posedge_p_clk) {
		p_lz8.next = p_lz7.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:202.1-202.119
	// cell $procdff$1801
	if (posedge_p_clk) {
		p_nls8.next = p_nls7.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:202.1-202.119
	// cell $procdff$1800
	if (posedge_p_clk) {
		p_l1__8.next = p_l1__7.curr;
	}
	// cells $procdff$1798 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:200$sub$440 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:200$sub$439
	if (posedge_p_clk) {
		p_r2__8.next = sub_uu<64>(sub_uu<64>(p_r1__7.curr.slice<40>().val().repeat<3>().concat(p_r1__7.curr).concat(value<20>{0u}).val(), p_d2__7.curr.slice<13>().val().repeat<3>().concat(p_d2__7.curr).concat(value<47>{0u,0u}).val()), p_rd7.curr.slice<54>().val().repeat<9>().concat(p_rd7.curr).val()).slice<51,0>().val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1797
	if (posedge_p_clk) {
		p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1795
	if (posedge_p_clk) {
		p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_x.next = value<30>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1794
	if (posedge_p_clk) {
		p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result.next = value<30>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1792
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_y.next = value<28>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1791
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_x.next = value<56>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1789
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1788
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_y.next = value<28>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1786
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result.next = value<56>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1785
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1783
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_x.next = value<56>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1782
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result.next = value<56>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1780
	if (posedge_p_clk) {
		p_dom9.next = p_dom8.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1779
	if (posedge_p_clk) {
		p_nls9.next = p_nls8.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1777
	if (posedge_p_clk) {
		p_l2__9.next = p_l2__8.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1776
	if (posedge_p_clk) {
		p_r2__9.next = p_r2__8.curr;
	}
	// cells $procdff$1774 $procmux$1119 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:52$sub$839
	if (posedge_p_clk) {
		p_h2__9.next = (p_hh.slice<14>().val() ? sub_uu<30>(i_14_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_834, p_r2__8.curr.slice<51>().concat(p_r2__8.curr.slice<51,37>()).concat(value<14>{0u}).val()) : i_14_5c_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result_5b_29_3a_0_5d__24_834);
	}
	// cells $procdff$1773 $procmux$1164 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$sub$794
	if (posedge_p_clk) {
		p_sqc9.next = (p_r2__8.curr.slice<51>().val() ? sub_uu<56>(i_27_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_788, p_r2__8.curr.slice<51>().concat(p_r2__8.curr.slice<51,24>()).concat(value<27>{0u}).val()) : i_27_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result_5b_55_3a_0_5d__24_788);
	}
	// cells $procdff$1771 $procmux$1389 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$494
	if (posedge_p_clk) {
		p_sqa9.next = (p_r2__8.curr.slice<32>().val() ? add_uu<56>(i_8_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_488, p_r2__8.curr.slice<51>().val().repeat<20>().concat(p_r2__8.curr.slice<51,24>()).concat(value<8>{0u}).val()) : i_8_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result_5b_55_3a_0_5d__24_488);
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	// cell $procdff$1770
	if (posedge_p_clk) {
		p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	// cell $procdff$1768
	if (posedge_p_clk) {
		p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_x.next = value<44>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	// cell $procdff$1767
	if (posedge_p_clk) {
		p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result.next = value<44>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	// cell $procdff$1765
	if (posedge_p_clk) {
		p_dom10.next = p_dom9.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	// cell $procdff$1764
	if (posedge_p_clk) {
		p_nls10.next = p_nls9.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	// cell $procdff$1763
	if (posedge_p_clk) {
		p_l1__10.next = p_l1__9.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	// cell $procdff$1762
	if (posedge_p_clk) {
		p_l2__10.next = p_l2__9.curr;
	}
	// cells $procdff$1760 $procmux$1074 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:55$sub$891
	if (posedge_p_clk) {
		p_h3__10.next = (p_h__9.curr.slice<14>().val() ? sub_uu<44>(i_14_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_886, p_h2__9.curr.concat(value<14>{0u}).val()) : i_14_5c_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result_5b_43_3a_0_5d__24_886);
	}
	// cells $procdff$1759 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:216$add$846 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:216$add$845
	if (posedge_p_clk) {
		p_sq10.next = add_uu<56>(add_uu<56>(p_sqa9.curr, p_sqb9.curr), p_sqc9.curr);
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:229.1-229.122
	// cell $procdff$1757
	if (posedge_p_clk) {
		p_dom11.next = p_dom10.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:229.1-229.122
	// cell $procdff$1756
	if (posedge_p_clk) {
		p_nls11.next = p_nls10.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:229.1-229.122
	// cell $procdff$1754
	if (posedge_p_clk) {
		p_sq11.next = p_sq10.curr;
	}
	// cells $procdff$1753 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:227$add$900 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:227$add$899
	if (posedge_p_clk) {
		p_lsum11.next = add_uu<84>(add_uu<84>(p_l1__10.curr.slice<56>().val().repeat<3>().concat(p_l1__10.curr).concat(value<24>{0u}).val(), p_l2__10.curr.slice<57>().val().repeat<10>().concat(p_l2__10.curr).concat(value<16>{0u}).val()), p_r2__10.curr.slice<51>().val().repeat<19>().concat(p_r2__10.curr).concat(value<13>{0u}).val());
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:232.1-235.4
	// cell $procdff$1751
	if (posedge_p_clk) {
		p_dom12.next = p_dom11.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:232.1-235.4
	// cell $procdff$1750
	if (posedge_p_clk) {
		p_nls12.next = p_nls11.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:244.1-255.4
	// cell $procdff$1748
	if (posedge_p_clk) {
		p_eover12.next = p_eover11.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:244.1-255.4
	// cell $procdff$1747
	if (posedge_p_clk) {
		p_ezero12.next = p_ezero11.curr;
	}
	// cells $procdff$1745 $procmux$1053 $procmux$1050 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:249$ternary$914 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:249$le$911 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:249$ternary$913 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:249$ge$912
	if (posedge_p_clk) {
		p_sl12.next = (p_ezero11.curr ? value<7>{0u} : (p_usehi ? (le_ss<1>(p_slraw, value<32>{0u}) ? value<7>{0u} : (ge_ss<1>(p_slraw, value<10>{0x7fu}) ? value<7>{0x7fu} : p_slraw.slice<6,0>().val())) : value<7>{0u}));
	}
	// cells $procdff$1744 $procmux$1062 $procmux$1059 $procmux$1056 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:253$ternary$919 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:253$le$916 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:253$neg$917
	if (posedge_p_clk) {
		p_eshr12.next = (p_ezero11.curr ? value<7>{0x7fu} : (p_usehi ? value<7>{0u} : (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_252_24_ge_24_915__Y ? value<7>{0u} : (le_ss<1>(p_se, value<10>{0x381u}) ? value<10>{0x7fu} : neg_u<10>(p_se)).slice<6,0>().val())));
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:244.1-255.4
	// cell $procdff$1742
	if (posedge_p_clk) {
		p_me12.next = p_me11.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:260.1-264.4
	// cell $procdff$1741
	if (posedge_p_clk) {
		p_eo13.next = p_eover12.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:260.1-264.4
	// cell $procdff$1739
	if (posedge_p_clk) {
		p_lz13.next = p_lz12.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:260.1-264.4
	// cell $procdff$1738
	if (posedge_p_clk) {
		p_dom13.next = p_dom12.curr;
	}
	// cells $procdff$1736 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:262$sshr$927
	if (posedge_p_clk) {
		p_lnyw13.next = sshr_su<90>(p_lny12.curr.slice<83>().val().repeat<6>().concat(p_lny12.curr).val(), p_sl12.curr);
	}
	// cells $procdff$1735 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:262$sshr$926
	if (posedge_p_clk) {
		p_nlw13.next = sshr_su<90>(p_nls12.curr.slice<88>().concat(p_nls12.curr).val(), p_sl12.curr);
	}
	// cells $procdff$1734 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:261$ternary$925 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:261$ternary$924 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:261$ne$921 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:261$shr$922 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:261$shl$923
	if (posedge_p_clk) {
		p_ew13.next = (p_ezero12.curr ? value<90>{0u,0u,0u} : (reduce_bool<1>(p_eshr12.curr) ? shr_uu<90>(value<43>{0u,0u}.concat(p_me12.curr).val(), p_eshr12.curr) : shl_uu<90>(value<43>{0u,0u}.concat(p_me12.curr).val(), p_eshl12.curr)));
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:268.1-271.4
	// cell $procdff$1733
	if (posedge_p_clk) {
		p_eo14.next = p_eo13.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:268.1-271.4
	// cell $procdff$1732
	if (posedge_p_clk) {
		p_ez14.next = p_ez13.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:268.1-271.4
	// cell $procdff$1731
	if (posedge_p_clk) {
		p_lz14.next = p_lz13.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:268.1-271.4
	// cell $procdff$1730
	if (posedge_p_clk) {
		p_dom14.next = p_dom13.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:268.1-271.4
	// cell $procdff$1729
	if (posedge_p_clk) {
		p_lsb14.next = p_lsb13.curr;
	}
	// cells $procdff$1728 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:269$or$937 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:269$and$936 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:269$or$935 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:269$and$934 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:269$and$933
	if (posedge_p_clk) {
		p_cc14.next = or_uu<92>(or_uu<92>(and_uu<92>(p_cx, p_cy), and_uu<92>(p_cx, p_cz)), and_uu<92>(p_cy, p_cz)).slice<90,0>().concat(value<1>{0u}).val();
	}
	// cells $procdff$1727 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:269$xor$932 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:269$xor$931
	if (posedge_p_clk) {
		p_cs14.next = xor_uu<92>(xor_uu<92>(p_cx, p_cy), p_cz);
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:274.1-274.134
	// cell $procdff$1726
	if (posedge_p_clk) {
		p_eo15.next = p_eo14.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:274.1-274.134
	// cell $procdff$1725
	if (posedge_p_clk) {
		p_ez15.next = p_ez14.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:274.1-274.134
	// cell $procdff$1724
	if (posedge_p_clk) {
		p_lz15.next = p_lz14.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:274.1-274.134
	// cell $procdff$1723
	if (posedge_p_clk) {
		p_dom15.next = p_dom14.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:274.1-274.134
	// cell $procdff$1722
	if (posedge_p_clk) {
		p_lsb15.next = p_lsb14.curr;
	}
	// cells $procdff$1721 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:274$add$941 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:274$add$940
	if (posedge_p_clk) {
		p_r15.next = add_uu<92>(add_uu<92>(p_cs14.curr, p_cc14.curr), value<92>{0x2u,0u,0u});
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:278.1-281.4
	// cell $procdff$1720
	if (posedge_p_clk) {
		p_eo16.next = p_eo15.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:278.1-281.4
	// cell $procdff$1719
	if (posedge_p_clk) {
		p_ez16.next = p_ez15.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:278.1-281.4
	// cell $procdff$1718
	if (posedge_p_clk) {
		p_lz16.next = p_lz15.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:278.1-281.4
	// cell $procdff$1717
	if (posedge_p_clk) {
		p_dom16.next = p_dom15.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:278.1-281.4
	// cell $procdff$1715
	if (posedge_p_clk) {
		p_neg16.next = p_r15.curr.slice<91>().val();
	}
	// cells $procdff$1714 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:279$ternary$944 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:276$neg$942
	if (posedge_p_clk) {
		p_mr16.next = (p_r15.curr.slice<91>().val() ? neg_u<92>(p_r15.curr).slice<89,0>().val() : p_r15.curr.slice<89,0>().val());
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	// cell $procdff$1712
	if (posedge_p_clk) {
		p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_v.next = value<90>{0u,0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	// cell $procdff$1711
	if (posedge_p_clk) {
		p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e__24_result.next = value<7>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	// cell $procdff$1709
	if (posedge_p_clk) {
		p_ez17.next = p_ez16.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	// cell $procdff$1708
	if (posedge_p_clk) {
		p_lz17.next = p_lz16.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	// cell $procdff$1706
	if (posedge_p_clk) {
		p_lsb17.next = p_lsb16.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	// cell $procdff$1705
	if (posedge_p_clk) {
		p_neg17.next = p_neg16.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	// cell $procdff$1703
	if (posedge_p_clk) {
		p_mr17.next = p_mr16.curr;
	}
	// cells $procdff$1702 $procmux$1026
	if (posedge_p_clk) {
		p_p17.next = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_60_24_reduce__or_24_949__Y.concat(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_61_24_reduce__or_24_952__Y).concat(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_62_24_reduce__or_24_955__Y).concat(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_63_24_reduce__or_24_958__Y).concat(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_64_24_reduce__or_24_961__Y).concat(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_65_24_reduce__or_24_964__Y).concat((i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_65_24_reduce__or_24_964__Y ? value<2>{0u}.concat(i_procmux_24_1029__Y.slice<127,2>()).val() : i_5_5c_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u_5b_127_3a_0_5d__24_962).slice<1>()).val();
	}
	// cells $procdff$1700 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:293$and$973
	if (posedge_p_clk) {
		p_un18.next = and_uu<1>(p_ez17.curr, p_lz17.curr);
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:290.1-294.4
	// cell $procdff$1699
	if (posedge_p_clk) {
		p_dom18.next = p_dom17.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:290.1-294.4
	// cell $procdff$1697
	if (posedge_p_clk) {
		p_zero18.next = p_zero17.curr;
	}
	// cells $procdff$1696 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:292$add$972 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:292$add$971
	if (posedge_p_clk) {
		p_be18.next = add_ss<12>(add_ss<12>(value<5>{0u}.concat(p_p17.curr).val(), p_lsb17.curr.slice<9>().val().repeat<2>().concat(p_lsb17.curr).val()), value<12>{0x7fu});
	}
	// cells $procdff$1694 $procmux$1000 $procmux$997 $procmux$994 $procmux$991
	if (posedge_p_clk) {
		p_underflow.next = (p_eo18.curr ? value<1>{0u} : (p_zero18.curr ? p_un18.curr : (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_305_24_ge_24_982__Y ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_306_24_le_24_983__Y ? value<1>{0x1u} : value<1>{0u}))));
	}
	// cells $procdff$1693 $procmux$1011 $procmux$1008 $procmux$1005
	if (posedge_p_clk) {
		p_overflow.next = (p_eo18.curr ? value<1>{0x1u} : (p_zero18.curr ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_305_24_ge_24_982__Y ? value<1>{0x1u} : value<1>{0u})));
	}
	// cells $procdff$1691 $procmux$1023 $procmux$1020 $procmux$1017 $procmux$1014 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:300$ternary$980
	if (posedge_p_clk) {
		p_result.next = (p_eo18.curr ? value<45>{0xffffffffu,0xfefu} : (p_zero18.curr ? value<45>{0u,0u} : (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_305_24_ge_24_982__Y ? p_neg18.curr.concat(value<44>{0xffffffffu,0xfefu}).val() : (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_306_24_le_24_983__Y ? value<45>{0u,0u} : p_neg18.curr.concat(i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_299_24_add_24_979__Y.slice<7,0>()).concat((p_q1.slice<37>().val() ? p_q1.slice<36,1>().val() : p_q1.slice<35,0>().val())).val()))));
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1817
	if (posedge_p_clk) {
		p_l1__6.next = p_l1__5.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:192.1-195.4
	// cell $procdff$1814
	if (posedge_p_clk) {
		p_r1__6.next = p_r1__5.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:198.1-198.148
	// cell $procdff$1811
	if (posedge_p_clk) {
		p_lz7.next = p_lz6.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:198.1-198.148
	// cell $procdff$1808
	if (posedge_p_clk) {
		p_l1__7.next = p_l1__6.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:198.1-198.148
	// cell $procdff$1805
	if (posedge_p_clk) {
		p_r1__7.next = p_r1__6.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:202.1-202.119
	// cell $procdff$1802
	if (posedge_p_clk) {
		p_dom8.next = p_dom7.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:202.1-202.119
	// cell $procdff$1799
	if (posedge_p_clk) {
		p_l2__8.next = p_l2__7.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1796
	if (posedge_p_clk) {
		p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_y.next = value<15>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1793
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_i.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1790
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result.next = value<56>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1787
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_x.next = value<56>{0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1784
	if (posedge_p_clk) {
		p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_y.next = value<28>{0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1781
	if (posedge_p_clk) {
		p_lz9.next = p_lz8.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1778
	if (posedge_p_clk) {
		p_l1__9.next = p_l1__8.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:208.1-212.4
	// cell $procdff$1775
	if (posedge_p_clk) {
		p_h__9.next = p_r2__8.curr.slice<51,37>().val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:301.1-308.4
	// cell $procdff$1692
	if (posedge_p_clk) {
		p_gate0.next = p_dom18.curr;
	}
	// cells $procdff$1695 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:291$shl$970 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:291$sub$969
	if (posedge_p_clk) {
		p_nrm18.next = shl_uu<90>(p_mr17.curr, sub_uu<7>(value<7>{0x59u}, p_p17.curr));
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:290.1-294.4
	// cell $procdff$1698
	if (posedge_p_clk) {
		p_neg18.next = p_neg17.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:290.1-294.4
	// cell $procdff$1701
	if (posedge_p_clk) {
		p_eo18.next = p_eo17.curr;
	}
	// cells $procdff$1704 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:285$eq$967
	if (posedge_p_clk) {
		p_zero17.next = logic_not<1>(p_mr16.curr);
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	// cell $procdff$1707
	if (posedge_p_clk) {
		p_dom17.next = p_dom16.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	// cell $procdff$1710
	if (posedge_p_clk) {
		p_eo17.next = p_eo16.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:284.1-287.4
	// cell $procdff$1713
	if (posedge_p_clk) {
		p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u.next = value<128>{0u,0u,0u,0u};
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:278.1-281.4
	// cell $procdff$1716
	if (posedge_p_clk) {
		p_lsb16.next = p_lsb15.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:260.1-264.4
	// cell $procdff$1737
	if (posedge_p_clk) {
		p_lsb13.next = p_lsb12.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:260.1-264.4
	// cell $procdff$1740
	if (posedge_p_clk) {
		p_ez13.next = p_ezero12.curr;
	}
	// cells $procdff$1743 $procmux$1071 $procmux$1068 $procmux$1065
	if (posedge_p_clk) {
		p_eshl12.next = (p_ezero11.curr ? value<6>{0u} : (p_usehi ? value<6>{0x29u} : (i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_252_24_ge_24_915__Y ? i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_241_24_add_24_907__Y.slice<5,0>().val() : value<6>{0u})));
	}
	// cells $procdff$1746 $procmux$1047 $procmux$1044 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:248$sub$910
	if (posedge_p_clk) {
		p_lsb12.next = (p_ezero11.curr ? value<10>{0x3b0u} : (p_usehi ? sub_ss<10>(p_ee11s, value<10>{0x57u}) : value<10>{0x3b0u}));
	}
	// cells $procdff$1749 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:233$add$904 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:233$sub$903
	if (posedge_p_clk) {
		p_lny12.next = add_uu<84>(sub_uu<84>(p_lsum11.curr, value<35>{0u,0u}.concat(p_sq11.curr.slice<55,7>()).val()), p_c3__11.curr.slice<31>().val().repeat<52>().concat(p_c3__11.curr).val());
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:232.1-235.4
	// cell $procdff$1752
	if (posedge_p_clk) {
		p_lz12.next = p_lz11.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:229.1-229.122
	// cell $procdff$1755
	if (posedge_p_clk) {
		p_c3__11.next = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_224_24_add_24_897__Y.slice<57,26>().val();
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:229.1-229.122
	// cell $procdff$1758
	if (posedge_p_clk) {
		p_lz11.next = p_lz10.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	// cell $procdff$1761
	if (posedge_p_clk) {
		p_r2__10.next = p_r2__9.curr;
	}
	// cells $procdff$1772 $procmux$1278 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:48$add$642
	if (posedge_p_clk) {
		p_sqb9.next = (p_r2__8.curr.slice<41>().val() ? add_uu<56>(i_17_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_636, p_r2__8.curr.slice<51>().val().repeat<11>().concat(p_r2__8.curr.slice<51,24>()).concat(value<17>{0u}).val()) : i_17_5c_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result_5b_55_3a_0_5d__24_636);
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	// cell $procdff$1766
	if (posedge_p_clk) {
		p_lz10.next = p_lz9.curr;
	}
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:215.1-219.4
	// cell $procdff$1769
	if (posedge_p_clk) {
		p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_y.next = value<15>{0u};
	}
	return converged;
}

void p_eml45__cell::debug_eval() {
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:224.20-224.40
	value<58> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_224_24_add_24_897__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:223.21-223.39
	value<58> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_223_24_add_24_895__Y;
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:222.20-222.36
	value<58> i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_222_24_add_24_893__Y;
	// connection
	p_hh = p_r2__8.curr.slice<51,37>().val();
	// connection
	p_q = p_nrm18.curr.slice<89,53>().val();
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297$and$976 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297$or$975 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297$reduce_or$974
	p_rup = and_uu<1>(p_nrm18.curr.slice<52>().val(), or_uu<1>(reduce_or<1>(p_nrm18.curr.slice<51,0>().val()), p_q.slice<0>().val()));
	// connection
	p_eb0 = p_b.slice<43,36>().val();
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:298$add$977 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297$and$976 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297$or$975 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297$reduce_or$974
	p_q1 = add_uu<38>(value<1>{0u}.concat(p_q).val(), value<37>{0u,0u}.concat(p_rup).val());
	// connection
	p_ea = p_a.slice<43,36>().val();
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:150$ternary$319 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:150$eq$318
	p_fb = (logic_not<1>(p_eb0) ? value<36>{0u,0u} : p_b.slice<35,0>().val());
	// connection
	p_hi = p_fb.slice<35>().val();
	// connection
	p_be19 = add_ss<12>(p_be18.curr, (p_q1.slice<37>().val() ? value<12>{0x1u} : value<12>{0u}));
	// connection
	p_h3x = p_h3__10.curr.slice<43>().val().repeat<14>().concat(p_h3__10.curr).val();
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:76.19-76.30
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:76$sub$31
	p_rsh = sub_uu<8>(value<8>{0x73u}, p_ea);
	// connection
	p_ma = value<1>{0x1u}.concat(p_a.slice<35,0>()).val();
	// connection
	p_xh = p_x1.curr.slice<54,42>().val();
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:242.27-242.41
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:242$sub$908
	p_slraw = sub_ss<10>(p_ee11.curr, value<10>{0x7u});
	// connection
	p_se = add_ss<10>(p_ee11.curr, value<10>{0x22u});
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:222.20-222.36
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:222$add$893
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_222_24_add_24_893__Y = add_uu<58>(p_h3x, p_h3__10.curr.slice<43>().val().repeat<12>().concat(p_h3__10.curr).concat(value<2>{0u}).val());
	// connection
	p_yq = (p_hi ? value<2>{0x1u}.concat(p_fb).val() : value<1>{0x1u}.concat(p_fb).concat(value<1>{0u}).val());
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.37-266.61
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266$not$928
	p_cy = not_u<92>(p_nlw13.curr.slice<89>().val().repeat<2>().concat(p_nlw13.curr).val());
	// connection
	p_cx = value<2>{0u}.concat(p_ew13.curr).val();
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.68-266.94
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266$not$929
	p_cz = not_u<92>(p_lnyw13.curr.slice<89>().val().repeat<2>().concat(p_lnyw13.curr).val());
	// connection
	p_h3x5 = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_222_24_add_24_893__Y;
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:240$or$906 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:240$ge$905
	p_usehi = or_uu<1>(p_lz11.curr, ge_ss<1>(p_ee11.curr, value<10>{0x7u}));
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:223.21-223.39
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:223$add$895
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_223_24_add_24_895__Y = add_uu<58>(p_h3x5, i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_222_24_add_24_893__Y.slice<53,0>().concat(value<4>{0u}).val());
	// connection
	p_abig = ge_uu<1>(p_ea, value<8>{0x86u});
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:77$ternary$34 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:77$ge$32 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:77$shr$33
	p_xr = (ge_uu<1>(p_rsh, value<8>{0x37u}) ? value<55>{0u,0u} : shr_uu<55>(value<18>{0u}.concat(p_ma).val(), p_rsh));
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:75$shl$30 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:75$sub$29
	p_xl = shl_uu<55>(value<18>{0u}.concat(p_ma).val(), sub_uu<8>(p_ea, value<8>{0x73u}));
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:85$sub$48 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:85$add$46 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:85$add$45 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:85$add$43
	p_tq = sub_uu<26>(add_uu<26>(add_uu<26>(add_uu<26>(value<3>{0u}.concat(p_x1.curr.slice<54,42>()).concat(value<10>{0u}).val(), value<4>{0u}.concat(p_x1.curr.slice<54,42>()).concat(value<9>{0u}).val()), value<11>{0u}.concat(p_x1.curr.slice<54,42>()).concat(value<2>{0u}).val()), value<13>{0u}.concat(p_xh).val()), value<7>{0u}.concat(p_x1.curr.slice<54,42>()).concat(value<6>{0u}).val());
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:149$ternary$317 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:149$eq$316
	p_eb = (logic_not<1>(p_eb0) ? value<8>{0x1u} : p_eb0);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:185.26-185.47
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:185$add$383
	p_ix2 = add_ss<41>(p_r1__4.curr.slice<40>().val().repeat<30>().concat(p_r1__4.curr.slice<40,30>()).val(), value<11>{0x1u}).slice<10,0>().val();
	// connection
	p_h3x55 = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_223_24_add_24_895__Y;
	// connection
	p_rr = (p_sa3.curr ? sub_uu<57>(value<1>{0u}.concat(p_nlx3.curr).val(), value<2>{0u}.concat(p_x3.curr).val()) : sub_uu<57>(value<2>{0u}.concat(p_x3.curr).val(), value<1>{0u}.concat(p_nlx3.curr).val()));
	// connection
	p_sb = p_b.slice<44>().val();
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:153.21-153.40
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:153$add$321
	p_idx1 = value<1>{0u}.concat(add_uu<10>(p_yq.slice<37,28>().val(), value<10>{0x1u}).slice<9,1>()).val();
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:163$ternary$331 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:163$neg$330
	p_epabs = (p_ep1.curr.slice<9>().val() ? neg_u<10>(p_ep1.curr) : p_ep1.curr);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:185.26-185.47
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:185$add$383
	p_idx2 = p_ix2.slice<9,1>().val();
	// connection
	p_lnyx = p_lny12.curr.slice<83>().val().repeat<6>().concat(p_lny12.curr).val();
	// connection
	p_nlsx = p_nls12.curr.slice<88>().concat(p_nls12.curr).val();
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:276.20-276.24
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:276$neg$942
	p_rneg = neg_u<92>(p_r15.curr);
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:224.20-224.40
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:224$add$897
	i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_224_24_add_24_897__Y = add_uu<58>(p_h3x55, i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_223_24_add_24_895__Y.slice<49,0>().concat(value<8>{0u}).val());
	// connection
	p_h3xk = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_224_24_add_24_897__Y;
	// connection
	p_rt = p_r2__8.curr.slice<51,24>().val();
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:300.20-300.48
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:300$ternary$980
	p_frac = (p_q1.slice<37>().val() ? p_q1.slice<36,1>().val() : p_q1.slice<35,0>().val());
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:227$add$900 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:227$add$899
	p_lsum = add_uu<84>(add_uu<84>(p_l1__10.curr.slice<56>().val().repeat<3>().concat(p_l1__10.curr).concat(value<24>{0u}).val(), p_l2__10.curr.slice<57>().val().repeat<10>().concat(p_l2__10.curr).concat(value<16>{0u}).val()), p_r2__10.curr.slice<51>().val().repeat<19>().concat(p_r2__10.curr).concat(value<13>{0u}).val());
	// connection
	p_c3w = i_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_224_24_add_24_897__Y.slice<57,26>().val();
	// connection
	p_rtx = p_rt.slice<27>().val().repeat<28>().concat(p_rt).val();
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:200$sub$440 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:200$sub$439
	p_r2w = sub_uu<64>(sub_uu<64>(p_r1__7.curr.slice<40>().val().repeat<3>().concat(p_r1__7.curr).concat(value<20>{0u}).val(), p_d2__7.curr.slice<13>().val().repeat<3>().concat(p_d2__7.curr).concat(value<47>{0u,0u}).val()), p_rd7.curr.slice<54>().val().repeat<9>().concat(p_rd7.curr).val());
	// connection
	p_r1x = p_r1__5.curr.slice<40>().val().repeat<14>().concat(p_r1__5.curr).val();
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:179.19-179.53
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:179$add$380
	p_ycp = add_uu<50>(value<1>{0u}.concat(p_pya3.curr).concat(value<5>{0u}).val(), value<7>{0u}.concat(p_pyb3.curr).val());
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:148$or$315 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:148$eq$314
	p_bdom = or_uu<1>(p_sb, logic_not<1>(p_eb0));
	// cells $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:133$add$305 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:133$add$304 $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:133$add$302
	p_esum = add_uu<84>(add_uu<84>(add_uu<84>(value<1>{0u}.concat(p_t1__9.curr).concat(value<36>{0u,0u}).val(), value<10>{0u}.concat(p_pa9.curr).concat(value<24>{0u}).val()), value<23>{0u}.concat(p_pb9.curr).concat(value<12>{0u}).val()), value<35>{0u,0u}.concat(p_pc9.curr).val());
	// \src: hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:115.20-115.57
	// cell $hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:115$add$169
	p_tsum = add_uu<41>(p_tsa6.curr.concat(value<10>{0u}).val(), value<10>{0u}.concat(p_tsb6.curr).val());
	// connection
	p_sa = p_a.slice<44>().val();
}

CXXRTL_EXTREMELY_COLD
void p_eml45__cell::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "eml45_cell", metadata_map({
			{ "top", UINT64_C(1) },
			{ "src", "hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:8.1-309.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		items->add(path, "msb90$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:285$27.u", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:57.51-57.52\000", p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_u, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "msb90$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:285$27.v", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:57.36-57.37\000", p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e_v, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "msb90$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:285$27.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:57.21-57.21\000", p_msb90_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_285_24_27_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "h2xh$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:217$26.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:53.67-53.68\000", p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "h2xh$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:217$26.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:53.56-53.57\000", p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "h2xh$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:217$26.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:53.40-53.41\000", p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "h2xh$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:217$26.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:53.21-53.21\000", p_h2xh_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_217_24_26_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq15$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:210$25.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:50.67-50.68\000", p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq15$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:210$25.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:50.56-50.57\000", p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq15$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:210$25.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:50.40-50.41\000", p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq15$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:210$25.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:50.22-50.22\000", p_ssq15_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_210_24_25_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$24.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.89-45.90\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$24.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.56-45.57\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$24.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.40-45.41\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$24.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.25-45.25\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_24_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$23.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.89-45.90\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$23.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.56-45.57\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$23.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.40-45.41\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$23.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.25-45.25\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_23_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$22.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.89-45.90\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$22.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.56-45.57\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$22.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.40-45.41\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ssq_part$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:209$22.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:45.25-45.25\000", p_ssq__part_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_209_24_22_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "smul_hi$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:193$21.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:42.67-42.68\000", p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "smul_hi$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:193$21.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:42.56-42.57\000", p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "smul_hi$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:193$21.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:42.40-42.41\000", p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "smul_hi$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:193$21.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:42.24-42.24\000", p_smul__hi_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_21_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "smul_lo$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:193$20.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:40.67-40.68\000", p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "smul_lo$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:193$20.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:40.56-40.57\000", p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "smul_lo$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:193$20.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:40.40-40.41\000", p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "smul_lo$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:193$20.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:40.24-40.24\000", p_smul__lo_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_193_24_20_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul38x5$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:173$19.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:28.67-28.68\000", p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul38x5$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:173$19.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:28.56-28.57\000", p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul38x5$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:173$19.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:28.40-28.41\000", p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul38x5$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:173$19.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:28.24-28.24\000", p_mul38x5_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_173_24_19_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul38x6$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:172$18.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:26.67-26.68\000", p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul38x6$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:172$18.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:26.56-26.57\000", p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul38x6$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:172$18.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:26.40-26.41\000", p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul38x6$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:172$18.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:26.24-26.24\000", p_mul38x6_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_172_24_18_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x12$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:129$17.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.67-36.68\000", p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x12$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:129$17.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.56-36.57\000", p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x12$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:129$17.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.40-36.41\000", p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x12$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:129$17.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.25-36.25\000", p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_129_24_17_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x12$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:128$16.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.67-36.68\000", p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x12$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:128$16.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.56-36.57\000", p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x12$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:128$16.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.40-36.41\000", p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x12$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:128$16.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:36.25-36.25\000", p_mul37x12_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_128_24_16_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x13$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:127$15.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:34.67-34.68\000", p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x13$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:127$15.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:34.56-34.57\000", p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x13$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:127$15.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:34.40-34.41\000", p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul37x13$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:127$15.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:34.25-34.25\000", p_mul37x13_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_127_24_15_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul21x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:110$14.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.67-32.68\000", p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul21x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:110$14.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.56-32.57\000", p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul21x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:110$14.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.40-32.41\000", p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul21x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:110$14.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.25-32.25\000", p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_110_24_14_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul21x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:109$13.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.67-32.68\000", p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul21x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:109$13.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.56-32.57\000", p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul21x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:109$13.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.40-32.41\000", p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul21x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:109$13.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:32.25-32.25\000", p_mul21x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_109_24_13_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul10x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:108$12.i", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:30.67-30.68\000", p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul10x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:108$12.y", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:30.56-30.57\000", p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_y, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul10x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:108$12.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:30.40-30.41\000", p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mul10x10$func$hardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:108$12.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:30.25-30.25\000", p_mul10x10_24_func_24_hardware_2f_eml__fpga_2f_champion__v2__trapfree45_2f_trapfree45__cell_2e_v_3a_108_24_12_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "frac", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:300.13-300.17\000", debug_eval_outline, p_frac);
		items->add(path, "be19", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:299.20-299.24\000", debug_eval_outline, p_be19);
		items->add(path, "q1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:298.13-298.15\000", debug_eval_outline, p_q1);
		items->add(path, "rup", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:297.13-297.16\000", debug_eval_outline, p_rup);
		items->add(path, "q", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:296.13-296.14\000", debug_eval_outline, p_q);
		items->add(path, "eo18", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.75-289.79\000", p_eo18, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "un18", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.69-289.73\000", p_un18, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom18", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.62-289.67\000", p_dom18, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "neg18", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.55-289.60\000", p_neg18, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "zero18", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.47-289.53\000", p_zero18, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "be18", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.37-289.41\000", p_be18, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nrm18", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:289.12-289.17\000", p_nrm18, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "eo17", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.92-283.96\000", p_eo17, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ez17", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.86-283.90\000", p_ez17, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lz17", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.80-283.84\000", p_lz17, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom17", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.73-283.78\000", p_dom17, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lsb17", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.62-283.67\000", p_lsb17, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "neg17", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.45-283.50\000", p_neg17, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "zero17", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.37-283.43\000", p_zero17, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mr17", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.27-283.31\000", p_mr17, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "p17", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:283.11-283.14\000", p_p17, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "eo16", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.69-277.73\000", p_eo16, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ez16", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.63-277.67\000", p_ez16, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lz16", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.57-277.61\000", p_lz16, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom16", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.50-277.55\000", p_dom16, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lsb16", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.39-277.44\000", p_lsb16, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "neg16", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.22-277.27\000", p_neg16, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mr16", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:277.12-277.16\000", p_mr16, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rneg", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:276.13-276.17\000", debug_eval_outline, p_rneg);
		items->add(path, "eo15", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.57-273.61\000", p_eo15, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ez15", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.51-273.55\000", p_ez15, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lz15", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.45-273.49\000", p_lz15, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom15", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.38-273.43\000", p_dom15, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lsb15", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.27-273.32\000", p_lsb15, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r15", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:273.12-273.15\000", p_r15, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "eo14", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.64-267.68\000", p_eo14, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ez14", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.58-267.62\000", p_ez14, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lz14", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.52-267.56\000", p_lz14, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom14", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.45-267.50\000", p_dom14, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lsb14", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.34-267.39\000", p_lsb14, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "cc14", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.18-267.22\000", p_cc14, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "cs14", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:267.12-267.16\000", p_cs14, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "cz", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.63-266.65\000", debug_eval_outline, p_cz);
		items->add(path, "cy", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.32-266.34\000", debug_eval_outline, p_cy);
		items->add(path, "cx", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:266.13-266.15\000", debug_eval_outline, p_cx);
		items->add(path, "eo13", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.73-259.77\000", p_eo13, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ez13", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.67-259.71\000", p_ez13, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lz13", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.61-259.65\000", p_lz13, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom13", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.54-259.59\000", p_dom13, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lsb13", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.43-259.48\000", p_lsb13, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lnyw13", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.25-259.31\000", p_lnyw13, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nlw13", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.18-259.23\000", p_nlw13, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ew13", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:259.12-259.16\000", p_ew13, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lnyx", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:258.20-258.24\000", debug_eval_outline, p_lnyx);
		items->add(path, "nlsx", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:257.20-257.24\000", debug_eval_outline, p_nlsx);
		items->add(path, "eover12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.100-243.107\000", p_eover12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ezero12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.91-243.98\000", p_ezero12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lsb12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.80-243.85\000", p_lsb12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sl12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.64-243.68\000", p_sl12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "eshr12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.46-243.52\000", p_eshr12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "eshl12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.28-243.34\000", p_eshl12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "me12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:243.12-243.16\000", p_me12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slraw", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:242.19-242.24\000", debug_eval_outline, p_slraw);
		items->add(path, "se", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:241.19-241.21\000", debug_eval_outline, p_se);
		items->add(path, "usehi", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:240.13-240.18\000", debug_eval_outline, p_usehi);
		items->add(path, "ee11s", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:239.19-239.24\000", debug_alias(), p_ee11);
		items->add(path, "lz12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:231.48-231.52\000", p_lz12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:231.41-231.46\000", p_dom12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nls12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:231.30-231.35\000", p_nls12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lny12", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:231.12-231.17\000", p_lny12, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lz11", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.84-228.88\000", p_lz11, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom11", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.77-228.82\000", p_dom11, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nls11", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.66-228.71\000", p_nls11, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c3_11", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.48-228.53\000", p_c3__11, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sq11", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.31-228.35\000", p_sq11, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lsum11", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:228.12-228.18\000", p_lsum11, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lsum", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:227.13-227.17\000", debug_eval_outline, p_lsum);
		items->add(path, "c3w", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:226.20-226.23\000", debug_eval_outline, p_c3w);
		items->add(path, "h3xks", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:225.20-225.25\000", debug_eval_outline, p_h3xk);
		items->add(path, "h3xk", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:224.13-224.17\000", debug_eval_outline, p_h3xk);
		items->add(path, "h3x55", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:223.13-223.18\000", debug_eval_outline, p_h3x55);
		items->add(path, "h3x5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:222.13-222.17\000", debug_eval_outline, p_h3x5);
		items->add(path, "h3x", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:221.13-221.16\000", debug_eval_outline, p_h3x);
		items->add(path, "lz10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.119-214.123\000", p_lz10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.112-214.117\000", p_dom10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nls10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.101-214.106\000", p_nls10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l1_10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.83-214.88\000", p_l1__10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l2_10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.65-214.70\000", p_l2__10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r2_10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.47-214.52\000", p_r2__10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "h3_10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.29-214.34\000", p_h3__10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sq10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:214.12-214.16\000", p_sq10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lz9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.141-207.144\000", p_lz9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.135-207.139\000", p_dom9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nls9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.125-207.129\000", p_nls9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l1_9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.108-207.112\000", p_l1__9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l2_9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.91-207.95\000", p_l2__9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r2_9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.74-207.78\000", p_r2__9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "h_9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.58-207.61\000", p_h__9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "h2_9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.41-207.45\000", p_h2__9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sqc9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.24-207.28\000", p_sqc9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sqb9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.18-207.22\000", p_sqb9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sqa9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:207.12-207.16\000", p_sqa9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "hh", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:206.13-206.15\000", debug_eval_outline, p_hh);
		items->add(path, "rtx", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:205.13-205.16\000", debug_eval_outline, p_rtx);
		items->add(path, "rt", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:204.13-204.15\000", debug_eval_outline, p_rt);
		items->add(path, "lz8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.79-201.82\000", p_lz8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.73-201.77\000", p_dom8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nls8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.63-201.67\000", p_nls8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l1_8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.46-201.50\000", p_l1__8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l2_8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.29-201.33\000", p_l2__8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r2_8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:201.12-201.16\000", p_r2__8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r2w", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:200.13-200.16\000", debug_eval_outline, p_r2w);
		items->add(path, "lz7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.112-197.115\000", p_lz7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.106-197.110\000", p_dom7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nls7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.96-197.100\000", p_nls7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l1_7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.79-197.83\000", p_l1__7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l2_7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.62-197.66\000", p_l2__7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "d2_7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.45-197.49\000", p_d2__7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r1_7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.28-197.32\000", p_r1__7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rd7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:197.12-197.15\000", p_rd7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lz6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.119-191.122\000", p_lz6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.113-191.117\000", p_dom6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nls6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.103-191.107\000", p_nls6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l1_6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.86-191.90\000", p_l1__6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l2_6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.69-191.73\000", p_l2__6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "d2_6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.52-191.56\000", p_d2__6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r1_6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.35-191.39\000", p_r1__6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pdb6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.18-191.22\000", p_pdb6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pda6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:191.12-191.16\000", p_pda6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r1x", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:190.13-190.16\000", debug_eval_outline, p_r1x);
		items->add(path, "lz5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.79-187.82\000", p_lz5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.73-187.77\000", p_dom5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nls5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.63-187.67\000", p_nls5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l1_5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.46-187.50\000", p_l1__5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r1_5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.29-187.33\000", p_r1__5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r2q5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:187.12-187.16\000", p_r2q5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "idx2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:186.12-186.16\000", debug_eval_outline, p_idx2);
		items->add(path, "ix2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:185.20-185.23\000", debug_eval_outline, p_ix2);
		items->add(path, "r1s", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:184.20-184.23\000", debug_alias(), p_r1__4);
		items->add(path, "lz4", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:180.62-180.65\000", p_lz4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom4", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:180.56-180.60\000", p_dom4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nls4", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:180.46-180.50\000", p_nls4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l1_4", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:180.29-180.33\000", p_l1__4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r1_4", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:180.12-180.16\000", p_r1__4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ycp", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:179.13-179.16\000", debug_eval_outline, p_ycp);
		items->add(path, "lz3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.79-170.82\000", p_lz3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.73-170.77\000", p_dom3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nls3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.63-170.67\000", p_nls3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "l1_3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.46-170.50\000", p_l1__3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pyb3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.29-170.33\000", p_pyb3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pya3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:170.12-170.16\000", p_pya3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lz2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.68-164.71\000", p_lz2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.62-164.66\000", p_dom2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "epneg2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.54-164.60\000", p_epneg2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "y2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.46-164.48\000", p_y2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nll2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.29-164.33\000", p_nll2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "r1q2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:164.12-164.16\000", p_r1q2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "epabs", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:163.12-163.17\000", debug_eval_outline, p_epabs);
		items->add(path, "lz1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:154.58-154.61\000", p_lz1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dom1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:154.52-154.56\000", p_dom1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "a1_1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:154.42-154.46\000", p_a1__1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ep1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:154.27-154.30\000", p_ep1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "y1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:154.13-154.15\000", p_y1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "idx1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:153.13-153.17\000", debug_eval_outline, p_idx1);
		items->add(path, "yq", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:152.13-152.15\000", debug_eval_outline, p_yq);
		items->add(path, "hi", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:151.13-151.15\000", debug_eval_outline, p_hi);
		items->add(path, "fb", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:150.13-150.15\000", debug_eval_outline, p_fb);
		items->add(path, "eb", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:149.13-149.15\000", debug_eval_outline, p_eb);
		items->add(path, "bdom", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:148.13-148.17\000", debug_eval_outline, p_bdom);
		items->add(path, "eb0", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:147.13-147.16\000", debug_eval_outline, p_eb0);
		items->add(path, "sb", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:146.13-146.15\000", debug_eval_outline, p_sb);
		items->add(path, "eover11", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:137.47-137.54\000", p_eover11, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ezero11", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:137.38-137.45\000", p_ezero11, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ee11", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:137.28-137.32\000", p_ee11, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "me11", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:137.12-137.16\000", p_me11, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "big10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:134.43-134.48\000", p_big10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sa10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:134.37-134.41\000", p_sa10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "n10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:134.28-134.31\000", p_n10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "em10", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:134.12-134.16\000", p_em10, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "esum", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:133.13-133.17\000", debug_eval_outline, p_esum);
		items->add(path, "big9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.78-125.82\000", p_big9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sa9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.73-125.76\000", p_sa9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "n9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.65-125.67\000", p_n9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "t1_9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.49-125.53\000", p_t1__9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.33-125.36\000", p_pc9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pb9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.28-125.31\000", p_pb9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pa9", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:125.12-125.15\000", p_pa9, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "big8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:122.56-122.60\000", p_big8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sa8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:122.51-122.54\000", p_sa8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "n8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:122.43-122.45\000", p_n8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "t1_8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:122.27-122.31\000", p_t1__8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "w8", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:122.12-122.14\000", p_w8, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "tsum", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:115.13-115.17\000", debug_eval_outline, p_tsum);
		items->add(path, "big7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.73-114.77\000", p_big7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sa7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.68-114.71\000", p_sa7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "n7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.60-114.62\000", p_n7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "t1_7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.44-114.48\000", p_t1__7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ts7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.28-114.31\000", p_ts7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "wp7", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:114.12-114.15\000", p_wp7, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "big6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.103-106.107\000", p_big6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sa6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.98-106.101\000", p_sa6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "n6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.90-106.92\000", p_n6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sig6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.74-106.78\000", p_sig6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "t2_6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.57-106.61\000", p_t2__6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "t1_6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.51-106.55\000", p_t1__6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "tsb6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.34-106.38\000", p_tsb6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "tsa6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.28-106.32\000", p_tsa6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sq6", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:106.12-106.15\000", p_sq6, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "big5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.64-100.68\000", p_big5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sa5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.59-100.62\000", p_sa5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "n5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.51-100.53\000", p_n5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sig5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.35-100.39\000", p_sig5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "t2_5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.18-100.22\000", p_t2__5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "t1_5", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:100.12-100.16\000", p_t1__5, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "big4", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:93.40-93.44\000", p_big4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sa4", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:93.35-93.38\000", p_sa4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "n4", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:93.27-93.29\000", p_n4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "v4", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:93.13-93.15\000", p_v4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rr", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:92.13-92.15\000", debug_eval_outline, p_rr);
		items->add(path, "big3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:89.59-89.63\000", p_big3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sa3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:89.54-89.57\000", p_sa3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nabs3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:89.43-89.48\000", p_nabs3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "x3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:89.29-89.31\000", p_x3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nlx3", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:89.12-89.16\000", p_nlx3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "big2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:86.44-86.48\000", p_big2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sa2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:86.39-86.42\000", p_sa2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "x2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:86.31-86.33\000", p_x2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "nabs2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:86.13-86.18\000", p_nabs2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "tq", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:85.13-85.15\000", debug_eval_outline, p_tq);
		items->add(path, "xh", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:84.13-84.15\000", debug_eval_outline, p_xh);
		items->add(path, "big1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:78.26-78.30\000", p_big1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sa1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:78.21-78.24\000", p_sa1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "x1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:78.13-78.15\000", p_x1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "xr", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:77.13-77.15\000", debug_eval_outline, p_xr);
		items->add(path, "rsh", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:76.13-76.16\000", debug_eval_outline, p_rsh);
		items->add(path, "xl", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:75.13-75.15\000", debug_eval_outline, p_xl);
		items->add(path, "abig", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:74.13-74.17\000", debug_eval_outline, p_abig);
		items->add(path, "ma", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:73.13-73.15\000", debug_eval_outline, p_ma);
		items->add(path, "ea", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:72.13-72.15\000", debug_eval_outline, p_ea);
		items->add(path, "sa", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:71.13-71.15\000", debug_eval_outline, p_sa);
		items->add(path, "underflow", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:9.73-9.82\000", p_underflow, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "overflow", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:9.63-9.71\000", p_overflow, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "gate0", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:9.56-9.61\000", p_gate0, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "result", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:9.37-9.43\000", p_result, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "b", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:8.46-8.47\000", p_b, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "a", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:8.43-8.44\000", p_a, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:8.25-8.28\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rom2", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:16.12-16.16\000", memory_p_rom2, 0);
		items->add(path, "rom1", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:15.12-15.16\000", memory_p_rom1, 0);
		items->add(path, "t2tab", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:14.12-14.17\000", memory_p_t2tab, 0);
		items->add(path, "t1tab", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:13.12-13.17\000", memory_p_t1tab, 0);
		items->add(path, "nltab", "src\000shardware/eml_fpga/champion_v2_trapfree45/trapfree45_cell.v:12.12-12.17\000", memory_p_nltab, 0);
	}
}

} // namespace cxxrtl_design

extern "C"
cxxrtl_toplevel cxxrtl_design_create() {
	return new _cxxrtl_toplevel { std::unique_ptr<cxxrtl_design::p_eml45__cell>(new cxxrtl_design::p_eml45__cell) };
}
