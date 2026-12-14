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
// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:16.1-324.10
struct p_eml__cell__mf : public module {
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:266.16-266.24
	wire<1> p_gate0__s4;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:265.16-265.24
	wire<28> p_m__sum__s4;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:264.16-264.24
	wire<8> p_e__big__s4;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:263.16-263.24
	wire<1> p_s__big__s4;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:229.16-229.24
	wire<1> p_gate0__s3;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:228.16-228.27
	wire<32> p_fl__negln__s3;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:227.16-227.25
	wire<32> p_fl__exp__s3;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:137.23-137.31
	wire<1> p_gate0__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:136.23-136.34
	wire<32> p_ln__b__q23__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:135.23-135.35
	wire<9> p_exp__ipart__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:134.23-134.34
	wire<13> p_exp2__rem__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:133.23-133.35
	wire<36> p_exp2__word__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:78.23-78.31
	wire<1> p_gate0__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:77.23-77.32
	wire<9> p_eb__unb__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:76.23-76.34
	wire<13> p_log2__rem__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:75.23-75.35
	wire<36> p_log2__word__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:74.23-74.31
	wire<32> p_x__q23__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:23.24-23.38
	/*output*/ wire<1> p_gate0__trip__out;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:22.24-22.29
	/*output*/ wire<32> p_y__out;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:21.24-21.28
	/*input*/ value<32> p_b__in;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:20.24-20.28
	/*input*/ value<32> p_a__in;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:19.24-19.26
	/*input*/ value<1> p_en;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:18.24-18.27
	/*input*/ value<1> p_rst;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:17.24-17.27
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:293.22-293.28
	/*outline*/ value<10> p_e__norm;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:292.16-292.22
	/*outline*/ value<28> p_m__norm;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:291.16-291.22
	/*outline*/ value<32> p_y__next;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:282.16-282.23
	/*outline*/ value<5> p_sum__msb;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:260.17-260.25
	/*outline*/ value<28> p_m__sum__s3;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:259.17-259.26
	/*outline*/ value<1> p_same__sign;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:258.17-258.24
	/*outline*/ value<27> p_m__sml__g;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:257.17-257.24
	/*outline*/ value<27> p_m__big__g;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:256.17-256.22
	/*outline*/ value<8> p_ediff;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:255.17-255.22
	/*outline*/ value<24> p_m__sml;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:254.17-254.22
	/*outline*/ value<8> p_e__sml;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:253.17-253.22
	/*outline*/ value<24> p_m__big;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:252.17-252.22
	/*outline*/ value<8> p_e__big;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:251.17-251.22
	/*outline*/ value<1> p_s__big;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250.17-250.23
	/*outline*/ value<1> p_a__ge__b;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:248.17-248.19
	/*outline*/ value<24> p_mB;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:247.17-247.19
	/*outline*/ value<8> p_eB;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:246.17-246.19
	/*outline*/ value<1> p_sB;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:245.17-245.19
	/*outline*/ value<24> p_mA;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:244.17-244.19
	/*outline*/ value<8> p_eA;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:243.17-243.19
	/*outline*/ value<1> p_sA;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:213.16-213.26
	/*outline*/ value<32> p_ln__norm__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:212.16-212.27
	/*outline*/ value<32> p_fl__negln__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:204.17-204.26
	/*outline*/ value<5> p_ln__msb__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:202.17-202.26
	/*outline*/ value<32> p_ln__abs__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:201.17-201.26
	/*outline*/ value<1> p_ln__neg__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:198.17-198.26
	/*outline*/ value<32> p_fl__exp__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:179.23-179.36
	/*outline*/ value<10> p_exp__biased__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:178.16-178.24
	/*outline*/ value<23> p_exp__m__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:177.16-177.24
	/*outline*/ value<8> p_exp__e__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175.24-175.34
	/*outline*/ value<25> p_e__frac__raw;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:173.24-173.28
	/*outline*/ value<17> p_e__d2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:171.24-171.28
	/*outline*/ value<17> p_e__d1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:170.17-170.20
	/*outline*/ value<16> p_et2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:169.17-169.20
	/*outline*/ value<16> p_et1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:168.17-168.20
	/*outline*/ value<16> p_et0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:167.17-167.23
	/*outline*/ value<16> p_er__ext;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:165.17-165.21
	/*outline*/ value<4> p_e__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:164.17-164.22
	/*outline*/ value<2> p_e__sg2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:163.17-163.21
	/*outline*/ value<3> p_e__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:162.17-162.22
	/*outline*/ value<2> p_e__sg1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:161.17-161.21
	/*outline*/ value<1> p_e__s0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:160.17-160.21
	/*outline*/ value<23> p_e__y0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:131.24-131.35
	/*outline*/ value<32> p_ln__b__q23__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:127.24-127.34
	/*outline*/ value<57> p_ln__prod__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:126.24-126.26
	/*outline*/ value<57> p_lx;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:122.24-122.37
	/*outline*/ value<32> p_log2__b__q23__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121.24-121.30
	/*outline*/ value<25> p_l__frac;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:119.24-119.28
	/*outline*/ value<17> p_l__d2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:117.24-117.28
	/*outline*/ value<17> p_l__d1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:116.17-116.20
	/*outline*/ value<16> p_lt2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:115.17-115.20
	/*outline*/ value<16> p_lt1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:114.17-114.20
	/*outline*/ value<16> p_lt0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:113.17-113.23
	/*outline*/ value<16> p_lr__ext;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:111.17-111.21
	/*outline*/ value<4> p_l__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:110.17-110.22
	/*outline*/ value<2> p_l__sg2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:109.17-109.21
	/*outline*/ value<3> p_l__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:108.17-108.22
	/*outline*/ value<2> p_l__sg1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:107.17-107.21
	/*outline*/ value<1> p_l__s0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:106.17-106.21
	/*outline*/ value<23> p_l__y0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:103.23-103.35
	/*outline*/ value<9> p_exp__ipart__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:102.17-102.28
	/*outline*/ value<13> p_exp2__rem__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:101.17-101.28
	/*outline*/ value<10> p_exp2__idx__s1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:72.24-72.31
	/*outline*/ value<32> p_x__q23__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:68.24-68.32
	/*outline*/ value<57> p_x__prod__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:67.24-67.26
	/*outline*/ value<57> p_ax;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:63.24-63.31
	/*outline*/ value<32> p_a__q23__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:49.17-49.28
	/*outline*/ value<32> p_a__mag__q23__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:48.17-48.26
	/*outline*/ value<32> p_ma__full__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:47.23-47.31
	/*outline*/ value<9> p_ea__unb__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:44.23-44.31
	/*outline*/ value<9> p_eb__unb__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:43.17-43.27
	/*outline*/ value<13> p_log2__rem__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:42.17-42.27
	/*outline*/ value<10> p_log2__idx__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:41.10-41.17
	/*outline*/ value<1> p_gate0__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:39.17-39.21
	/*outline*/ value<23> p_mb__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:38.17-38.21
	/*outline*/ value<8> p_eb__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:37.17-37.21
	/*outline*/ value<1> p_sb__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:36.17-36.21
	/*outline*/ value<23> p_ma__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:35.17-35.21
	/*outline*/ value<8> p_ea__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:34.17-34.21
	/*outline*/ value<1> p_sa__0;
	// \rom_style: block
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:27.42-27.50
	memory<36> memory_p_log2__rom { 1024u };
	// \rom_style: block
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:26.42-26.50
	memory<36> memory_p_exp2__rom { 1024u };

	p_eml__cell__mf(interior) {}
	p_eml__cell__mf() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (p_gate0__s4.commit(observer)) changed = true;
		if (p_m__sum__s4.commit(observer)) changed = true;
		if (p_e__big__s4.commit(observer)) changed = true;
		if (p_s__big__s4.commit(observer)) changed = true;
		if (p_gate0__s3.commit(observer)) changed = true;
		if (p_fl__negln__s3.commit(observer)) changed = true;
		if (p_fl__exp__s3.commit(observer)) changed = true;
		if (p_gate0__s2.commit(observer)) changed = true;
		if (p_ln__b__q23__s2.commit(observer)) changed = true;
		if (p_exp__ipart__s2.commit(observer)) changed = true;
		if (p_exp2__rem__s2.commit(observer)) changed = true;
		if (p_exp2__word__s2.commit(observer)) changed = true;
		if (p_gate0__s1.commit(observer)) changed = true;
		if (p_eb__unb__s1.commit(observer)) changed = true;
		if (p_log2__rem__s1.commit(observer)) changed = true;
		if (p_log2__word__s1.commit(observer)) changed = true;
		if (p_x__q23__s1.commit(observer)) changed = true;
		if (p_gate0__trip__out.commit(observer)) changed = true;
		if (p_y__out.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&p_eml__cell__mf::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_eml__cell__mf

void p_eml__cell__mf::reset() {
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:30.9-30.79
	static const value<36> mem_init_1[1024] {
		value<36>{0x000004c8u,0x0u}, value<36>{0x05c4a4c8u,0x0u}, value<36>{0x0b87c4c8u,0x0u}, value<36>{0x114984c8u,0x0u},
		value<36>{0x1709c4c8u,0x0u}, value<36>{0x1cc8a4c8u,0x0u}, value<36>{0x228604c8u,0x0u}, value<36>{0x284204c8u,0x0u},
		value<36>{0x2dfca4c8u,0x0u}, value<36>{0x33b5c4c8u,0x0u}, value<36>{0x396d84c8u,0x0u}, value<36>{0x3f23e4c8u,0x0u},
		value<36>{0x44d8c4c8u,0x0u}, value<36>{0x4a8c44c8u,0x0u}, value<36>{0x503e64c8u,0x0u}, value<36>{0x55ef04c8u,0x0u},
		value<36>{0x5b9e64c8u,0x0u}, value<36>{0x614c44c8u,0x0u}, value<36>{0x66f8c4c8u,0x0u}, value<36>{0x6ca3e4c8u,0x0u},
		value<36>{0x724d84c8u,0x0u}, value<36>{0x77f5e4c8u,0x0u}, value<36>{0x7d9ce4c8u,0x0u}, value<36>{0x834264c8u,0x0u},
		value<36>{0x88e684c8u,0x0u}, value<36>{0x8e8964c8u,0x0u}, value<36>{0x942ac4c8u,0x0u}, value<36>{0x99cae4c6u,0x0u},
		value<36>{0x9f6984c6u,0x0u}, value<36>{0xa506e4c6u,0x0u}, value<36>{0xaaa2c4c6u,0x0u}, value<36>{0xb03d64c6u,0x0u},
		value<36>{0xb5d6a4c6u,0x0u}, value<36>{0xbb6e84c6u,0x0u}, value<36>{0xc10504c6u,0x0u}, value<36>{0xc69a24c6u,0x0u},
		value<36>{0xcc2e04c6u,0x0u}, value<36>{0xd1c084c6u,0x0u}, value<36>{0xd751a4c6u,0x0u}, value<36>{0xdce164c6u,0x0u},
		value<36>{0xe26fe4c6u,0x0u}, value<36>{0xe7fd04c6u,0x0u}, value<36>{0xed88c4c6u,0x0u}, value<36>{0xf31324c6u,0x0u},
		value<36>{0xf89c44c6u,0x0u}, value<36>{0xfe2424c6u,0x0u}, value<36>{0x03aa84c6u,0x1u}, value<36>{0x092fc4c6u,0x1u},
		value<36>{0x0eb384c6u,0x1u}, value<36>{0x143604c6u,0x1u}, value<36>{0x19b744c6u,0x1u}, value<36>{0x1f3724c6u,0x1u},
		value<36>{0x24b5c4c6u,0x1u}, value<36>{0x2a3304c6u,0x1u}, value<36>{0x2faf04c6u,0x1u}, value<36>{0x3529a4c6u,0x1u},
		value<36>{0x3aa304c6u,0x1u}, value<36>{0x401b04c6u,0x1u}, value<36>{0x4591e4c6u,0x1u}, value<36>{0x4b0764c6u,0x1u},
		value<36>{0x507b84c6u,0x1u}, value<36>{0x55ee64c6u,0x1u}, value<36>{0x5b6004c6u,0x1u}, value<36>{0x60d064c6u,0x1u},
		value<36>{0x663f64c6u,0x1u}, value<36>{0x6bad44c6u,0x1u}, value<36>{0x7119c4c6u,0x1u}, value<36>{0x768504c6u,0x1u},
		value<36>{0x7beee4c6u,0x1u}, value<36>{0x8157a4c6u,0x1u}, value<36>{0x86bf04c6u,0x1u}, value<36>{0x8c2544c6u,0x1u},
		value<36>{0x918a24c6u,0x1u}, value<36>{0x96edc4c6u,0x1u}, value<36>{0x9c5024c6u,0x1u}, value<36>{0xa1b14528u,0x1u},
		value<36>{0xa7112528u,0x1u}, value<36>{0xac6fc528u,0x1u}, value<36>{0xb1cd2528u,0x1u}, value<36>{0xb7294528u,0x1u},
		value<36>{0xbc842528u,0x1u}, value<36>{0xc1ddc528u,0x1u}, value<36>{0xc7364528u,0x1u}, value<36>{0xcc8d6528u,0x1u},
		value<36>{0xd1e34528u,0x1u}, value<36>{0xd7380528u,0x1u}, value<36>{0xdc8b8528u,0x1u}, value<36>{0xe1ddc528u,0x1u},
		value<36>{0xe72ec528u,0x1u}, value<36>{0xec7e8528u,0x1u}, value<36>{0xf1cd2528u,0x1u}, value<36>{0xf71a8528u,0x1u},
		value<36>{0xfc66a528u,0x1u}, value<36>{0x01b18528u,0x2u}, value<36>{0x06fb4528u,0x2u}, value<36>{0x0c43c528u,0x2u},
		value<36>{0x118b2528u,0x2u}, value<36>{0x16d12528u,0x2u}, value<36>{0x1c160528u,0x2u}, value<36>{0x2159c528u,0x2u},
		value<36>{0x269c4528u,0x2u}, value<36>{0x2bdd8528u,0x2u}, value<36>{0x311da528u,0x2u}, value<36>{0x365c8528u,0x2u},
		value<36>{0x3b9a4528u,0x2u}, value<36>{0x40d6c528u,0x2u}, value<36>{0x46120528u,0x2u}, value<36>{0x4b4c4528u,0x2u},
		value<36>{0x50852528u,0x2u}, value<36>{0x55bd0528u,0x2u}, value<36>{0x5af38528u,0x2u}, value<36>{0x60290528u,0x2u},
		value<36>{0x655d4528u,0x2u}, value<36>{0x6a906528u,0x2u}, value<36>{0x6fc24528u,0x2u}, value<36>{0x74f3052au,0x2u},
		value<36>{0x7a22852au,0x2u}, value<36>{0x7f51052au,0x2u}, value<36>{0x847e452au,0x2u}, value<36>{0x89aa452au,0x2u},
		value<36>{0x8ed5452au,0x2u}, value<36>{0x93ff052au,0x2u}, value<36>{0x9927a52au,0x2u}, value<36>{0x9e4f252au,0x2u},
		value<36>{0xa375852au,0x2u}, value<36>{0xa89aa52au,0x2u}, value<36>{0xadbea52au,0x2u}, value<36>{0xb2e1852au,0x2u},
		value<36>{0xb803452au,0x2u}, value<36>{0xbd23e52au,0x2u}, value<36>{0xc243652au,0x2u}, value<36>{0xc761a52au,0x2u},
		value<36>{0xcc7ee52au,0x2u}, value<36>{0xd19ae52au,0x2u}, value<36>{0xd6b5e52au,0x2u}, value<36>{0xdbcfa52au,0x2u},
		value<36>{0xe0e8652cu,0x2u}, value<36>{0xe5ffe52cu,0x2u}, value<36>{0xeb16652cu,0x2u}, value<36>{0xf02ba52cu,0x2u},
		value<36>{0xf53fe52cu,0x2u}, value<36>{0xfa52e52cu,0x2u}, value<36>{0xff64e52cu,0x2u}, value<36>{0x0475c52cu,0x3u},
		value<36>{0x0985852cu,0x3u}, value<36>{0x0e94252cu,0x3u}, value<36>{0x13a1a52cu,0x3u}, value<36>{0x18ae052eu,0x3u},
		value<36>{0x1db9652eu,0x3u}, value<36>{0x22c3a52eu,0x3u}, value<36>{0x27ccc52eu,0x3u}, value<36>{0x2cd4c52eu,0x3u},
		value<36>{0x31dba530u,0x3u}, value<36>{0x36e18530u,0x3u}, value<36>{0x3be64530u,0x3u}, value<36>{0x40e9e532u,0x3u},
		value<36>{0x45ec6534u,0x3u}, value<36>{0x4aede536u,0x3u}, value<36>{0x4fee4556u,0x3u}, value<36>{0x54ed8552u,0x3u},
		value<36>{0x59ebc552u,0x3u}, value<36>{0x5ee8e550u,0x3u}, value<36>{0x63e50550u,0x3u}, value<36>{0x68e0054eu,0x3u},
		value<36>{0x6dd9e54eu,0x3u}, value<36>{0x72d2c54eu,0x3u}, value<36>{0x77ca854eu,0x3u}, value<36>{0x7cc1454eu,0x3u},
		value<36>{0x81b6e54eu,0x3u}, value<36>{0x86ab654cu,0x3u}, value<36>{0x8b9ee54cu,0x3u}, value<36>{0x9091654cu,0x3u},
		value<36>{0x9582c54cu,0x3u}, value<36>{0x9a73254cu,0x3u}, value<36>{0x9f62654cu,0x3u}, value<36>{0xa450a54cu,0x3u},
		value<36>{0xa93dc54cu,0x3u}, value<36>{0xae29e54cu,0x3u}, value<36>{0xb315054cu,0x3u}, value<36>{0xb7ff054cu,0x3u},
		value<36>{0xbce8054au,0x3u}, value<36>{0xc1cfe54au,0x3u}, value<36>{0xc6b6e54au,0x3u}, value<36>{0xcb9ca54au,0x3u},
		value<36>{0xd081854au,0x3u}, value<36>{0xd565454au,0x3u}, value<36>{0xda48054au,0x3u}, value<36>{0xdf29c54au,0x3u},
		value<36>{0xe40a654au,0x3u}, value<36>{0xe8ea054au,0x3u}, value<36>{0xedc8a54au,0x3u}, value<36>{0xf2a6454au,0x3u},
		value<36>{0xf782e54au,0x3u}, value<36>{0xfc5e654au,0x3u}, value<36>{0x0138e54au,0x4u}, value<36>{0x0612654au,0x4u},
		value<36>{0x0aeae54au,0x4u}, value<36>{0x0fc2654au,0x4u}, value<36>{0x1498e54au,0x4u}, value<36>{0x196e454au,0x4u},
		value<36>{0x1e42c54au,0x4u}, value<36>{0x2316254au,0x4u}, value<36>{0x27e8854au,0x4u}, value<36>{0x2cba054au,0x4u},
		value<36>{0x318a6548u,0x4u}, value<36>{0x3659c548u,0x4u}, value<36>{0x3b282548u,0x4u}, value<36>{0x3ff5a548u,0x4u},
		value<36>{0x44c20548u,0x4u}, value<36>{0x498d6548u,0x4u}, value<36>{0x4e57c548u,0x4u}, value<36>{0x53214548u,0x4u},
		value<36>{0x57e9a548u,0x4u}, value<36>{0x5cb10548u,0x4u}, value<36>{0x61778548u,0x4u}, value<36>{0x663d0548u,0x4u},
		value<36>{0x6b016548u,0x4u}, value<36>{0x6fc4e548u,0x4u}, value<36>{0x74876548u,0x4u}, value<36>{0x79490548u,0x4u},
		value<36>{0x7e098548u,0x4u}, value<36>{0x82c90548u,0x4u}, value<36>{0x8787a548u,0x4u}, value<36>{0x8c454548u,0x4u},
		value<36>{0x9101e548u,0x4u}, value<36>{0x95bda548u,0x4u}, value<36>{0x9a784548u,0x4u}, value<36>{0x9f320548u,0x4u},
		value<36>{0xa3eac548u,0x4u}, value<36>{0xa8a2a548u,0x4u}, value<36>{0xad598548u,0x4u}, value<36>{0xb20f6548u,0x4u},
		value<36>{0xb6c44548u,0x4u}, value<36>{0xbb784548u,0x4u}, value<36>{0xc02b4548u,0x4u}, value<36>{0xc4dd4548u,0x4u},
		value<36>{0xc98e6548u,0x4u}, value<36>{0xce3e85aau,0x4u}, value<36>{0xd2eda5aau,0x4u}, value<36>{0xd79be5aau,0x4u},
		value<36>{0xdc4945aau,0x4u}, value<36>{0xe0f585aau,0x4u}, value<36>{0xe5a105aau,0x4u}, value<36>{0xea4b65aau,0x4u},
		value<36>{0xeef4e5aau,0x4u}, value<36>{0xf39d85aau,0x4u}, value<36>{0xf84525aau,0x4u}, value<36>{0xfcebc5aau,0x4u},
		value<36>{0x019185aau,0x5u}, value<36>{0x063665aau,0x5u}, value<36>{0x0ada45aau,0x5u}, value<36>{0x0f7d45aau,0x5u},
		value<36>{0x141f45aau,0x5u}, value<36>{0x18c065aau,0x5u}, value<36>{0x1d6085aau,0x5u}, value<36>{0x21ffc5aau,0x5u},
		value<36>{0x269e25aau,0x5u}, value<36>{0x2b3b85aau,0x5u}, value<36>{0x2fd805aau,0x5u}, value<36>{0x347385aau,0x5u},
		value<36>{0x390e25aau,0x5u}, value<36>{0x3da7e5aau,0x5u}, value<36>{0x4240a5acu,0x5u}, value<36>{0x46d885acu,0x5u},
		value<36>{0x4b6f85acu,0x5u}, value<36>{0x500585acu,0x5u}, value<36>{0x549ac5acu,0x5u}, value<36>{0x592f05acu,0x5u},
		value<36>{0x5dc245acu,0x5u}, value<36>{0x6254c5acu,0x5u}, value<36>{0x66e645acu,0x5u}, value<36>{0x6b76e5acu,0x5u},
		value<36>{0x700685acu,0x5u}, value<36>{0x749565acu,0x5u}, value<36>{0x792345acu,0x5u}, value<36>{0x7db045acu,0x5u},
		value<36>{0x823c65aeu,0x5u}, value<36>{0x86c7a5aeu,0x5u}, value<36>{0x8b5205aeu,0x5u}, value<36>{0x8fdb65aeu,0x5u},
		value<36>{0x946405aeu,0x5u}, value<36>{0x98eba5aeu,0x5u}, value<36>{0x9d7265b0u,0x5u}, value<36>{0xa1f845b0u,0x5u},
		value<36>{0xa67d45b0u,0x5u}, value<36>{0xab0165b0u,0x5u}, value<36>{0xaf84a5b2u,0x5u}, value<36>{0xb40705b4u,0x5u},
		value<36>{0xb88885b6u,0x5u}, value<36>{0xbd0905d8u,0x5u}, value<36>{0xc188c5d4u,0x5u}, value<36>{0xc607a5d2u,0x5u},
		value<36>{0xca8585d2u,0x5u}, value<36>{0xcf02a5d0u,0x5u}, value<36>{0xd37ee5d0u,0x5u}, value<36>{0xd7fa45d0u,0x5u},
		value<36>{0xdc74a5ceu,0x5u}, value<36>{0xe0ee45ceu,0x5u}, value<36>{0xe56705ceu,0x5u}, value<36>{0xe9dee5ceu,0x5u},
		value<36>{0xee55e5ceu,0x5u}, value<36>{0xf2cc25ceu,0x5u}, value<36>{0xf74165ceu,0x5u}, value<36>{0xfbb5c5ccu,0x5u},
		value<36>{0x002965ccu,0x6u}, value<36>{0x049c05ccu,0x6u}, value<36>{0x090de5ccu,0x6u}, value<36>{0x0d7ee5ccu,0x6u},
		value<36>{0x11ef05ccu,0x6u}, value<36>{0x165e65ccu,0x6u}, value<36>{0x1accc5ccu,0x6u}, value<36>{0x1f3a65ccu,0x6u},
		value<36>{0x23a725ccu,0x6u}, value<36>{0x281305ccu,0x6u}, value<36>{0x2c7e05ccu,0x6u}, value<36>{0x30e845ccu,0x6u},
		value<36>{0x3551a5ccu,0x6u}, value<36>{0x39ba25cau,0x6u}, value<36>{0x3e21c5cau,0x6u}, value<36>{0x4288a5cau,0x6u},
		value<36>{0x46eea5cau,0x6u}, value<36>{0x4b53c5cau,0x6u}, value<36>{0x4fb825cau,0x6u}, value<36>{0x541ba5cau,0x6u},
		value<36>{0x587e45cau,0x6u}, value<36>{0x5ce025cau,0x6u}, value<36>{0x614125cau,0x6u}, value<36>{0x65a145cau,0x6u},
		value<36>{0x6a0085cau,0x6u}, value<36>{0x6e5f05cau,0x6u}, value<36>{0x72bcc5cau,0x6u}, value<36>{0x7719a5cau,0x6u},
		value<36>{0x7b75a5cau,0x6u}, value<36>{0x7fd0e5cau,0x6u}, value<36>{0x842b45cau,0x6u}, value<36>{0x8884c5cau,0x6u},
		value<36>{0x8cdd862cu,0x6u}, value<36>{0x9135662cu,0x6u}, value<36>{0x958c862cu,0x6u}, value<36>{0x99e2e62cu,0x6u},
		value<36>{0x9e38662cu,0x6u}, value<36>{0xa28d062cu,0x6u}, value<36>{0xa6e0e62cu,0x6u}, value<36>{0xab33e62cu,0x6u},
		value<36>{0xaf86262cu,0x6u}, value<36>{0xb3d7862cu,0x6u}, value<36>{0xb828262cu,0x6u}, value<36>{0xbc78062cu,0x6u},
		value<36>{0xc0c7062cu,0x6u}, value<36>{0xc515462cu,0x6u}, value<36>{0xc962a62cu,0x6u}, value<36>{0xcdaf462eu,0x6u},
		value<36>{0xd1fb062eu,0x6u}, value<36>{0xd646062eu,0x6u}, value<36>{0xda90462eu,0x6u}, value<36>{0xded9a62eu,0x6u},
		value<36>{0xe322462eu,0x6u}, value<36>{0xe76a062eu,0x6u}, value<36>{0xebb1062eu,0x6u}, value<36>{0xeff74630u,0x6u},
		value<36>{0xf43cc630u,0x6u}, value<36>{0xf8816630u,0x6u}, value<36>{0xfcc54630u,0x6u}, value<36>{0x01086632u,0x7u},
		value<36>{0x054aa632u,0x7u}, value<36>{0x098c2636u,0x7u}, value<36>{0x0dcce0a8u,0x7u}, value<36>{0x120cc654u,0x7u},
		value<36>{0x164be652u,0x7u}, value<36>{0x1a8a4652u,0x7u}, value<36>{0x1ec7e650u,0x7u}, value<36>{0x2304c650u,0x7u},
		value<36>{0x2740c650u,0x7u}, value<36>{0x2b7c0650u,0x7u}, value<36>{0x2fb6864eu,0x7u}, value<36>{0x33f0464eu,0x7u},
		value<36>{0x3829264eu,0x7u}, value<36>{0x3c61464eu,0x7u}, value<36>{0x4098c64eu,0x7u}, value<36>{0x44cf664eu,0x7u},
		value<36>{0x4905464eu,0x7u}, value<36>{0x4d3a464eu,0x7u}, value<36>{0x516ea64cu,0x7u}, value<36>{0x55a2264cu,0x7u},
		value<36>{0x59d5064cu,0x7u}, value<36>{0x5e07064cu,0x7u}, value<36>{0x6238464cu,0x7u}, value<36>{0x6668c64cu,0x7u},
		value<36>{0x6a98864cu,0x7u}, value<36>{0x6ec7864cu,0x7u}, value<36>{0x72f5c64cu,0x7u}, value<36>{0x7723464cu,0x7u},
		value<36>{0x7b5006aeu,0x7u}, value<36>{0x7f7be6aeu,0x7u}, value<36>{0x83a726aeu,0x7u}, value<36>{0x87d1a6aeu,0x7u},
		value<36>{0x8bfb46aeu,0x7u}, value<36>{0x902446aeu,0x7u}, value<36>{0x944c86aeu,0x7u}, value<36>{0x987406aeu,0x7u},
		value<36>{0x9c9aa6b0u,0x7u}, value<36>{0xa0c0a6b0u,0x7u}, value<36>{0xa4e5e6b0u,0x7u}, value<36>{0xa90a66b0u,0x7u},
		value<36>{0xad2e26b2u,0x7u}, value<36>{0xb15126b2u,0x7u}, value<36>{0xb57366b2u,0x7u}, value<36>{0xb994e6b4u,0x7u},
		value<36>{0xbdb5a0aau,0x7u}, value<36>{0xc1d5a6d6u,0x7u}, value<36>{0xc5f506d4u,0x7u}, value<36>{0xca1386d2u,0x7u},
		value<36>{0xce3166d2u,0x7u}, value<36>{0xd24e86d0u,0x7u}, value<36>{0xd66ae6d0u,0x7u}, value<36>{0xda8686d0u,0x7u},
		value<36>{0xdea166d0u,0x7u}, value<36>{0xe2bb86ceu,0x7u}, value<36>{0xe6d506ceu,0x7u}, value<36>{0xeaedc6ceu,0x7u},
		value<36>{0xef05a6ceu,0x7u}, value<36>{0xf31d06ceu,0x7u}, value<36>{0xf7338730u,0x7u}, value<36>{0xfb494730u,0x7u},
		value<36>{0xff5e6730u,0x7u}, value<36>{0x0372c730u,0x8u}, value<36>{0x07866732u,0x8u}, value<36>{0x0b996732u,0x8u},
		value<36>{0x0faba734u,0x8u}, value<36>{0x13bd2734u,0x8u}, value<36>{0x17cde0acu,0x8u}, value<36>{0x1bdde756u,0x8u},
		value<36>{0x1fed4754u,0x8u}, value<36>{0x23fbe752u,0x8u}, value<36>{0x2809e752u,0x8u}, value<36>{0x2c170750u,0x8u},
		value<36>{0x30238750u,0x8u}, value<36>{0x342f6750u,0x8u}, value<36>{0x383a67b2u,0x8u}, value<36>{0x3c44c7b2u,0x8u},
		value<36>{0x404e87b4u,0x8u}, value<36>{0x445767b8u,0x8u}, value<36>{0x485fc7d6u,0x8u}, value<36>{0x4c6747d4u,0x8u},
		value<36>{0x506e27d2u,0x8u}, value<36>{0x547447d2u,0x8u}, value<36>{0x5879c0b0u,0x8u}, value<36>{0x5c7e80b0u,0x8u},
		value<36>{0x608280b0u,0x8u}, value<36>{0x6485e0b2u,0x8u}, value<36>{0x688880b2u,0x8u}, value<36>{0x6c8a80b4u,0x8u},
		value<36>{0x708bc0b6u,0x8u}, value<36>{0x748c4086u,0x8u}, value<36>{0x788c20d4u,0x8u}, value<36>{0x7c8b60d2u,0x8u},
		value<36>{0x8089e0d2u,0x8u}, value<36>{0x8487a0d2u,0x8u}, value<36>{0x8884c0d0u,0x8u}, value<36>{0x8c8120d0u,0x8u},
		value<36>{0x907ce0d0u,0x8u}, value<36>{0x94780bb2u,0x8u}, value<36>{0x98726bb2u,0x8u}, value<36>{0x9c6c0bb4u,0x8u},
		value<36>{0xa0650bb8u,0x8u}, value<36>{0xa45d4bd8u,0x8u}, value<36>{0xa854ebd4u,0x8u}, value<36>{0xac4bebd2u,0x8u},
		value<36>{0xb0422bd2u,0x8u}, value<36>{0xb437cb30u,0x8u}, value<36>{0xb82cab30u,0x8u}, value<36>{0xbc20eb30u,0x8u},
		value<36>{0xc0146b32u,0x8u}, value<36>{0xc4074b32u,0x8u}, value<36>{0xc7f98b32u,0x8u}, value<36>{0xcbeb0b34u,0x8u},
		value<36>{0xcfdbeb38u,0x8u}, value<36>{0xd3cc0b56u,0x8u}, value<36>{0xd7bb8b54u,0x8u}, value<36>{0xdbaa6b52u,0x8u},
		value<36>{0xdf988b52u,0x8u}, value<36>{0xe3860b50u,0x8u}, value<36>{0xe772eb50u,0x8u}, value<36>{0xeb5f0b50u,0x8u},
		value<36>{0xef4a8b50u,0x8u}, value<36>{0xf3356b50u,0x8u}, value<36>{0xf71f8aaeu,0x8u}, value<36>{0xfb092aaeu,0x8u},
		value<36>{0xfef1eaaeu,0x8u}, value<36>{0x02da2aaeu,0x9u}, value<36>{0x06c1aaaeu,0x9u}, value<36>{0x0aa88aaeu,0x9u},
		value<36>{0x0e8eaab0u,0x9u}, value<36>{0x12744ab0u,0x9u}, value<36>{0x16592ab0u,0x9u}, value<36>{0x1a3d6ab0u,0x9u},
		value<36>{0x1e20eab2u,0x9u}, value<36>{0x2203eab2u,0x9u}, value<36>{0x25e62ab2u,0x9u}, value<36>{0x29c7cab4u,0x9u},
		value<36>{0x2da8aab8u,0x9u}, value<36>{0x31890ad8u,0x9u}, value<36>{0x3568aad4u,0x9u}, value<36>{0x3947aad2u,0x9u},
		value<36>{0x3d260ad2u,0x9u}, value<36>{0x4103cad2u,0x9u}, value<36>{0x44e0cad0u,0x9u}, value<36>{0x48bd4ad0u,0x9u},
		value<36>{0x4c990ad0u,0x9u}, value<36>{0x50742ad0u,0x9u}, value<36>{0x544eaaceu,0x9u}, value<36>{0x58288aceu,0x9u},
		value<36>{0x5c01aaceu,0x9u}, value<36>{0x5fda4aceu,0x9u}, value<36>{0x63b22aceu,0x9u}, value<36>{0x67896aceu,0x9u},
		value<36>{0x6b600aceu,0x9u}, value<36>{0x6f360aceu,0x9u}, value<36>{0x730b6aceu,0x9u}, value<36>{0x76e02aceu,0x9u},
		value<36>{0x7ab44a2cu,0x9u}, value<36>{0x7e87ca2cu,0x9u}, value<36>{0x825a8a2cu,0x9u}, value<36>{0x862cca2cu,0x9u},
		value<36>{0x89fe4a2cu,0x9u}, value<36>{0x8dcf4a2cu,0x9u}, value<36>{0x919f8a2cu,0x9u}, value<36>{0x956f2a2cu,0x9u},
		value<36>{0x993e4a2cu,0x9u}, value<36>{0x9d0caa2cu,0x9u}, value<36>{0xa0da6a2cu,0x9u}, value<36>{0xa4a7aa2cu,0x9u},
		value<36>{0xa8742a2eu,0x9u}, value<36>{0xac400a2eu,0x9u}, value<36>{0xb00b4a2eu,0x9u}, value<36>{0xb3d60a2eu,0x9u},
		value<36>{0xb7a00a2eu,0x9u}, value<36>{0xbb696a2eu,0x9u}, value<36>{0xbf324a2eu,0x9u}, value<36>{0xc2fa6a2eu,0x9u},
		value<36>{0xc6c20a2eu,0x9u}, value<36>{0xca88ea2eu,0x9u}, value<36>{0xce4f4a30u,0x9u}, value<36>{0xd214ea30u,0x9u},
		value<36>{0xd5da0a30u,0x9u}, value<36>{0xd99e8a30u,0x9u}, value<36>{0xdd626a30u,0x9u}, value<36>{0xe125aa32u,0x9u},
		value<36>{0xe4e84a32u,0x9u}, value<36>{0xe8aa4a34u,0x9u}, value<36>{0xec6baa34u,0x9u}, value<36>{0xf02c6a38u,0x9u},
		value<36>{0xf3ecaa56u,0x9u}, value<36>{0xf7ac2a54u,0x9u}, value<36>{0xfb6b2a52u,0x9u}, value<36>{0xff298a52u,0x9u},
		value<36>{0x02e74a52u,0xau}, value<36>{0x06a46a50u,0xau}, value<36>{0x0a610a50u,0xau}, value<36>{0x0e1cea50u,0xau},
		value<36>{0x11d84a50u,0xau}, value<36>{0x15930a50u,0xau}, value<36>{0x194d2a4eu,0xau}, value<36>{0x1d06aa4eu,0xau},
		value<36>{0x20bfaa4eu,0xau}, value<36>{0x2477ea4eu,0xau}, value<36>{0x282faa4eu,0xau}, value<36>{0x2be6ca4eu,0xau},
		value<36>{0x2f9d4a4eu,0xau}, value<36>{0x33534a4eu,0xau}, value<36>{0x3708aa4eu,0xau}, value<36>{0x3abd6a4eu,0xau},
		value<36>{0x3e718a4cu,0xau}, value<36>{0x42250a4cu,0xau}, value<36>{0x45d80a4cu,0xau}, value<36>{0x498a6a4cu,0xau},
		value<36>{0x4d3c2a4cu,0xau}, value<36>{0x50ed6a4cu,0xau}, value<36>{0x549dea4cu,0xau}, value<36>{0x584e0a4cu,0xau},
		value<36>{0x5bfd6a4cu,0xau}, value<36>{0x5fac4a4cu,0xau}, value<36>{0x635a8a4cu,0xau}, value<36>{0x67082a4cu,0xau},
		value<36>{0x6ab52a4cu,0xau}, value<36>{0x6e61aa4cu,0xau}, value<36>{0x720daa4cu,0xau}, value<36>{0x75b8ea4cu,0xau},
		value<36>{0x7963aa4cu,0xau}, value<36>{0x7d0dca4cu,0xau}, value<36>{0x80b76a4cu,0xau}, value<36>{0x84606a4cu,0xau},
		value<36>{0x8808c9aau,0xau}, value<36>{0x8bb0a9aau,0xau}, value<36>{0x8f57e9aau,0xau}, value<36>{0x92fe89aau,0xau},
		value<36>{0x96a4a9aau,0xau}, value<36>{0x9a4a29aau,0xau}, value<36>{0x9def29aau,0xau}, value<36>{0xa19389aau,0xau},
		value<36>{0xa53749aau,0xau}, value<36>{0xa8da89aau,0xau}, value<36>{0xac7d29aau,0xau}, value<36>{0xb01f49aau,0xau},
		value<36>{0xb3c0c9aau,0xau}, value<36>{0xb761a9aau,0xau}, value<36>{0xbb0209aau,0xau}, value<36>{0xbea1e9aau,0xau},
		value<36>{0xc24129aau,0xau}, value<36>{0xc5dfc9aau,0xau}, value<36>{0xc97de9aau,0xau}, value<36>{0xcd1b69aau,0xau},
		value<36>{0xd0b869aau,0xau}, value<36>{0xd454c9aau,0xau}, value<36>{0xd7f089aau,0xau}, value<36>{0xdb8be9aau,0xau},
		value<36>{0xdf2689aau,0xau}, value<36>{0xe2c0a9aau,0xau}, value<36>{0xe65a49aau,0xau}, value<36>{0xe9f349aau,0xau},
		value<36>{0xed8bc9acu,0xau}, value<36>{0xf123a9acu,0xau}, value<36>{0xf4bb09acu,0xau}, value<36>{0xf851c9acu,0xau},
		value<36>{0xfbe809acu,0xau}, value<36>{0xff7da9acu,0xau}, value<36>{0x0312c9acu,0xbu}, value<36>{0x06a749acu,0xbu},
		value<36>{0x0a3b69acu,0xbu}, value<36>{0x0dcec9acu,0xbu}, value<36>{0x1161a9acu,0xbu}, value<36>{0x14f409acu,0xbu},
		value<36>{0x1885c9acu,0xbu}, value<36>{0x1c1709acu,0xbu}, value<36>{0x1fa7c9acu,0xbu}, value<36>{0x2337e9acu,0xbu},
		value<36>{0x26c769acu,0xbu}, value<36>{0x2a5689acu,0xbu}, value<36>{0x2de509acu,0xbu}, value<36>{0x3172e9acu,0xbu},
		value<36>{0x350049acu,0xbu}, value<36>{0x388d29acu,0xbu}, value<36>{0x3c1969aeu,0xbu}, value<36>{0x3fa529aeu,0xbu},
		value<36>{0x433069aeu,0xbu}, value<36>{0x46bb09aeu,0xbu}, value<36>{0x4a4529aeu,0xbu}, value<36>{0x4dcec9aeu,0xbu},
		value<36>{0x5157c9aeu,0xbu}, value<36>{0x54e049aeu,0xbu}, value<36>{0x586849aeu,0xbu}, value<36>{0x5befa9aeu,0xbu},
		value<36>{0x5f76a9aeu,0xbu}, value<36>{0x62fce9b0u,0xbu}, value<36>{0x6682c9b0u,0xbu}, value<36>{0x6a0809b0u,0xbu},
		value<36>{0x6d8cc9b0u,0xbu}, value<36>{0x7110e9b0u,0xbu}, value<36>{0x749489b0u,0xbu}, value<36>{0x7817a9b2u,0xbu},
		value<36>{0x7b9a49b2u,0xbu}, value<36>{0x7f1c69b2u,0xbu}, value<36>{0x829de9b4u,0xbu}, value<36>{0x861ee9b6u,0xbu},
		value<36>{0x899f40c6u,0xbu}, value<36>{0x8d1f49d6u,0xbu}, value<36>{0x909ea9d4u,0xbu}, value<36>{0x941d89d2u,0xbu},
		value<36>{0x979be9d2u,0xbu}, value<36>{0x9b19a9d2u,0xbu}, value<36>{0x9e96e9d0u,0xbu}, value<36>{0xa213c9d0u,0xbu},
		value<36>{0xa58fe9d0u,0xbu}, value<36>{0xa90ba9d0u,0xbu}, value<36>{0xac86c9d0u,0xbu}, value<36>{0xb00189d0u,0xbu},
		value<36>{0xb37ba9ceu,0xbu}, value<36>{0xb6f549ceu,0xbu}, value<36>{0xba6e49ceu,0xbu}, value<36>{0xbde6e9ceu,0xbu},
		value<36>{0xc15ee9ceu,0xbu}, value<36>{0xc4d669ceu,0xbu}, value<36>{0xc84d69ceu,0xbu}, value<36>{0xcbc3e9ceu,0xbu},
		value<36>{0xcf39e9ceu,0xbu}, value<36>{0xd2af49ceu,0xbu}, value<36>{0xd62449ceu,0xbu}, value<36>{0xd998a9ccu,0xbu},
		value<36>{0xdd0c89ccu,0xbu}, value<36>{0xe07fe9ccu,0xbu}, value<36>{0xe3f2c9ccu,0xbu}, value<36>{0xe76509ccu,0xbu},
		value<36>{0xead6e9ccu,0xbu}, value<36>{0xee4849ccu,0xbu}, value<36>{0xf1b909ccu,0xbu}, value<36>{0xf52949ccu,0xbu},
		value<36>{0xf89929ccu,0xbu}, value<36>{0xfc0869ccu,0xbu}, value<36>{0xff7729ccu,0xbu}, value<36>{0x02e569ccu,0xcu},
		value<36>{0x065329ccu,0xcu}, value<36>{0x09c049ccu,0xcu}, value<36>{0x0d2d09ccu,0xcu}, value<36>{0x109949ccu,0xcu},
		value<36>{0x1404e9ccu,0xcu}, value<36>{0x177029ccu,0xcu}, value<36>{0x1adac9ccu,0xcu}, value<36>{0x1e4509ccu,0xcu},
		value<36>{0x21aea9ccu,0xcu}, value<36>{0x2517e9ccu,0xcu}, value<36>{0x288089ccu,0xcu}, value<36>{0x2be8a9cau,0xcu},
		value<36>{0x2f5069cau,0xcu}, value<36>{0x32b789cau,0xcu}, value<36>{0x361e29cau,0xcu}, value<36>{0x398469cau,0xcu},
		value<36>{0x3cea09cau,0xcu}, value<36>{0x404f29cau,0xcu}, value<36>{0x43b3e9cau,0xcu}, value<36>{0x471809cau,0xcu},
		value<36>{0x4a7ba9cau,0xcu}, value<36>{0x4ddee9cau,0xcu}, value<36>{0x514189cau,0xcu}, value<36>{0x54a3a9cau,0xcu},
		value<36>{0x580569cau,0xcu}, value<36>{0x5b6689cau,0xcu}, value<36>{0x5ec749cau,0xcu}, value<36>{0x622769cau,0xcu},
		value<36>{0x658729cau,0xcu}, value<36>{0x68e669cau,0xcu}, value<36>{0x6c4509cau,0xcu}, value<36>{0x6fa349cau,0xcu},
		value<36>{0x730109cau,0xcu}, value<36>{0x765e49cau,0xcu}, value<36>{0x79bb09cau,0xcu}, value<36>{0x7d1749cau,0xcu},
		value<36>{0x807309cau,0xcu}, value<36>{0x83ce69cau,0xcu}, value<36>{0x872929cau,0xcu}, value<36>{0x8a8389cau,0xcu},
		value<36>{0x8ddd49cau,0xcu}, value<36>{0x9136a9cau,0xcu}, value<36>{0x948f89cau,0xcu}, value<36>{0x97e7e9cau,0xcu},
		value<36>{0x9b3fc9cau,0xcu}, value<36>{0x9e9729cau,0xcu}, value<36>{0xa1ee09cau,0xcu}, value<36>{0xa54489cau,0xcu},
		value<36>{0xa89a69cau,0xcu}, value<36>{0xabefe9cau,0xcu}, value<36>{0xaf44e9cau,0xcu}, value<36>{0xb29969cau,0xcu},
		value<36>{0xb5ed69cau,0xcu}, value<36>{0xb94109cau,0xcu}, value<36>{0xbc9409cau,0xcu}, value<36>{0xbfe6a9cau,0xcu},
		value<36>{0xc338c9cau,0xcu}, value<36>{0xc68a69cau,0xcu}, value<36>{0xc9db89cau,0xcu}, value<36>{0xcd2c49cau,0xcu},
		value<36>{0xd07c6928u,0xcu}, value<36>{0xd3cc2928u,0xcu}, value<36>{0xd71b6928u,0xcu}, value<36>{0xda6a2928u,0xcu},
		value<36>{0xddb88928u,0xcu}, value<36>{0xe1066928u,0xcu}, value<36>{0xe453a928u,0xcu}, value<36>{0xe7a0a928u,0xcu},
		value<36>{0xeaed0928u,0xcu}, value<36>{0xee390928u,0xcu}, value<36>{0xf1846928u,0xcu}, value<36>{0xf4cf6928u,0xcu},
		value<36>{0xf81a0928u,0xcu}, value<36>{0xfb640928u,0xcu}, value<36>{0xfeada928u,0xcu}, value<36>{0x01f6c928u,0xdu},
		value<36>{0x053f6928u,0xdu}, value<36>{0x0887a928u,0xdu}, value<36>{0x0bcf6928u,0xdu}, value<36>{0x0f16a928u,0xdu},
		value<36>{0x125d6928u,0xdu}, value<36>{0x15a3c928u,0xdu}, value<36>{0x18e9a928u,0xdu}, value<36>{0x1c2f0928u,0xdu},
		value<36>{0x1f740928u,0xdu}, value<36>{0x22b88928u,0xdu}, value<36>{0x25fc8928u,0xdu}, value<36>{0x29400928u,0xdu},
		value<36>{0x2c832928u,0xdu}, value<36>{0x2fc5c928u,0xdu}, value<36>{0x3307e928u,0xdu}, value<36>{0x3649a928u,0xdu},
		value<36>{0x398ae928u,0xdu}, value<36>{0x3ccbc928u,0xdu}, value<36>{0x400c0928u,0xdu}, value<36>{0x434be928u,0xdu},
		value<36>{0x468b6928u,0xdu}, value<36>{0x49ca6928u,0xdu}, value<36>{0x4d08e928u,0xdu}, value<36>{0x5046e928u,0xdu},
		value<36>{0x53848928u,0xdu}, value<36>{0x56c1a928u,0xdu}, value<36>{0x59fe6928u,0xdu}, value<36>{0x5d3a8928u,0xdu},
		value<36>{0x60766928u,0xdu}, value<36>{0x63b1a928u,0xdu}, value<36>{0x66ec8928u,0xdu}, value<36>{0x6a270928u,0xdu},
		value<36>{0x6d610928u,0xdu}, value<36>{0x709a8928u,0xdu}, value<36>{0x73d38928u,0xdu}, value<36>{0x770c2928u,0xdu},
		value<36>{0x7a446928u,0xdu}, value<36>{0x7d7c2928u,0xdu}, value<36>{0x80b36928u,0xdu}, value<36>{0x83ea4928u,0xdu},
		value<36>{0x8720a928u,0xdu}, value<36>{0x8a568928u,0xdu}, value<36>{0x8d8c0928u,0xdu}, value<36>{0x90c10928u,0xdu},
		value<36>{0x93f5a928u,0xdu}, value<36>{0x9729c928u,0xdu}, value<36>{0x9a5d8928u,0xdu}, value<36>{0x9d90c928u,0xdu},
		value<36>{0xa0c3a928u,0xdu}, value<36>{0xa3f60928u,0xdu}, value<36>{0xa727e928u,0xdu}, value<36>{0xaa596928u,0xdu},
		value<36>{0xad8a8928u,0xdu}, value<36>{0xb0bb2928u,0xdu}, value<36>{0xb3eb492au,0xdu}, value<36>{0xb71b092au,0xdu},
		value<36>{0xba4a492au,0xdu}, value<36>{0xbd79292au,0xdu}, value<36>{0xc0a7892au,0xdu}, value<36>{0xc3d5892au,0xdu},
		value<36>{0xc703292au,0xdu}, value<36>{0xca30292au,0xdu}, value<36>{0xcd5ce92au,0xdu}, value<36>{0xd089092au,0xdu},
		value<36>{0xd3b4e92au,0xdu}, value<36>{0xd6e0492au,0xdu}, value<36>{0xda0b292au,0xdu}, value<36>{0xdd35a92au,0xdu},
		value<36>{0xe05fa92au,0xdu}, value<36>{0xe389492au,0xdu}, value<36>{0xe6b2892au,0xdu}, value<36>{0xe9db492au,0xdu},
		value<36>{0xed03892au,0xdu}, value<36>{0xf02b892au,0xdu}, value<36>{0xf352e92au,0xdu}, value<36>{0xf679e92au,0xdu},
		value<36>{0xf9a0892au,0xdu}, value<36>{0xfcc6c92au,0xdu}, value<36>{0xffec892au,0xdu}, value<36>{0x0311c92au,0xeu},
		value<36>{0x0636a92au,0xeu}, value<36>{0x095b292au,0xeu}, value<36>{0x0c7f292au,0xeu}, value<36>{0x0fa2c92au,0xeu},
		value<36>{0x12c5e92au,0xeu}, value<36>{0x15e8a92au,0xeu}, value<36>{0x190b092au,0xeu}, value<36>{0x1c2ce92au,0xeu},
		value<36>{0x1f4e692au,0xeu}, value<36>{0x226f692au,0xeu}, value<36>{0x2590092au,0xeu}, value<36>{0x28b0292au,0xeu},
		value<36>{0x2bd0092au,0xeu}, value<36>{0x2eef692au,0xeu}, value<36>{0x320e492au,0xeu}, value<36>{0x352cc92au,0xeu},
		value<36>{0x384ae92au,0xeu}, value<36>{0x3b68892au,0xeu}, value<36>{0x3e85c92au,0xeu}, value<36>{0x41a2a92au,0xeu},
		value<36>{0x44bf092au,0xeu}, value<36>{0x47db092au,0xeu}, value<36>{0x4af6892au,0xeu}, value<36>{0x4e11c92au,0xeu},
		value<36>{0x512c692au,0xeu}, value<36>{0x5446c92au,0xeu}, value<36>{0x5760a92au,0xeu}, value<36>{0x5a7a292au,0xeu},
		value<36>{0x5d93492au,0xeu}, value<36>{0x60abe92au,0xeu}, value<36>{0x63c4292cu,0xeu}, value<36>{0x66dbe92cu,0xeu},
		value<36>{0x69f3692cu,0xeu}, value<36>{0x6d0a492cu,0xeu}, value<36>{0x7020e92cu,0xeu}, value<36>{0x7337092cu,0xeu},
		value<36>{0x764cc92cu,0xeu}, value<36>{0x7962292cu,0xeu}, value<36>{0x7c77292cu,0xeu}, value<36>{0x7f8ba92cu,0xeu},
		value<36>{0x829fc92cu,0xeu}, value<36>{0x85b3692cu,0xeu}, value<36>{0x88c6c92cu,0xeu}, value<36>{0x8bd9a92cu,0xeu},
		value<36>{0x8eec092cu,0xeu}, value<36>{0x91fe292cu,0xeu}, value<36>{0x950fc92cu,0xeu}, value<36>{0x9821092cu,0xeu},
		value<36>{0x9b31e92cu,0xeu}, value<36>{0x9e42492cu,0xeu}, value<36>{0xa152492cu,0xeu}, value<36>{0xa461e92cu,0xeu},
		value<36>{0xa771292cu,0xeu}, value<36>{0xaa80092cu,0xeu}, value<36>{0xad8e692cu,0xeu}, value<36>{0xb09c692cu,0xeu},
		value<36>{0xb3aa092cu,0xeu}, value<36>{0xb6b7292cu,0xeu}, value<36>{0xb9c3e92cu,0xeu}, value<36>{0xbcd0492eu,0xeu},
		value<36>{0xbfdc492eu,0xeu}, value<36>{0xc2e7e92eu,0xeu}, value<36>{0xc5f3092eu,0xeu}, value<36>{0xc8fde92eu,0xeu},
		value<36>{0xcc08492eu,0xeu}, value<36>{0xcf12292eu,0xeu}, value<36>{0xd21bc92eu,0xeu}, value<36>{0xd524e92eu,0xeu},
		value<36>{0xd82dc92eu,0xeu}, value<36>{0xdb36292eu,0xeu}, value<36>{0xde3e292eu,0xeu}, value<36>{0xe145a92eu,0xeu},
		value<36>{0xe44ce92eu,0xeu}, value<36>{0xe753a92eu,0xeu}, value<36>{0xea5a0930u,0xeu}, value<36>{0xed600930u,0xeu},
		value<36>{0xf065a930u,0xeu}, value<36>{0xf36ae930u,0xeu}, value<36>{0xf66fa930u,0xeu}, value<36>{0xf9740930u,0xeu},
		value<36>{0xfc782930u,0xeu}, value<36>{0xff7bc930u,0xeu}, value<36>{0x027ee932u,0xfu}, value<36>{0x0581c932u,0xfu},
		value<36>{0x08844932u,0xfu}, value<36>{0x0b864932u,0xfu}, value<36>{0x0e87e934u,0xfu}, value<36>{0x11894934u,0xfu},
		value<36>{0x148a2936u,0xfu}, value<36>{0x178aa906u,0xfu}, value<36>{0x1a8aa958u,0xfu}, value<36>{0x1d8a6956u,0xfu},
		value<36>{0x2089c954u,0xfu}, value<36>{0x2388a954u,0xfu}, value<36>{0x26874952u,0xfu}, value<36>{0x29856952u,0xfu},
		value<36>{0x2c832952u,0xfu}, value<36>{0x2f808950u,0xfu}, value<36>{0x327d8950u,0xfu}, value<36>{0x357a2950u,0xfu},
		value<36>{0x38766950u,0xfu}, value<36>{0x3b722950u,0xfu}, value<36>{0x3e6da950u,0xfu}, value<36>{0x4168a950u,0xfu},
		value<36>{0x44636950u,0xfu}, value<36>{0x475da94eu,0xfu}, value<36>{0x4a57894eu,0xfu}, value<36>{0x4d51294eu,0xfu},
		value<36>{0x504a494eu,0xfu}, value<36>{0x5343094eu,0xfu}, value<36>{0x563b694eu,0xfu}, value<36>{0x5933694eu,0xfu},
		value<36>{0x5c2b094eu,0xfu}, value<36>{0x5f22494eu,0xfu}, value<36>{0x6219294eu,0xfu}, value<36>{0x650f894eu,0xfu},
		value<36>{0x6805a94eu,0xfu}, value<36>{0x6afb694eu,0xfu}, value<36>{0x6df0c94eu,0xfu}, value<36>{0x70e5a94eu,0xfu},
		value<36>{0x73da494eu,0xfu}, value<36>{0x76ce694cu,0xfu}, value<36>{0x79c2494cu,0xfu}, value<36>{0x7cb5a94cu,0xfu},
		value<36>{0x7fa8c94cu,0xfu}, value<36>{0x829b894cu,0xfu}, value<36>{0x858dc94cu,0xfu}, value<36>{0x887fc94cu,0xfu},
		value<36>{0x8b71494cu,0xfu}, value<36>{0x8e62894cu,0xfu}, value<36>{0x9153494cu,0xfu}, value<36>{0x9443c94cu,0xfu},
		value<36>{0x9733c94cu,0xfu}, value<36>{0x9a23894cu,0xfu}, value<36>{0x9d12c94cu,0xfu}, value<36>{0xa001c94cu,0xfu},
		value<36>{0xa2f0494cu,0xfu}, value<36>{0xa5de894cu,0xfu}, value<36>{0xa8cc494cu,0xfu}, value<36>{0xabb9c94cu,0xfu},
		value<36>{0xaea6e94cu,0xfu}, value<36>{0xb193894cu,0xfu}, value<36>{0xb47fe94cu,0xfu}, value<36>{0xb76be94cu,0xfu},
		value<36>{0xba57894cu,0xfu}, value<36>{0xbd42c94cu,0xfu}, value<36>{0xc02da94cu,0xfu}, value<36>{0xc318294cu,0xfu},
		value<36>{0xc602494cu,0xfu}, value<36>{0xc8ec094cu,0xfu}, value<36>{0xcbd5694cu,0xfu}, value<36>{0xcebe694cu,0xfu},
		value<36>{0xd1a7094cu,0xfu}, value<36>{0xd48f694au,0xfu}, value<36>{0xd777494au,0xfu}, value<36>{0xda5ee94au,0xfu},
		value<36>{0xdd46094au,0xfu}, value<36>{0xe02ce94au,0xfu}, value<36>{0xe313494au,0xfu}, value<36>{0xe5f9694au,0xfu},
		value<36>{0xe8df294au,0xfu}, value<36>{0xebc4894au,0xfu}, value<36>{0xeea9894au,0xfu}, value<36>{0xf18e294au,0xfu},
		value<36>{0xf472894au,0xfu}, value<36>{0xf756694au,0xfu}, value<36>{0xfa3a094au,0xfu}, value<36>{0xfd1d294au,0xfu},
	};
	std::copy(std::begin(mem_init_1), std::end(mem_init_1), &memory_p_log2__rom.data[0]);
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:29.9-29.79
	static const value<36> mem_init_2[1024] {
		value<36>{0x00000948u,0x0u}, value<36>{0x02c60948u,0x0u}, value<36>{0x058c8948u,0x0u}, value<36>{0x08538948u,0x0u},
		value<36>{0x0b1b0948u,0x0u}, value<36>{0x0de2e948u,0x0u}, value<36>{0x10ab6948u,0x0u}, value<36>{0x13744948u,0x0u},
		value<36>{0x163da948u,0x0u}, value<36>{0x19078948u,0x0u}, value<36>{0x1bd1e948u,0x0u}, value<36>{0x1e9cc948u,0x0u},
		value<36>{0x21682948u,0x0u}, value<36>{0x2433e948u,0x0u}, value<36>{0x27004948u,0x0u}, value<36>{0x29cd0948u,0x0u},
		value<36>{0x2c9a4948u,0x0u}, value<36>{0x2f680948u,0x0u}, value<36>{0x32364948u,0x0u}, value<36>{0x35050948u,0x0u},
		value<36>{0x37d42948u,0x0u}, value<36>{0x3aa3e94au,0x0u}, value<36>{0x3d74294au,0x0u}, value<36>{0x4044c94au,0x0u},
		value<36>{0x4315e94au,0x0u}, value<36>{0x45e7894au,0x0u}, value<36>{0x48b9c94au,0x0u}, value<36>{0x4b8c694au,0x0u},
		value<36>{0x4e5f894au,0x0u}, value<36>{0x5133094au,0x0u}, value<36>{0x5407294au,0x0u}, value<36>{0x56dbc94au,0x0u},
		value<36>{0x59b0e94au,0x0u}, value<36>{0x5c86694au,0x0u}, value<36>{0x5f5c894au,0x0u}, value<36>{0x6233094au,0x0u},
		value<36>{0x650a094au,0x0u}, value<36>{0x67e1a94au,0x0u}, value<36>{0x6ab9a94au,0x0u}, value<36>{0x6d92294au,0x0u},
		value<36>{0x706b294au,0x0u}, value<36>{0x7344a94au,0x0u}, value<36>{0x761ea94au,0x0u}, value<36>{0x78f9294au,0x0u},
		value<36>{0x7bd4294au,0x0u}, value<36>{0x7eafa94au,0x0u}, value<36>{0x818ba94au,0x0u}, value<36>{0x8468294au,0x0u},
		value<36>{0x8745294au,0x0u}, value<36>{0x8a22a94au,0x0u}, value<36>{0x8d00894au,0x0u}, value<36>{0x8fdf094au,0x0u},
		value<36>{0x92be094au,0x0u}, value<36>{0x959d694au,0x0u}, value<36>{0x987d694au,0x0u}, value<36>{0x9b5de94au,0x0u},
		value<36>{0x9e3ec94au,0x0u}, value<36>{0xa120494au,0x0u}, value<36>{0xa402494au,0x0u}, value<36>{0xa6e4a94au,0x0u},
		value<36>{0xa9c7a94au,0x0u}, value<36>{0xacab094au,0x0u}, value<36>{0xaf8f094au,0x0u}, value<36>{0xb273894au,0x0u},
		value<36>{0xb558694au,0x0u}, value<36>{0xb83de94au,0x0u}, value<36>{0xbb23e94au,0x0u}, value<36>{0xbe0a494au,0x0u},
		value<36>{0xc0f1494au,0x0u}, value<36>{0xc3d8c94au,0x0u}, value<36>{0xc6c0c94cu,0x0u}, value<36>{0xc9a9494cu,0x0u},
		value<36>{0xcc92294cu,0x0u}, value<36>{0xcf7ba94cu,0x0u}, value<36>{0xd265a94cu,0x0u}, value<36>{0xd550294cu,0x0u},
		value<36>{0xd83b294cu,0x0u}, value<36>{0xdb26a94cu,0x0u}, value<36>{0xde12a94cu,0x0u}, value<36>{0xe0ff294cu,0x0u},
		value<36>{0xe3ec494cu,0x0u}, value<36>{0xe6d9c94cu,0x0u}, value<36>{0xe9c7c94cu,0x0u}, value<36>{0xecb6694cu,0x0u},
		value<36>{0xefa5694cu,0x0u}, value<36>{0xf295094cu,0x0u}, value<36>{0xf585094cu,0x0u}, value<36>{0xf875a94cu,0x0u},
		value<36>{0xfb66a94cu,0x0u}, value<36>{0xfe58494cu,0x0u}, value<36>{0x014a694cu,0x1u}, value<36>{0x043d094cu,0x1u},
		value<36>{0x0730294cu,0x1u}, value<36>{0x0a23c94eu,0x1u}, value<36>{0x0d18094eu,0x1u}, value<36>{0x100ca94eu,0x1u},
		value<36>{0x1301e94eu,0x1u}, value<36>{0x15f7894eu,0x1u}, value<36>{0x18edc94eu,0x1u}, value<36>{0x1be4694eu,0x1u},
		value<36>{0x1edba94eu,0x1u}, value<36>{0x21d3694eu,0x1u}, value<36>{0x24cba94eu,0x1u}, value<36>{0x27c4894eu,0x1u},
		value<36>{0x2abdc94eu,0x1u}, value<36>{0x2db78950u,0x1u}, value<36>{0x30b1e950u,0x1u}, value<36>{0x33acc950u,0x1u},
		value<36>{0x36a82950u,0x1u}, value<36>{0x39a40950u,0x1u}, value<36>{0x3ca06950u,0x1u}, value<36>{0x3f9d4952u,0x1u},
		value<36>{0x429aa952u,0x1u}, value<36>{0x4598a952u,0x1u}, value<36>{0x48972954u,0x1u}, value<36>{0x4b962956u,0x1u},
		value<36>{0x4e95a906u,0x1u}, value<36>{0x5195a936u,0x1u}, value<36>{0x54962934u,0x1u}, value<36>{0x57974932u,0x1u},
		value<36>{0x5a98c932u,0x1u}, value<36>{0x5d9ae932u,0x1u}, value<36>{0x609d8930u,0x1u}, value<36>{0x63a0a930u,0x1u},
		value<36>{0x66a46930u,0x1u}, value<36>{0x69a88930u,0x1u}, value<36>{0x6cad4930u,0x1u}, value<36>{0x6fb28930u,0x1u},
		value<36>{0x72b8492eu,0x1u}, value<36>{0x75be892eu,0x1u}, value<36>{0x78c5692eu,0x1u}, value<36>{0x7bcca92eu,0x1u},
		value<36>{0x7ed4892eu,0x1u}, value<36>{0x81dce92eu,0x1u}, value<36>{0x84e5e92eu,0x1u}, value<36>{0x87ef492eu,0x1u},
		value<36>{0x8af9492eu,0x1u}, value<36>{0x8e03c92eu,0x1u}, value<36>{0x910ec92eu,0x1u}, value<36>{0x941a492cu,0x1u},
		value<36>{0x9726692cu,0x1u}, value<36>{0x9a33092cu,0x1u}, value<36>{0x9d40292cu,0x1u}, value<36>{0xa04dc92cu,0x1u},
		value<36>{0xa35be92cu,0x1u}, value<36>{0xa66aa92cu,0x1u}, value<36>{0xa979e92cu,0x1u}, value<36>{0xac89a92cu,0x1u},
		value<36>{0xaf9a092cu,0x1u}, value<36>{0xb2aac92cu,0x1u}, value<36>{0xb5bc292cu,0x1u}, value<36>{0xb8ce292cu,0x1u},
		value<36>{0xbbe0892cu,0x1u}, value<36>{0xbef3892cu,0x1u}, value<36>{0xc207092cu,0x1u}, value<36>{0xc51b092cu,0x1u},
		value<36>{0xc82fa92cu,0x1u}, value<36>{0xcb44a92cu,0x1u}, value<36>{0xce5a692cu,0x1u}, value<36>{0xd170892cu,0x1u},
		value<36>{0xd487492cu,0x1u}, value<36>{0xd79e692cu,0x1u}, value<36>{0xdab6492au,0x1u}, value<36>{0xddce892au,0x1u},
		value<36>{0xe0e7692au,0x1u}, value<36>{0xe400c92au,0x1u}, value<36>{0xe71aa92au,0x1u}, value<36>{0xea35292au,0x1u},
		value<36>{0xed50292au,0x1u}, value<36>{0xf06ba92au,0x1u}, value<36>{0xf387c92au,0x1u}, value<36>{0xf6a4692au,0x1u},
		value<36>{0xf9c1892au,0x1u}, value<36>{0xfcdf492au,0x1u}, value<36>{0xfffd892au,0x1u}, value<36>{0x031c492au,0x2u},
		value<36>{0x063b892au,0x2u}, value<36>{0x095b692au,0x2u}, value<36>{0x0c7bc92au,0x2u}, value<36>{0x0f9cc92au,0x2u},
		value<36>{0x12be492au,0x2u}, value<36>{0x15e0492au,0x2u}, value<36>{0x1902c92au,0x2u}, value<36>{0x1c25e92au,0x2u},
		value<36>{0x1f49a92au,0x2u}, value<36>{0x226dc92au,0x2u}, value<36>{0x2592892au,0x2u}, value<36>{0x28b7c92au,0x2u},
		value<36>{0x2bdda92au,0x2u}, value<36>{0x2f04092au,0x2u}, value<36>{0x322b092au,0x2u}, value<36>{0x3552692au,0x2u},
		value<36>{0x387a692au,0x2u}, value<36>{0x3ba3092au,0x2u}, value<36>{0x3ecc292au,0x2u}, value<36>{0x41f5c92au,0x2u},
		value<36>{0x4520092au,0x2u}, value<36>{0x484ac92au,0x2u}, value<36>{0x4b76092au,0x2u}, value<36>{0x4ea1e92au,0x2u},
		value<36>{0x51ce492au,0x2u}, value<36>{0x54fb492au,0x2u}, value<36>{0x5828c92au,0x2u}, value<36>{0x5b56e92au,0x2u},
		value<36>{0x5e85892au,0x2u}, value<36>{0x61b4a92au,0x2u}, value<36>{0x64e46928u,0x2u}, value<36>{0x6814a928u,0x2u},
		value<36>{0x6b456928u,0x2u}, value<36>{0x6e76c928u,0x2u}, value<36>{0x71a8c928u,0x2u}, value<36>{0x74db2928u,0x2u},
		value<36>{0x780e4928u,0x2u}, value<36>{0x7b41c928u,0x2u}, value<36>{0x7e75e928u,0x2u}, value<36>{0x81aaa928u,0x2u},
		value<36>{0x84dfe928u,0x2u}, value<36>{0x8815c928u,0x2u}, value<36>{0x8b4c0928u,0x2u}, value<36>{0x8e830928u,0x2u},
		value<36>{0x91ba8928u,0x2u}, value<36>{0x94f28928u,0x2u}, value<36>{0x982b2928u,0x2u}, value<36>{0x9b644928u,0x2u},
		value<36>{0x9e9e0928u,0x2u}, value<36>{0xa1d84928u,0x2u}, value<36>{0xa5130928u,0x2u}, value<36>{0xa84e8928u,0x2u},
		value<36>{0xab8a6928u,0x2u}, value<36>{0xaec6e928u,0x2u}, value<36>{0xb2040928u,0x2u}, value<36>{0xb541a928u,0x2u},
		value<36>{0xb87fe928u,0x2u}, value<36>{0xbbbea928u,0x2u}, value<36>{0xbefde928u,0x2u}, value<36>{0xc23dc928u,0x2u},
		value<36>{0xc57e4928u,0x2u}, value<36>{0xc8bf4928u,0x2u}, value<36>{0xcc00c928u,0x2u}, value<36>{0xcf430928u,0x2u},
		value<36>{0xd285a928u,0x2u}, value<36>{0xd5c8e928u,0x2u}, value<36>{0xd90cc928u,0x2u}, value<36>{0xdc512928u,0x2u},
		value<36>{0xdf962928u,0x2u}, value<36>{0xe2dba928u,0x2u}, value<36>{0xe621c928u,0x2u}, value<36>{0xe9686928u,0x2u},
		value<36>{0xecafa928u,0x2u}, value<36>{0xeff78928u,0x2u}, value<36>{0xf33fe928u,0x2u}, value<36>{0xf688c928u,0x2u},
		value<36>{0xf9d24928u,0x2u}, value<36>{0xfd1c6928u,0x2u}, value<36>{0x00670928u,0x3u}, value<36>{0x03b24928u,0x3u},
		value<36>{0x06fe0928u,0x3u}, value<36>{0x0a4a6928u,0x3u}, value<36>{0x0d976928u,0x3u}, value<36>{0x10e4e928u,0x3u},
		value<36>{0x1432e928u,0x3u}, value<36>{0x1781a928u,0x3u}, value<36>{0x1ad0c928u,0x3u}, value<36>{0x1e20a9cau,0x3u},
		value<36>{0x217109cau,0x3u}, value<36>{0x24c1e9cau,0x3u}, value<36>{0x281389cau,0x3u}, value<36>{0x2b6589cau,0x3u},
		value<36>{0x2eb849cau,0x3u}, value<36>{0x320b89cau,0x3u}, value<36>{0x355f49cau,0x3u}, value<36>{0x38b3c9cau,0x3u},
		value<36>{0x3c08c9cau,0x3u}, value<36>{0x3f5e49cau,0x3u}, value<36>{0x42b469cau,0x3u}, value<36>{0x460b29cau,0x3u},
		value<36>{0x496269cau,0x3u}, value<36>{0x4cba49cau,0x3u}, value<36>{0x5012c9cau,0x3u}, value<36>{0x536bc9cau,0x3u},
		value<36>{0x56c569cau,0x3u}, value<36>{0x5a1fa9cau,0x3u}, value<36>{0x5d7a69cau,0x3u}, value<36>{0x60d5c9cau,0x3u},
		value<36>{0x6431a9cau,0x3u}, value<36>{0x678e29cau,0x3u}, value<36>{0x6aeb49cau,0x3u}, value<36>{0x6e4909cau,0x3u},
		value<36>{0x71a749cau,0x3u}, value<36>{0x750629cau,0x3u}, value<36>{0x786589cau,0x3u}, value<36>{0x7bc589cau,0x3u},
		value<36>{0x7f2629cau,0x3u}, value<36>{0x828769cau,0x3u}, value<36>{0x85e929cau,0x3u}, value<36>{0x894b89cau,0x3u},
		value<36>{0x8cae69cau,0x3u}, value<36>{0x901209cau,0x3u}, value<36>{0x937629cau,0x3u}, value<36>{0x96dac9cau,0x3u},
		value<36>{0x9a4029cau,0x3u}, value<36>{0x9da609cau,0x3u}, value<36>{0xa10c89cau,0x3u}, value<36>{0xa47389cau,0x3u},
		value<36>{0xa7db49ccu,0x3u}, value<36>{0xab4389ccu,0x3u}, value<36>{0xaeac49ccu,0x3u}, value<36>{0xb215c9ccu,0x3u},
		value<36>{0xb57fc9ccu,0x3u}, value<36>{0xb8ea69ccu,0x3u}, value<36>{0xbc55a9ccu,0x3u}, value<36>{0xbfc169ccu,0x3u},
		value<36>{0xc32dc9ccu,0x3u}, value<36>{0xc69ac9ccu,0x3u}, value<36>{0xca0869ccu,0x3u}, value<36>{0xcd7689ccu,0x3u},
		value<36>{0xd0e549ccu,0x3u}, value<36>{0xd454a9ccu,0x3u}, value<36>{0xd7c4a9ccu,0x3u}, value<36>{0xdb3529ccu,0x3u},
		value<36>{0xdea649ccu,0x3u}, value<36>{0xe21809ccu,0x3u}, value<36>{0xe58a69ccu,0x3u}, value<36>{0xe8fd69ccu,0x3u},
		value<36>{0xec70e9ceu,0x3u}, value<36>{0xefe509ceu,0x3u}, value<36>{0xf359c9ceu,0x3u}, value<36>{0xf6cf29ceu,0x3u},
		value<36>{0xfa4509ceu,0x3u}, value<36>{0xfdbb89ceu,0x3u}, value<36>{0x0132c9ceu,0x4u}, value<36>{0x04aa69ceu,0x4u},
		value<36>{0x0822c9ceu,0x4u}, value<36>{0x0b9bc9ceu,0x4u}, value<36>{0x0f1549d0u,0x4u}, value<36>{0x128f69d0u,0x4u},
		value<36>{0x160a29d0u,0x4u}, value<36>{0x198589d0u,0x4u}, value<36>{0x1d0169d0u,0x4u}, value<36>{0x207e09d2u,0x4u},
		value<36>{0x23fb29d2u,0x4u}, value<36>{0x2778e9d2u,0x4u}, value<36>{0x2af749d4u,0x4u}, value<36>{0x2e7649d6u,0x4u},
		value<36>{0x31f5e9b8u,0x4u}, value<36>{0x357609b4u,0x4u}, value<36>{0x38f6e9b4u,0x4u}, value<36>{0x3c7849b2u,0x4u},
		value<36>{0x3ffa49b2u,0x4u}, value<36>{0x437ce9b0u,0x4u}, value<36>{0x470029b0u,0x4u}, value<36>{0x4a83e9b0u,0x4u},
		value<36>{0x4e0869b0u,0x4u}, value<36>{0x518d69b0u,0x4u}, value<36>{0x551329aeu,0x4u}, value<36>{0x589969aeu,0x4u},
		value<36>{0x5c2049aeu,0x4u}, value<36>{0x5fa7c9aeu,0x4u}, value<36>{0x632fe9aeu,0x4u}, value<36>{0x66b8a9aeu,0x4u},
		value<36>{0x6a41e9aeu,0x4u}, value<36>{0x6dcbe9aeu,0x4u}, value<36>{0x715669aeu,0x4u}, value<36>{0x74e1a9aeu,0x4u},
		value<36>{0x786d69acu,0x4u}, value<36>{0x7bf9c9acu,0x4u}, value<36>{0x7f86e9acu,0x4u}, value<36>{0x831489acu,0x4u},
		value<36>{0x86a2c9acu,0x4u}, value<36>{0x8a31a9acu,0x4u}, value<36>{0x8dc109acu,0x4u}, value<36>{0x915129acu,0x4u},
		value<36>{0x94e1e9acu,0x4u}, value<36>{0x987349acu,0x4u}, value<36>{0x9c0529acu,0x4u}, value<36>{0x9f97c9acu,0x4u},
		value<36>{0xa32b09acu,0x4u}, value<36>{0xa6bec9acu,0x4u}, value<36>{0xaa5329acu,0x4u}, value<36>{0xade849acu,0x4u},
		value<36>{0xb17de9acu,0x4u}, value<36>{0xb51449acu,0x4u}, value<36>{0xb8ab29acu,0x4u}, value<36>{0xbc42a9aau,0x4u},
		value<36>{0xbfdae9aau,0x4u}, value<36>{0xc373a9aau,0x4u}, value<36>{0xc70d09aau,0x4u}, value<36>{0xcaa709aau,0x4u},
		value<36>{0xce41c9aau,0x4u}, value<36>{0xd1dd09aau,0x4u}, value<36>{0xd578e9aau,0x4u}, value<36>{0xd91589aau,0x4u},
		value<36>{0xdcb2a9aau,0x4u}, value<36>{0xe05069aau,0x4u}, value<36>{0xe3eec9aau,0x4u}, value<36>{0xe78de9aau,0x4u},
		value<36>{0xeb2d89aau,0x4u}, value<36>{0xeecdc9aau,0x4u}, value<36>{0xf26ec9aau,0x4u}, value<36>{0xf61049aau,0x4u},
		value<36>{0xf9b289aau,0x4u}, value<36>{0xfd5549aau,0x4u}, value<36>{0x00f8c9aau,0x5u}, value<36>{0x049cc9aau,0x5u},
		value<36>{0x084189aau,0x5u}, value<36>{0x0be6e9aau,0x5u}, value<36>{0x0f8cc9aau,0x5u}, value<36>{0x133369aau,0x5u},
		value<36>{0x16daa9aau,0x5u}, value<36>{0x1a828a4cu,0x5u}, value<36>{0x1e2b0a4cu,0x5u}, value<36>{0x21d42a4cu,0x5u},
		value<36>{0x257dea4cu,0x5u}, value<36>{0x29284a4cu,0x5u}, value<36>{0x2cd36a4cu,0x5u}, value<36>{0x307f0a4cu,0x5u},
		value<36>{0x342b6a4cu,0x5u}, value<36>{0x37d84a4cu,0x5u}, value<36>{0x3b85ea4cu,0x5u}, value<36>{0x3f342a4cu,0x5u},
		value<36>{0x42e30a4cu,0x5u}, value<36>{0x46928a4cu,0x5u}, value<36>{0x4a42aa4cu,0x5u}, value<36>{0x4df36a4cu,0x5u},
		value<36>{0x51a4ca4cu,0x5u}, value<36>{0x5556ea4cu,0x5u}, value<36>{0x59098a4cu,0x5u}, value<36>{0x5cbcea4cu,0x5u},
		value<36>{0x6070ea4eu,0x5u}, value<36>{0x64258a4eu,0x5u}, value<36>{0x67daca4eu,0x5u}, value<36>{0x6b90aa4eu,0x5u},
		value<36>{0x6f474a4eu,0x5u}, value<36>{0x72fe6a4eu,0x5u}, value<36>{0x76b64a4eu,0x5u}, value<36>{0x7a6eca4eu,0x5u},
		value<36>{0x7e27ea4eu,0x5u}, value<36>{0x81e1aa50u,0x5u}, value<36>{0x859c0a50u,0x5u}, value<36>{0x89572a50u,0x5u},
		value<36>{0x8d12ea50u,0x5u}, value<36>{0x90cf4a52u,0x5u}, value<36>{0x948c4a52u,0x5u}, value<36>{0x9849ea52u,0x5u},
		value<36>{0x9c082a54u,0x5u}, value<36>{0x9fc72a56u,0x5u}, value<36>{0xa386ca38u,0x5u}, value<36>{0xa7470a34u,0x5u},
		value<36>{0xab07ea32u,0x5u}, value<36>{0xaec96a32u,0x5u}, value<36>{0xb28baa32u,0x5u}, value<36>{0xb64e8a30u,0x5u},
		value<36>{0xba120a30u,0x5u}, value<36>{0xbdd62a30u,0x5u}, value<36>{0xc19b0a30u,0x5u}, value<36>{0xc5606a2eu,0x5u},
		value<36>{0xc9268a2eu,0x5u}, value<36>{0xcced6a2eu,0x5u}, value<36>{0xd0b4ca2eu,0x5u}, value<36>{0xd47cea2eu,0x5u},
		value<36>{0xd845aa2eu,0x5u}, value<36>{0xdc0f0a2eu,0x5u}, value<36>{0xdfd90a2eu,0x5u}, value<36>{0xe3a3ca2eu,0x5u},
		value<36>{0xe76f2a2cu,0x5u}, value<36>{0xeb3b2a2cu,0x5u}, value<36>{0xef07ca2cu,0x5u}, value<36>{0xf2d52a2cu,0x5u},
		value<36>{0xf6a32a2cu,0x5u}, value<36>{0xfa71ca2cu,0x5u}, value<36>{0xfe412a2cu,0x5u}, value<36>{0x02112a2cu,0x6u},
		value<36>{0x05e1ca2cu,0x6u}, value<36>{0x09b30a2cu,0x6u}, value<36>{0x0d850a2cu,0x6u}, value<36>{0x1157aa2cu,0x6u},
		value<36>{0x152aea2cu,0x6u}, value<36>{0x18feeaceu,0x6u}, value<36>{0x1cd38aceu,0x6u}, value<36>{0x20a8caceu,0x6u},
		value<36>{0x247ecaceu,0x6u}, value<36>{0x28554aceu,0x6u}, value<36>{0x2c2caaceu,0x6u}, value<36>{0x30048aceu,0x6u},
		value<36>{0x33dd2aceu,0x6u}, value<36>{0x37b66aceu,0x6u}, value<36>{0x3b906ad0u,0x6u}, value<36>{0x3f6aead0u,0x6u},
		value<36>{0x43464ad0u,0x6u}, value<36>{0x47222ad0u,0x6u}, value<36>{0x4afecad2u,0x6u}, value<36>{0x4edc0ad2u,0x6u},
		value<36>{0x52ba0ad4u,0x6u}, value<36>{0x5698aad6u,0x6u}, value<36>{0x5a77e0cau,0x6u}, value<36>{0x5e57eab6u,0x6u},
		value<36>{0x62388ab4u,0x6u}, value<36>{0x6619eab2u,0x6u}, value<36>{0x69fbcab2u,0x6u}, value<36>{0x6dde8ab0u,0x6u},
		value<36>{0x71c1cab0u,0x6u}, value<36>{0x75a5cab0u,0x6u}, value<36>{0x798a8ab0u,0x6u}, value<36>{0x7d6fcaaeu,0x6u},
		value<36>{0x8155eaaeu,0x6u}, value<36>{0x853c8aaeu,0x6u}, value<36>{0x8923eaaeu,0x6u}, value<36>{0x8d0c0aaeu,0x6u},
		value<36>{0x90f4caaeu,0x6u}, value<36>{0x94de2b50u,0x6u}, value<36>{0x98c84b50u,0x6u}, value<36>{0x9cb30b50u,0x6u},
		value<36>{0xa09e6b50u,0x6u}, value<36>{0xa48a8b50u,0x6u}, value<36>{0xa8776b52u,0x6u}, value<36>{0xac64eb52u,0x6u},
		value<36>{0xb0530b54u,0x6u}, value<36>{0xb441eb56u,0x6u}, value<36>{0xb8316b38u,0x6u}, value<36>{0xbc21ab34u,0x6u},
		value<36>{0xc0128b32u,0x6u}, value<36>{0xc4040b32u,0x6u}, value<36>{0xc7f64b32u,0x6u}, value<36>{0xcbe94b30u,0x6u},
		value<36>{0xcfdceb30u,0x6u}, value<36>{0xd3d12b30u,0x6u}, value<36>{0xd7c62bd2u,0x6u}, value<36>{0xdbbbebd2u,0x6u},
		value<36>{0xdfb24bd4u,0x6u}, value<36>{0xe3a94bd8u,0x6u}, value<36>{0xe7a10bb6u,0x6u}, value<36>{0xeb998bb4u,0x6u},
		value<36>{0xef92abb2u,0x6u}, value<36>{0xf38c6bb2u,0x6u}, value<36>{0xf786e0d0u,0x6u}, value<36>{0xfb8220d0u,0x6u},
		value<36>{0xff7e00d0u,0x6u}, value<36>{0x037a80d2u,0x7u}, value<36>{0x0777c0d2u,0x7u}, value<36>{0x0b75c0d4u,0x7u},
		value<36>{0x0f7460d6u,0x7u}, value<36>{0x1373c086u,0x7u}, value<36>{0x1773c0b6u,0x7u}, value<36>{0x1b7480b4u,0x7u},
		value<36>{0x1f75e0b2u,0x7u}, value<36>{0x237800b2u,0x7u}, value<36>{0x277ae0b0u,0x7u}, value<36>{0x2b7e60b0u,0x7u},
		value<36>{0x2f8280b0u,0x7u}, value<36>{0x338767d2u,0x7u}, value<36>{0x378d07d2u,0x7u}, value<36>{0x3b9347d4u,0x7u},
		value<36>{0x3f9a47d8u,0x7u}, value<36>{0x43a207b6u,0x7u}, value<36>{0x47aa67b4u,0x7u}, value<36>{0x4bb367b2u,0x7u},
		value<36>{0x4fbd47b2u,0x7u}, value<36>{0x53c7c750u,0x7u}, value<36>{0x57d2e750u,0x7u}, value<36>{0x5bdec750u,0x7u},
		value<36>{0x5feb6752u,0x7u}, value<36>{0x63f8a752u,0x7u}, value<36>{0x6806a754u,0x7u}, value<36>{0x6c154756u,0x7u},
		value<36>{0x7024c0acu,0x7u}, value<36>{0x7434c734u,0x7u}, value<36>{0x7845a732u,0x7u}, value<36>{0x7c572732u,0x7u},
		value<36>{0x80694732u,0x7u}, value<36>{0x847c4730u,0x7u}, value<36>{0x888fe730u,0x7u}, value<36>{0x8ca42730u,0x7u},
		value<36>{0x90b94730u,0x7u}, value<36>{0x94cf06ceu,0x7u}, value<36>{0x98e566ceu,0x7u}, value<36>{0x9cfca6ceu,0x7u},
		value<36>{0xa11486ceu,0x7u}, value<36>{0xa52d06ceu,0x7u}, value<36>{0xa94666d0u,0x7u}, value<36>{0xad6066d0u,0x7u},
		value<36>{0xb17b06d0u,0x7u}, value<36>{0xb59686d0u,0x7u}, value<36>{0xb9b2a6d0u,0x7u}, value<36>{0xbdcf86d2u,0x7u},
		value<36>{0xc1ed06d2u,0x7u}, value<36>{0xc60b46d4u,0x7u}, value<36>{0xca2a46d8u,0x7u}, value<36>{0xce4a06b6u,0x7u},
		value<36>{0xd26a66b4u,0x7u}, value<36>{0xd68b86b2u,0x7u}, value<36>{0xdaad66b2u,0x7u}, value<36>{0xdecfe6b0u,0x7u},
		value<36>{0xe2f346b0u,0x7u}, value<36>{0xe71746b0u,0x7u}, value<36>{0xeb3be6b0u,0x7u}, value<36>{0xef6166aeu,0x7u},
		value<36>{0xf38786aeu,0x7u}, value<36>{0xf7ae66aeu,0x7u}, value<36>{0xfbd606aeu,0x7u}, value<36>{0xfffe46aeu,0x7u},
		value<36>{0x042766aeu,0x8u}, value<36>{0x085126aeu,0x8u}, value<36>{0x0c7b86aeu,0x8u}, value<36>{0x10a6c6aeu,0x8u},
		value<36>{0x14d2a64cu,0x8u}, value<36>{0x18ff664cu,0x8u}, value<36>{0x1d2cc64cu,0x8u}, value<36>{0x215ac64cu,0x8u},
		value<36>{0x2589a64cu,0x8u}, value<36>{0x29b9264cu,0x8u}, value<36>{0x2de9664cu,0x8u}, value<36>{0x321a664cu,0x8u},
		value<36>{0x364c264cu,0x8u}, value<36>{0x3a7ea64cu,0x8u}, value<36>{0x3eb1c64cu,0x8u}, value<36>{0x42e5a64eu,0x8u},
		value<36>{0x471a464eu,0x8u}, value<36>{0x4b4fa64eu,0x8u}, value<36>{0x4f85c64eu,0x8u}, value<36>{0x53bc864eu,0x8u},
		value<36>{0x57f4264eu,0x8u}, value<36>{0x5c2c664eu,0x8u}, value<36>{0x6065664eu,0x8u}, value<36>{0x649f2650u,0x8u},
		value<36>{0x68d9a650u,0x8u}, value<36>{0x6d14e650u,0x8u}, value<36>{0x7150c650u,0x8u}, value<36>{0x758d6652u,0x8u},
		value<36>{0x79cae652u,0x8u}, value<36>{0x7e090654u,0x8u}, value<36>{0x8247e656u,0x8u}, value<36>{0x86878638u,0x8u},
		value<36>{0x8ac7e634u,0x8u}, value<36>{0x8f090632u,0x8u}, value<36>{0x934ac632u,0x8u}, value<36>{0x978d6630u,0x8u},
		value<36>{0x9bd0a630u,0x8u}, value<36>{0xa014a630u,0x8u}, value<36>{0xa4598630u,0x8u}, value<36>{0xa89f062eu,0x8u},
		value<36>{0xace5462eu,0x8u}, value<36>{0xb12c462eu,0x8u}, value<36>{0xb574062eu,0x8u}, value<36>{0xb9bc862eu,0x8u},
		value<36>{0xbe05c62eu,0x8u}, value<36>{0xc24fc62eu,0x8u}, value<36>{0xc69a662eu,0x8u}, value<36>{0xcae5e62cu,0x8u},
		value<36>{0xcf32262cu,0x8u}, value<36>{0xd37f062cu,0x8u}, value<36>{0xd7ccc62cu,0x8u}, value<36>{0xdc1b262cu,0x8u},
		value<36>{0xe06a662cu,0x8u}, value<36>{0xe4ba462cu,0x8u}, value<36>{0xe90b062cu,0x8u}, value<36>{0xed5c662cu,0x8u},
		value<36>{0xf1aea62cu,0x8u}, value<36>{0xf601862cu,0x8u}, value<36>{0xfa55462cu,0x8u}, value<36>{0xfea9a62cu,0x8u},
		value<36>{0x02fee62cu,0x9u}, value<36>{0x0754c62cu,0x9u}, value<36>{0x0bab662cu,0x9u}, value<36>{0x1002e5cau,0x9u},
		value<36>{0x145b05cau,0x9u}, value<36>{0x18b405cau,0x9u}, value<36>{0x1d0da5cau,0x9u}, value<36>{0x216825cau,0x9u},
		value<36>{0x25c365cau,0x9u}, value<36>{0x2a1f45cau,0x9u}, value<36>{0x2e7c05cau,0x9u}, value<36>{0x32d985cau,0x9u},
		value<36>{0x3737c5cau,0x9u}, value<36>{0x3b96a5cau,0x9u}, value<36>{0x3ff665cau,0x9u}, value<36>{0x4456e5cau,0x9u},
		value<36>{0x48b825cau,0x9u}, value<36>{0x4d1a25cau,0x9u}, value<36>{0x517d05cau,0x9u}, value<36>{0x55e085cau,0x9u},
		value<36>{0x5a44c5cau,0x9u}, value<36>{0x5ea9e5cau,0x9u}, value<36>{0x630fa5cau,0x9u}, value<36>{0x677645cau,0x9u},
		value<36>{0x6bdda5ccu,0x9u}, value<36>{0x7045c5ccu,0x9u}, value<36>{0x74aea5ccu,0x9u}, value<36>{0x791845ccu,0x9u},
		value<36>{0x7d82a5ccu,0x9u}, value<36>{0x81edc5ccu,0x9u}, value<36>{0x8659c5ccu,0x9u}, value<36>{0x8ac665ccu,0x9u},
		value<36>{0x8f33e5ccu,0x9u}, value<36>{0x93a225ccu,0x9u}, value<36>{0x981125ccu,0x9u}, value<36>{0x9c80e5ccu,0x9u},
		value<36>{0xa0f185ccu,0x9u}, value<36>{0xa562c5ccu,0x9u}, value<36>{0xa9d4e5ccu,0x9u}, value<36>{0xae47a5ccu,0x9u},
		value<36>{0xb2bb45ceu,0x9u}, value<36>{0xb72fc5ceu,0x9u}, value<36>{0xbba4e5ceu,0x9u}, value<36>{0xc01ac5ceu,0x9u},
		value<36>{0xc49185ceu,0x9u}, value<36>{0xc90905ceu,0x9u}, value<36>{0xcd8145ceu,0x9u}, value<36>{0xd1fa45ceu,0x9u},
		value<36>{0xd67425d0u,0x9u}, value<36>{0xdaeea5d0u,0x9u}, value<36>{0xdf6a05d0u,0x9u}, value<36>{0xe3e625d0u,0x9u},
		value<36>{0xe86325d2u,0x9u}, value<36>{0xece0c5d2u,0x9u}, value<36>{0xf15f45d6u,0x9u}, value<36>{0xf5de80a6u,0x9u},
		value<36>{0xfa5e85b4u,0x9u}, value<36>{0xfedf65b2u,0x9u}, value<36>{0x036105b2u,0xau}, value<36>{0x07e365b0u,0xau},
		value<36>{0x0c6685b0u,0xau}, value<36>{0x10ea65b0u,0xau}, value<36>{0x156f25b0u,0xau}, value<36>{0x19f4a5aeu,0xau},
		value<36>{0x1e7ae5aeu,0xau}, value<36>{0x230205aeu,0xau}, value<36>{0x2789e5aeu,0xau}, value<36>{0x2c1285aeu,0xau},
		value<36>{0x309be5aeu,0xau}, value<36>{0x352625aeu,0xau}, value<36>{0x39b125aeu,0xau}, value<36>{0x3e3ce5acu,0xau},
		value<36>{0x42c985acu,0xau}, value<36>{0x4756e5acu,0xau}, value<36>{0x4be505acu,0xau}, value<36>{0x507405acu,0xau},
		value<36>{0x5503c5acu,0xau}, value<36>{0x599445acu,0xau}, value<36>{0x5e2585acu,0xau}, value<36>{0x62b7a5acu,0xau},
		value<36>{0x674a85acu,0xau}, value<36>{0x6bde45acu,0xau}, value<36>{0x7072c5acu,0xau}, value<36>{0x750805acu,0xau},
		value<36>{0x799e25acu,0xau}, value<36>{0x7e3505acu,0xau}, value<36>{0x82cca5aau,0xau}, value<36>{0x876525aau,0xau},
		value<36>{0x8bfe65aau,0xau}, value<36>{0x909865aau,0xau}, value<36>{0x953345aau,0xau}, value<36>{0x99cee5aau,0xau},
		value<36>{0x9e6b65aau,0xau}, value<36>{0xa308a5aau,0xau}, value<36>{0xa7a6a5aau,0xau}, value<36>{0xac4585aau,0xau},
		value<36>{0xb0e525aau,0xau}, value<36>{0xb585a5aau,0xau}, value<36>{0xba26e5aau,0xau}, value<36>{0xbec8e5aau,0xau},
		value<36>{0xc36bc5aau,0xau}, value<36>{0xc80f65aau,0xau}, value<36>{0xccb3e5aau,0xau}, value<36>{0xd15925aau,0xau},
		value<36>{0xd5ff45aau,0xau}, value<36>{0xdaa625aau,0xau}, value<36>{0xdf4dc5aau,0xau}, value<36>{0xe3f645aau,0xau},
		value<36>{0xe89fa5aau,0xau}, value<36>{0xed49c5aau,0xau}, value<36>{0xf1f4a5aau,0xau}, value<36>{0xf6a065aau,0xau},
		value<36>{0xfb4ce5aau,0xau}, value<36>{0xfffa45aau,0xau}, value<36>{0x04a865aau,0xbu}, value<36>{0x095765aau,0xbu},
		value<36>{0x0e072548u,0xbu}, value<36>{0x12b7c548u,0xbu}, value<36>{0x17692548u,0xbu}, value<36>{0x1c1b6548u,0xbu},
		value<36>{0x20ce6548u,0xbu}, value<36>{0x25824548u,0xbu}, value<36>{0x2a370548u,0xbu}, value<36>{0x2eec6548u,0xbu},
		value<36>{0x33a2c548u,0xbu}, value<36>{0x3859e548u,0xbu}, value<36>{0x3d11c548u,0xbu}, value<36>{0x41ca8548u,0xbu},
		value<36>{0x46842548u,0xbu}, value<36>{0x4b3e8548u,0xbu}, value<36>{0x4ff9a548u,0xbu}, value<36>{0x54b5c548u,0xbu},
		value<36>{0x59728548u,0xbu}, value<36>{0x5e304548u,0xbu}, value<36>{0x62eec548u,0xbu}, value<36>{0x67ae0548u,0xbu},
		value<36>{0x6c6e2548u,0xbu}, value<36>{0x712f2548u,0xbu}, value<36>{0x75f0e548u,0xbu}, value<36>{0x7ab38548u,0xbu},
		value<36>{0x7f770548u,0xbu}, value<36>{0x843b4548u,0xbu}, value<36>{0x89004548u,0xbu}, value<36>{0x8dc64548u,0xbu},
		value<36>{0x928d0548u,0xbu}, value<36>{0x97548548u,0xbu}, value<36>{0x9c1ce548u,0xbu}, value<36>{0xa0e62548u,0xbu},
		value<36>{0xa5b04548u,0xbu}, value<36>{0xaa7b2548u,0xbu}, value<36>{0xaf46c548u,0xbu}, value<36>{0xb4136548u,0xbu},
		value<36>{0xb8e0c548u,0xbu}, value<36>{0xbdaee548u,0xbu}, value<36>{0xc27e0548u,0xbu}, value<36>{0xc74de54au,0xbu},
		value<36>{0xcc1ea54au,0xbu}, value<36>{0xd0f0254au,0xbu}, value<36>{0xd5c2854au,0xbu}, value<36>{0xda95c54au,0xbu},
		value<36>{0xdf69c54au,0xbu}, value<36>{0xe43ea54au,0xbu}, value<36>{0xe914654au,0xbu}, value<36>{0xedeb054au,0xbu},
		value<36>{0xf2c2654au,0xbu}, value<36>{0xf79aa54au,0xbu}, value<36>{0xfc73c54au,0xbu}, value<36>{0x014da54au,0xcu},
		value<36>{0x0628654au,0xcu}, value<36>{0x0b04054au,0xcu}, value<36>{0x0fe0654au,0xcu}, value<36>{0x14bdc54au,0xcu},
		value<36>{0x199be54au,0xcu}, value<36>{0x1e7ae54au,0xcu}, value<36>{0x235aa54au,0xcu}, value<36>{0x283b654au,0xcu},
		value<36>{0x2d1ce54au,0xcu}, value<36>{0x31ff454au,0xcu}, value<36>{0x36e2654au,0xcu}, value<36>{0x3bc6854au,0xcu},
		value<36>{0x40ab654au,0xcu}, value<36>{0x4591254au,0xcu}, value<36>{0x4a77c54au,0xcu}, value<36>{0x4f5f254cu,0xcu},
		value<36>{0x5447854cu,0xcu}, value<36>{0x5930a54cu,0xcu}, value<36>{0x5e1aa54cu,0xcu}, value<36>{0x6305854cu,0xcu},
		value<36>{0x67f1254cu,0xcu}, value<36>{0x6cddc54cu,0xcu}, value<36>{0x71cb254cu,0xcu}, value<36>{0x76b9654cu,0xcu},
		value<36>{0x7ba8854cu,0xcu}, value<36>{0x8098854cu,0xcu}, value<36>{0x8589654cu,0xcu}, value<36>{0x8a7b054cu,0xcu},
		value<36>{0x8f6da54cu,0xcu}, value<36>{0x9461054eu,0xcu}, value<36>{0x9955454eu,0xcu}, value<36>{0x9e4a654eu,0xcu},
		value<36>{0xa340654eu,0xcu}, value<36>{0xa837254eu,0xcu}, value<36>{0xad2ee54eu,0xcu}, value<36>{0xb227854eu,0xcu},
		value<36>{0xb720e550u,0xcu}, value<36>{0xbc1b2550u,0xcu}, value<36>{0xc1164550u,0xcu}, value<36>{0xc6124550u,0xcu},
		value<36>{0xcb0f2552u,0xcu}, value<36>{0xd00ce554u,0xcu}, value<36>{0xd50b8556u,0xcu}, value<36>{0xda0b0538u,0xcu},
		value<36>{0xdf0b6534u,0xcu}, value<36>{0xe40c8532u,0xcu}, value<36>{0xe90ea532u,0xcu}, value<36>{0xee118530u,0xcu},
		value<36>{0xf3156530u,0xcu}, value<36>{0xf81a0530u,0xcu}, value<36>{0xfd1fa52eu,0xcu}, value<36>{0x0226052eu,0xdu},
		value<36>{0x072d452eu,0xdu}, value<36>{0x0c35852eu,0xdu}, value<36>{0x113e852eu,0xdu}, value<36>{0x1648652eu,0xdu},
		value<36>{0x1b53252eu,0xdu}, value<36>{0x205ee52cu,0xdu}, value<36>{0x256b652cu,0xdu}, value<36>{0x2a78c52cu,0xdu},
		value<36>{0x2f87052cu,0xdu}, value<36>{0x3496252cu,0xdu}, value<36>{0x39a6452cu,0xdu}, value<36>{0x3eb7252cu,0xdu},
		value<36>{0x43c8e52cu,0xdu}, value<36>{0x48dba52cu,0xdu}, value<36>{0x4def252cu,0xdu}, value<36>{0x5303852cu,0xdu},
		value<36>{0x5818e52cu,0xdu}, value<36>{0x5d2f052cu,0xdu}, value<36>{0x6246252cu,0xdu}, value<36>{0x675e252au,0xdu},
		value<36>{0x6c76e52au,0xdu}, value<36>{0x7190a52au,0xdu}, value<36>{0x76ab452au,0xdu}, value<36>{0x7bc6c52au,0xdu},
		value<36>{0x80e3252au,0xdu}, value<36>{0x8600652au,0xdu}, value<36>{0x8b1e852au,0xdu}, value<36>{0x903d852au,0xdu},
		value<36>{0x955d852au,0xdu}, value<36>{0x9a7e452au,0xdu}, value<36>{0x9fa0052au,0xdu}, value<36>{0xa4c2852au,0xdu},
		value<36>{0xa9e6052au,0xdu}, value<36>{0xaf0a652au,0xdu}, value<36>{0xb42fa52au,0xdu}, value<36>{0xb955c52au,0xdu},
		value<36>{0xbe7ce52au,0xdu}, value<36>{0xc3a4c52au,0xdu}, value<36>{0xc8cda52au,0xdu}, value<36>{0xcdf7652au,0xdu},
		value<36>{0xd322052au,0xdu}, value<36>{0xd84d852au,0xdu}, value<36>{0xdd79e52au,0xdu}, value<36>{0xe2a7252au,0xdu},
		value<36>{0xe7d5652au,0xdu}, value<36>{0xed048528u,0xdu}, value<36>{0xf2348528u,0xdu}, value<36>{0xf7656528u,0xdu},
		value<36>{0xfc974528u,0xdu}, value<36>{0x01c9e528u,0xeu}, value<36>{0x06fd8528u,0xeu}, value<36>{0x0c320528u,0xeu},
		value<36>{0x11676528u,0xeu}, value<36>{0x169dc528u,0xeu}, value<36>{0x1bd50528u,0xeu}, value<36>{0x210d0528u,0xeu},
		value<36>{0x26462528u,0xeu}, value<36>{0x2b800528u,0xeu}, value<36>{0x30bae528u,0xeu}, value<36>{0x35f6a528u,0xeu},
		value<36>{0x3b334528u,0xeu}, value<36>{0x4070c528u,0xeu}, value<36>{0x45af4528u,0xeu}, value<36>{0x4aeea528u,0xeu},
		value<36>{0x502ee528u,0xeu}, value<36>{0x55702528u,0xeu}, value<36>{0x5ab24528u,0xeu}, value<36>{0x5ff54528u,0xeu},
		value<36>{0x65392528u,0xeu}, value<36>{0x6a7e0528u,0xeu}, value<36>{0x6fc3c528u,0xeu}, value<36>{0x750a6528u,0xeu},
		value<36>{0x7a520528u,0xeu}, value<36>{0x7f9a8528u,0xeu}, value<36>{0x84e3e528u,0xeu}, value<36>{0x8a2e4528u,0xeu},
		value<36>{0x8f798528u,0xeu}, value<36>{0x94c5a528u,0xeu}, value<36>{0x9a12c528u,0xeu}, value<36>{0x9f60c528u,0xeu},
		value<36>{0xa4afa528u,0xeu}, value<36>{0xa9ff8528u,0xeu}, value<36>{0xaf504528u,0xeu}, value<36>{0xb4a1e528u,0xeu},
		value<36>{0xb9f48528u,0xeu}, value<36>{0xbf480528u,0xeu}, value<36>{0xc49c8528u,0xeu}, value<36>{0xc9f1e528u,0xeu},
		value<36>{0xcf482528u,0xeu}, value<36>{0xd49f6528u,0xeu}, value<36>{0xd9f78528u,0xeu}, value<36>{0xdf50a528u,0xeu},
		value<36>{0xe4aaa528u,0xeu}, value<36>{0xea05a528u,0xeu}, value<36>{0xef616528u,0xeu}, value<36>{0xf4be4528u,0xeu},
		value<36>{0xfa1be528u,0xeu}, value<36>{0xff7aa528u,0xeu}, value<36>{0x04da24c6u,0xfu}, value<36>{0x0a3aa4c6u,0xfu},
		value<36>{0x0f9c24c6u,0xfu}, value<36>{0x14fe84c6u,0xfu}, value<36>{0x1a61c4c6u,0xfu}, value<36>{0x1fc604c6u,0xfu},
		value<36>{0x252b44c6u,0xfu}, value<36>{0x2a9164c6u,0xfu}, value<36>{0x2ff864c6u,0xfu}, value<36>{0x356064c6u,0xfu},
		value<36>{0x3ac944c6u,0xfu}, value<36>{0x403324c6u,0xfu}, value<36>{0x459e04c6u,0xfu}, value<36>{0x4b09a4c6u,0xfu},
		value<36>{0x507664c6u,0xfu}, value<36>{0x55e404c6u,0xfu}, value<36>{0x5b5284c6u,0xfu}, value<36>{0x60c204c6u,0xfu},
		value<36>{0x663284c6u,0xfu}, value<36>{0x6ba3e4c6u,0xfu}, value<36>{0x711644c6u,0xfu}, value<36>{0x768984c6u,0xfu},
		value<36>{0x7bfda4c6u,0xfu}, value<36>{0x8172e4c6u,0xfu}, value<36>{0x86e904c6u,0xfu}, value<36>{0x8c6004c6u,0xfu},
		value<36>{0x91d804c6u,0xfu}, value<36>{0x975104c6u,0xfu}, value<36>{0x9ccae4c6u,0xfu}, value<36>{0xa245c4c6u,0xfu},
		value<36>{0xa7c184c6u,0xfu}, value<36>{0xad3e44c6u,0xfu}, value<36>{0xb2bc04c6u,0xfu}, value<36>{0xb83aa4c6u,0xfu},
		value<36>{0xbdba44c6u,0xfu}, value<36>{0xc33ac4c6u,0xfu}, value<36>{0xc8bc44c6u,0xfu}, value<36>{0xce3ec4c6u,0xfu},
		value<36>{0xd3c224c6u,0xfu}, value<36>{0xd94684c6u,0xfu}, value<36>{0xdecbe4c6u,0xfu}, value<36>{0xe45224c6u,0xfu},
		value<36>{0xe9d964c6u,0xfu}, value<36>{0xef61a4c6u,0xfu}, value<36>{0xf4eac4c6u,0xfu}, value<36>{0xfa74e4c6u,0xfu},
	};
	std::copy(std::begin(mem_init_2), std::end(mem_init_2), &memory_p_exp2__rom.data[0]);
}

bool p_eml__cell__mf::eval(performer *performer) {
	bool converged = true;
	bool posedge_p_clk = this->posedge_p_clk();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:306.17-306.33
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_306_24_le_24_160__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:294.5-313.8
	value<10> i_2_5c_e__norm_5b_9_3a_0_5d_;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:299.17-299.33
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_299_24_eq_24_153__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:295.13-295.30
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:252.26-252.42
	value<8> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_252_24_ternary_24_137__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:215.13-215.31
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_215_24_eq_24_118__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:184.22-184.47
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:181.13-181.36
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:179.39-179.62
	value<10> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_179_24_add_24_108__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175.37-175.96
	value<25> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_175_24_add_24_107__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:142.29-142.37
	value<36> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_142_24_memrd_24_89_24__5c_exp2__rom__DATA;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:122.40-122.67
	value<32> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:83.29-83.37
	value<36> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_83_24_memrd_24_48_24__5c_log2__rom__DATA;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:63.34-63.85
	value<32> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:55.22-55.39
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_55_24_ge_24_15__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:53.22-53.39
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_53_24_ge_24_14__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:51.13-51.25
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:41.20-41.41
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_41_24_or_24_6__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:282.16-282.23
	value<5> p_sum__msb;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:258.17-258.24
	value<27> p_m__sml__g;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:257.17-257.24
	value<27> p_m__big__g;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:256.17-256.22
	value<8> p_ediff;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250.17-250.23
	value<1> p_a__ge__b;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:248.17-248.19
	value<24> p_mB;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:247.17-247.19
	value<8> p_eB;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:246.17-246.19
	value<1> p_sB;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:245.17-245.19
	value<24> p_mA;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:244.17-244.19
	value<8> p_eA;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:243.17-243.19
	value<1> p_sA;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:204.17-204.26
	value<5> p_ln__msb__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:202.17-202.26
	value<32> p_ln__abs__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:201.17-201.26
	value<1> p_ln__neg__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:179.23-179.36
	value<10> p_exp__biased__s2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175.24-175.34
	value<25> p_e__frac__raw;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:170.17-170.20
	value<16> p_et2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:169.17-169.20
	value<16> p_et1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:167.17-167.23
	value<16> p_er__ext;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:164.17-164.22
	value<2> p_e__sg2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:162.17-162.22
	value<2> p_e__sg1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:116.17-116.20
	value<16> p_lt2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:115.17-115.20
	value<16> p_lt1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:113.17-113.23
	value<16> p_lr__ext;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:110.17-110.22
	value<2> p_l__sg2;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:108.17-108.22
	value<2> p_l__sg1;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:49.17-49.28
	value<32> p_a__mag__q23__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:48.17-48.26
	value<32> p_ma__full__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:47.23-47.31
	value<9> p_ea__unb__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:41.10-41.17
	value<1> p_gate0__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:39.17-39.21
	value<23> p_mb__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:38.17-38.21
	value<8> p_eb__0;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:35.17-35.21
	value<8> p_ea__0;
	// connection
	p_ln__neg__s2 = p_ln__b__q23__s2.curr.slice<31>().val();
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:202$ternary$115 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:202$neg$114
	p_ln__abs__s2 = (p_ln__neg__s2 ? neg_s<32>(p_ln__b__q23__s2.curr) : p_ln__b__q23__s2.curr);
	// connection
	p_ea__0 = p_a__in.slice<30,23>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:47.34-47.65
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:47$sub$11
	p_ea__unb__0 = sub_ss<9>(value<1>{0u}.concat(p_ea__0).val(), value<9>{0x7fu});
	// connection
	p_ma__full__0 = value<9>{0x1u}.concat(p_a__in.slice<22,0>()).val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:55.22-55.39
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:55$ge$15
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_55_24_ge_24_15__Y = ge_ss<1>(p_ea__unb__0, value<9>{0u});
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:53.22-53.39
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:53$ge$14
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_53_24_ge_24_14__Y = ge_ss<1>(p_ea__unb__0, value<9>{0x7u});
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:51.13-51.25
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:51$eq$13
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y = logic_not<1>(p_ea__0);
	// connection
	p_er__ext = value<3>{0u}.concat(p_exp2__rem__s2.curr).val();
	// connection
	p_e__sg1 = p_exp2__word__s2.curr.slice<11,10>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:169.23-169.37
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:169$shr$93
	p_et1 = shr_uu<16>(p_er__ext, p_exp2__word__s2.curr.slice<9,7>().val());
	// connection
	p_e__sg2 = p_exp2__word__s2.curr.slice<6,5>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:170.23-170.37
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:170$shr$94
	p_et2 = shr_uu<16>(p_er__ext, p_exp2__word__s2.curr.slice<4,1>().val());
	// connection
	p_lr__ext = value<3>{0u}.concat(p_log2__rem__s1.curr).val();
	// connection
	p_l__sg1 = p_log2__word__s1.curr.slice<11,10>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:115.23-115.37
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:115$shr$52
	p_lt1 = shr_uu<16>(p_lr__ext, p_log2__word__s1.curr.slice<9,7>().val());
	// connection
	p_l__sg2 = p_log2__word__s1.curr.slice<6,5>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:116.23-116.37
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:116$shr$53
	p_lt2 = shr_uu<16>(p_lr__ext, p_log2__word__s1.curr.slice<4,1>().val());
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175$add$107 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:173$ternary$104 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:173$eq$100 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:174$ternary$103 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:174$eq$101 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:174$neg$102 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175$add$106 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:171$ternary$99 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:171$eq$95 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:172$ternary$98 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:172$eq$96 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:172$neg$97 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175$add$105 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:168$ternary$92
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_175_24_add_24_107__Y = add_ss<25>(add_ss<25>(add_ss<25>(value<2>{0u}.concat(p_exp2__word__s2.curr.slice<35,13>()).val(), value<9>{0u}.concat((p_exp2__word__s2.curr.slice<12>().val() ? value<4>{0u}.concat(p_exp2__rem__s2.curr.slice<12,1>()).val() : p_er__ext)).val()), (eq_uu<1>(p_e__sg1, value<2>{0x1u}) ? value<1>{0u}.concat(p_et1).val() : (eq_uu<1>(p_e__sg1, value<2>{0x2u}) ? neg_s<17>(value<1>{0u}.concat(p_et1).val()) : value<17>{0u}))), (eq_uu<1>(p_e__sg2, value<2>{0x1u}) ? value<1>{0u}.concat(p_et2).val() : (eq_uu<1>(p_e__sg2, value<2>{0x2u}) ? neg_s<17>(value<1>{0u}.concat(p_et2).val()) : value<17>{0u})));
	// connection
	p_e__frac__raw = i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_175_24_add_24_107__Y;
	// connection
	p_eB = p_fl__negln__s3.curr.slice<30,23>().val();
	// connection
	p_eA = p_fl__exp__s3.curr.slice<30,23>().val();
	// cells $procmux$367 $procmux$370 $procmux$373 $procmux$376 $procmux$379 $procmux$382 $procmux$385 $procmux$388 $procmux$391 $procmux$394 $procmux$397 $procmux$400 $procmux$403 $procmux$406 $procmux$409 $procmux$412 $procmux$415 $procmux$418 $procmux$421 $procmux$424 $procmux$427 $procmux$430 $procmux$433 $procmux$436 $procmux$439 $procmux$442 $procmux$445
	p_sum__msb = (p_m__sum__s4.curr.slice<27>().val() ? value<5>{0x1bu} : (p_m__sum__s4.curr.slice<26>().val() ? value<5>{0x1au} : (p_m__sum__s4.curr.slice<25>().val() ? value<5>{0x19u} : (p_m__sum__s4.curr.slice<24>().val() ? value<5>{0x18u} : (p_m__sum__s4.curr.slice<23>().val() ? value<5>{0x17u} : (p_m__sum__s4.curr.slice<22>().val() ? value<5>{0x16u} : (p_m__sum__s4.curr.slice<21>().val() ? value<5>{0x15u} : (p_m__sum__s4.curr.slice<20>().val() ? value<5>{0x14u} : (p_m__sum__s4.curr.slice<19>().val() ? value<5>{0x13u} : (p_m__sum__s4.curr.slice<18>().val() ? value<5>{0x12u} : (p_m__sum__s4.curr.slice<17>().val() ? value<5>{0x11u} : (p_m__sum__s4.curr.slice<16>().val() ? value<5>{0x10u} : (p_m__sum__s4.curr.slice<15>().val() ? value<5>{0xfu} : (p_m__sum__s4.curr.slice<14>().val() ? value<5>{0xeu} : (p_m__sum__s4.curr.slice<13>().val() ? value<5>{0xdu} : (p_m__sum__s4.curr.slice<12>().val() ? value<5>{0xcu} : (p_m__sum__s4.curr.slice<11>().val() ? value<5>{0xbu} : (p_m__sum__s4.curr.slice<10>().val() ? value<5>{0xau} : (p_m__sum__s4.curr.slice<9>().val() ? value<5>{0x9u} : (p_m__sum__s4.curr.slice<8>().val() ? value<5>{0x8u} : (p_m__sum__s4.curr.slice<7>().val() ? value<5>{0x7u} : (p_m__sum__s4.curr.slice<6>().val() ? value<5>{0x6u} : (p_m__sum__s4.curr.slice<5>().val() ? value<5>{0x5u} : (p_m__sum__s4.curr.slice<4>().val() ? value<5>{0x4u} : (p_m__sum__s4.curr.slice<3>().val() ? value<5>{0x3u} : (p_m__sum__s4.curr.slice<2>().val() ? value<5>{0x2u} : (p_m__sum__s4.curr.slice<1>().val() ? value<5>{0x1u} : value<5>{0u})))))))))))))))))))))))))));
	// cells $procmux$722 $procmux$719 $procmux$716 $procmux$713 $procmux$710 $procmux$707 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:56$shl$16 $procmux$704 $procmux$701 $procmux$698 $procmux$695 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:57$gt$17 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:58$shr$19 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:58$neg$18
	p_a__mag__q23__0 = (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_53_24_ge_24_14__Y ? value<32>{0x7f000000u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_53_24_ge_24_14__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_55_24_ge_24_15__Y ? shl_uu<32>(p_ma__full__0, p_ea__unb__0.slice<2,0>().val()) : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_53_24_ge_24_14__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_55_24_ge_24_15__Y ? value<32>{0u} : (gt_ss<1>(p_ea__unb__0, value<9>{0x1e8u}) ? shr_uu<32>(p_ma__full__0, neg_u<5>(p_ea__unb__0.slice<4,0>().val())) : value<32>{0u}))))))))));
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:179.39-179.62
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:179$add$108
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_179_24_add_24_108__Y = add_ss<10>(p_exp__ipart__s2.curr, value<10>{0x7fu});
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:299.17-299.33
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:299$eq$153
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_299_24_eq_24_153__Y = eq_uu<1>(p_sum__msb, value<5>{0x1bu});
	// connection
	p_exp__biased__s2 = i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_179_24_add_24_108__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:295.13-295.30
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:295$eq$152
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y = logic_not<1>(p_m__sum__s4.curr);
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:63$ternary$21 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:63$neg$20
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y = (p_a__in.slice<31>().val() ? neg_s<32>(p_a__mag__q23__0) : p_a__mag__q23__0);
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:184.22-184.47
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:184$ge$111
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y = ge_ss<1>(p_exp__biased__s2, value<10>{0xfeu});
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:248$ternary$130 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:248$eq$129
	p_mB = (logic_not<1>(p_eB) ? value<24>{0u} : value<1>{0x1u}.concat(p_fl__negln__s3.curr.slice<22,0>()).val());
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:245$ternary$128 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:245$eq$127
	p_mA = (logic_not<1>(p_eA) ? value<24>{0u} : value<1>{0x1u}.concat(p_fl__exp__s3.curr.slice<22,0>()).val());
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:181.13-181.36
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:181$le$110
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y = le_ss<1>(p_exp__biased__s2, value<10>{0u});
	// cells $procmux$349 $procmux$346 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:301$add$155 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:304$sub$159 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:304$sub$158
	i_2_5c_e__norm_5b_9_3a_0_5d_ = (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y ? value<10>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_299_24_eq_24_153__Y ? add_ss<10>(value<2>{0u}.concat(p_e__big__s4.curr).val(), value<10>{0x1u}) : sub_ss<10>(value<2>{0u}.concat(p_e__big__s4.curr).val(), value<5>{0u}.concat(sub_uu<5>(value<5>{0x1au}, p_sum__msb)).val())));
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:122$add$68 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121$add$66 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:119$ternary$63 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:119$eq$59 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$ternary$62 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$eq$60 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$neg$61 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121$add$65 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:117$ternary$58 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:117$eq$54 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$ternary$57 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$eq$55 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$neg$56 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121$add$64 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:114$ternary$51
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y = add_ss<32>(p_eb__unb__s1.curr.concat(value<23>{0u}).val(), add_ss<25>(add_ss<25>(add_ss<25>(value<2>{0u}.concat(p_log2__word__s1.curr.slice<35,13>()).val(), value<9>{0u}.concat((p_log2__word__s1.curr.slice<12>().val() ? value<4>{0u}.concat(p_log2__rem__s1.curr.slice<12,1>()).val() : p_lr__ext)).val()), (eq_uu<1>(p_l__sg1, value<2>{0x1u}) ? value<1>{0u}.concat(p_lt1).val() : (eq_uu<1>(p_l__sg1, value<2>{0x2u}) ? neg_s<17>(value<1>{0u}.concat(p_lt1).val()) : value<17>{0u}))), (eq_uu<1>(p_l__sg2, value<2>{0x1u}) ? value<1>{0u}.concat(p_lt2).val() : (eq_uu<1>(p_l__sg2, value<2>{0x2u}) ? neg_s<17>(value<1>{0u}.concat(p_lt2).val()) : value<17>{0u}))));
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250$logic_or$135 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250$logic_and$134 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250$ge$133 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250$eq$132 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250$gt$131
	p_a__ge__b = logic_or<1>(gt_uu<1>(p_eA, p_eB), logic_and<1>(eq_uu<1>(p_eA, p_eB), ge_uu<1>(p_mA, p_mB)));
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:306.17-306.33
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:306$le$160
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_306_24_le_24_160__Y = le_ss<1>(i_2_5c_e__norm_5b_9_3a_0_5d_, value<10>{0u});
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:252.26-252.42
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:252$ternary$137
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_252_24_ternary_24_137__Y = (p_a__ge__b ? p_eA : p_eB);
	// cells $procmux$497 $procmux$500 $procmux$503 $procmux$506 $procmux$509 $procmux$512 $procmux$515 $procmux$518 $procmux$521 $procmux$524 $procmux$527 $procmux$530 $procmux$533 $procmux$536 $procmux$539 $procmux$542 $procmux$545 $procmux$548 $procmux$551 $procmux$554 $procmux$557 $procmux$560 $procmux$563 $procmux$566 $procmux$569 $procmux$572 $procmux$575 $procmux$578 $procmux$581 $procmux$584 $procmux$587
	p_ln__msb__s2 = (p_ln__abs__s2.slice<31>().val() ? value<5>{0x1fu} : (p_ln__abs__s2.slice<30>().val() ? value<5>{0x1eu} : (p_ln__abs__s2.slice<29>().val() ? value<5>{0x1du} : (p_ln__abs__s2.slice<28>().val() ? value<5>{0x1cu} : (p_ln__abs__s2.slice<27>().val() ? value<5>{0x1bu} : (p_ln__abs__s2.slice<26>().val() ? value<5>{0x1au} : (p_ln__abs__s2.slice<25>().val() ? value<5>{0x19u} : (p_ln__abs__s2.slice<24>().val() ? value<5>{0x18u} : (p_ln__abs__s2.slice<23>().val() ? value<5>{0x17u} : (p_ln__abs__s2.slice<22>().val() ? value<5>{0x16u} : (p_ln__abs__s2.slice<21>().val() ? value<5>{0x15u} : (p_ln__abs__s2.slice<20>().val() ? value<5>{0x14u} : (p_ln__abs__s2.slice<19>().val() ? value<5>{0x13u} : (p_ln__abs__s2.slice<18>().val() ? value<5>{0x12u} : (p_ln__abs__s2.slice<17>().val() ? value<5>{0x11u} : (p_ln__abs__s2.slice<16>().val() ? value<5>{0x10u} : (p_ln__abs__s2.slice<15>().val() ? value<5>{0xfu} : (p_ln__abs__s2.slice<14>().val() ? value<5>{0xeu} : (p_ln__abs__s2.slice<13>().val() ? value<5>{0xdu} : (p_ln__abs__s2.slice<12>().val() ? value<5>{0xcu} : (p_ln__abs__s2.slice<11>().val() ? value<5>{0xbu} : (p_ln__abs__s2.slice<10>().val() ? value<5>{0xau} : (p_ln__abs__s2.slice<9>().val() ? value<5>{0x9u} : (p_ln__abs__s2.slice<8>().val() ? value<5>{0x8u} : (p_ln__abs__s2.slice<7>().val() ? value<5>{0x7u} : (p_ln__abs__s2.slice<6>().val() ? value<5>{0x6u} : (p_ln__abs__s2.slice<5>().val() ? value<5>{0x5u} : (p_ln__abs__s2.slice<4>().val() ? value<5>{0x4u} : (p_ln__abs__s2.slice<3>().val() ? value<5>{0x3u} : (p_ln__abs__s2.slice<2>().val() ? value<5>{0x2u} : (p_ln__abs__s2.slice<1>().val() ? value<5>{0x1u} : value<5>{0u})))))))))))))))))))))))))))))));
	// connection
	p_eb__0 = p_b__in.slice<30,23>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:215.13-215.31
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:215$eq$118
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_215_24_eq_24_118__Y = logic_not<1>(p_ln__abs__s2);
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:256$sub$141 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:254$ternary$139
	p_ediff = sub_uu<8>(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_252_24_ternary_24_137__Y, (p_a__ge__b ? p_eB : p_eA));
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:41$or$6 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:41$eq$5
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_41_24_or_24_6__Y = or_uu<1>(p_b__in.slice<31>().val(), logic_not<1>(p_eb__0));
	// connection
	p_sB = p_fl__negln__s3.curr.slice<31>().val();
	// connection
	p_sA = p_fl__exp__s3.curr.slice<31>().val();
	// connection
	p_gate0__0 = i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_41_24_or_24_6__Y;
	// connection
	p_mb__0 = p_b__in.slice<22,0>().val();
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:258$ternary$144 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:258$ge$142 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:258$shr$143 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:255$ternary$140
	p_m__sml__g = (ge_uu<1>(p_ediff, value<8>{0x1bu}) ? value<27>{0u} : shr_uu<27>((p_a__ge__b ? p_mB : p_mA).concat(value<3>{0u}).val(), p_ediff.slice<4,0>().val()));
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:253.26-253.42
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:253$ternary$138
	p_m__big__g = (p_a__ge__b ? p_mA : p_mB).concat(value<3>{0u}).val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:83.29-83.37
	// memory \log2_rom read port 0
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:42.30-42.59
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:42$ternary$7
	auto tmp_0 = memory_index((p_gate0__0 ? value<10>{0u} : p_mb__0.slice<22,13>().val()), 0, 1024);
	CXXRTL_ASSERT(tmp_0.valid && "out of bounds read");
	if(tmp_0.valid) {
		i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_83_24_memrd_24_48_24__5c_log2__rom__DATA = memory_p_log2__rom[tmp_0.index];
	} else {
		i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_83_24_memrd_24_48_24__5c_log2__rom__DATA = value<36> {};
	}
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:142.29-142.37
	// memory \exp2_rom read port 0
	auto tmp_1 = memory_index(p_x__q23__s1.curr.slice<22,13>().val(), 0, 1024);
	CXXRTL_ASSERT(tmp_1.valid && "out of bounds read");
	if(tmp_1.valid) {
		i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_142_24_memrd_24_89_24__5c_exp2__rom__DATA = memory_p_exp2__rom[tmp_1.index];
	} else {
		i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_142_24_memrd_24_89_24__5c_exp2__rom__DATA = value<36> {};
	}
	// cells $procdff$742 $procmux$692
	if (posedge_p_clk) {
		p_log2__word__s1.next = (p_en ? i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_83_24_memrd_24_48_24__5c_log2__rom__DATA : p_log2__word__s1.curr);
	}
	// cells $procdff$741 $procmux$675 $procmux$672
	if (posedge_p_clk) {
		p_gate0__s1.next = (p_rst ? value<1>{0u} : (p_en ? i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_41_24_or_24_6__Y : p_gate0__s1.curr));
	}
	// cells $procdff$740 $procmux$680 $procmux$677 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:44$ternary$10 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:44$sub$9
	if (posedge_p_clk) {
		p_eb__unb__s1.next = (p_rst ? value<9>{0u} : (p_en ? (p_gate0__0 ? value<9>{0x1eau} : sub_ss<9>(value<1>{0u}.concat(p_eb__0).val(), value<9>{0x7fu})) : p_eb__unb__s1.curr));
	}
	// cells $procdff$739 $procmux$685 $procmux$682 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:43$ternary$8
	if (posedge_p_clk) {
		p_log2__rem__s1.next = (p_rst ? value<13>{0u} : (p_en ? (p_gate0__0 ? value<13>{0u} : p_mb__0.slice<12,0>().val()) : p_log2__rem__s1.curr));
	}
	// cells $procdff$738 $procmux$690 $procmux$687 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$46 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$44 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$42 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$40 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$38 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$36 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$34 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$32 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$30 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$28 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$26 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$24
	if (posedge_p_clk) {
		p_x__q23__s1.next = (p_rst ? value<32>{0u} : (p_en ? add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<24>{0u}).val(), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<3>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<22>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<4>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<21>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<5>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<20>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<9>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<16>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<11>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<14>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<13>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<12>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<15>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<10>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<19>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<6>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<20>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<5>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<21>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<4>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<23>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<2>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<24>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<1>{0u}).val()).slice<55,24>().val() : p_x__q23__s1.curr));
	}
	// cells $procdff$737 $procmux$670
	if (posedge_p_clk) {
		p_exp2__word__s2.next = (p_en ? i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_142_24_memrd_24_89_24__5c_exp2__rom__DATA : p_exp2__word__s2.curr);
	}
	// cells $procdff$736 $procmux$653 $procmux$650
	if (posedge_p_clk) {
		p_gate0__s2.next = (p_rst ? value<1>{0u} : (p_en ? p_gate0__s1.curr : p_gate0__s2.curr));
	}
	// cells $procdff$735 $procmux$658 $procmux$655 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$87 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$85 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$83 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$81 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$79 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$77 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$75 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$73 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$71
	if (posedge_p_clk) {
		p_ln__b__q23__s2.next = (p_rst ? value<32>{0u} : (p_en ? add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<2>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<23>{0u}).val(), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<4>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<21>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<5>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<20>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<9>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<16>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<11>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<14>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<12>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<13>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<13>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<12>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<16>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<9>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<21>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<4>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<22>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<3>{0u}).val()).slice<55,24>().val() : p_ln__b__q23__s2.curr));
	}
	// cells $procdff$734 $procmux$663 $procmux$660
	if (posedge_p_clk) {
		p_exp__ipart__s2.next = (p_rst ? value<9>{0u} : (p_en ? p_x__q23__s1.curr.slice<31,23>().val() : p_exp__ipart__s2.curr));
	}
	// cells $procdff$733 $procmux$668 $procmux$665
	if (posedge_p_clk) {
		p_exp2__rem__s2.next = (p_rst ? value<13>{0u} : (p_en ? p_x__q23__s1.curr.slice<12,0>().val() : p_exp2__rem__s2.curr));
	}
	// cells $procdff$732 $procmux$472 $procmux$469
	if (posedge_p_clk) {
		p_gate0__s3.next = (p_rst ? value<1>{0u} : (p_en ? p_gate0__s2.curr : p_gate0__s3.curr));
	}
	// cells $procdff$731 $procmux$477 $procmux$474 $procmux$491 $procmux$488 $procmux$485 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:218$ge$119 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:219$shr$121 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:219$sub$120 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:221$shl$123 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:221$sub$122 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:223$add$124 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:223$not$125
	if (posedge_p_clk) {
		p_fl__negln__s3.next = (p_rst ? value<32>{0u} : (p_en ? (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_215_24_eq_24_118__Y ? value<32>{0u} : not_u<1>(p_ln__neg__s2).concat(add_uu<8>(value<8>{0x68u}, value<3>{0u}.concat(p_ln__msb__s2).val())).concat((i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_215_24_eq_24_118__Y ? value<32>{0u} : (ge_uu<1>(p_ln__msb__s2, value<5>{0x17u}) ? shr_uu<32>(p_ln__abs__s2, sub_uu<5>(p_ln__msb__s2, value<5>{0x17u})) : shl_uu<32>(p_ln__abs__s2, sub_uu<5>(value<5>{0x17u}, p_ln__msb__s2)))).slice<22,0>()).val()) : p_fl__negln__s3.curr));
	}
	// cells $procdff$730 $procmux$482 $procmux$479 $procmux$645 $procmux$636 $procmux$633 $procmux$621 $procmux$618 $procmux$615 $procmux$601 $procmux$598 $procmux$595 $procmux$592 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:190$lt$113 $procmux$648 $procmux$642 $procmux$639 $procmux$630 $procmux$627 $procmux$624 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:188$add$112 $procmux$612 $procmux$609 $procmux$606
	if (posedge_p_clk) {
		p_fl__exp__s3.next = (p_rst ? value<32>{0u} : (p_en ? value<1>{0u}.concat((i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<8>{0x1u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<8>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<8>{0xfeu} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<8>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<8>{0u} : (p_e__frac__raw.slice<23>().val() ? add_uu<8>(p_exp__biased__s2.slice<7,0>().val(), value<8>{0x1u}) : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<8>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<8>{0u} : (p_e__frac__raw.slice<23>().val() ? value<8>{0u} : i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_179_24_add_24_108__Y.slice<7,0>().val())))))))))).concat((i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<23>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<23>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<23>{0x7fffffu} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<23>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<23>{0u} : (p_e__frac__raw.slice<23>().val() ? i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_175_24_add_24_107__Y.slice<22,0>().val() : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<23>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<23>{0u} : (p_e__frac__raw.slice<23>().val() ? value<23>{0u} : (lt_ss<1>(p_e__frac__raw, value<25>{0u}) ? value<23>{0u} : i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_175_24_add_24_107__Y.slice<22,0>().val()))))))))))).val() : p_fl__exp__s3.curr));
	}
	// cells $procdff$729 $procmux$452 $procmux$449
	if (posedge_p_clk) {
		p_gate0__s4.next = (p_rst ? value<1>{0u} : (p_en ? p_gate0__s3.curr : p_gate0__s4.curr));
	}
	// cells $procdff$728 $procmux$457 $procmux$454 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:260$ternary$148 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:259$eq$145 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:260$add$146 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:261$sub$147
	if (posedge_p_clk) {
		p_m__sum__s4.next = (p_rst ? value<28>{0u} : (p_en ? (eq_uu<1>(p_sA, p_sB) ? add_uu<28>(value<1>{0u}.concat(p_m__big__g).val(), value<1>{0u}.concat(p_m__sml__g).val()) : sub_uu<28>(value<1>{0u}.concat(p_m__big__g).val(), value<1>{0u}.concat(p_m__sml__g).val())) : p_m__sum__s4.curr));
	}
	// cells $procdff$727 $procmux$462 $procmux$459
	if (posedge_p_clk) {
		p_e__big__s4.next = (p_rst ? value<8>{0u} : (p_en ? i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_252_24_ternary_24_137__Y : p_e__big__s4.curr));
	}
	// cells $procdff$726 $procmux$467 $procmux$464 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:251$ternary$136
	if (posedge_p_clk) {
		p_s__big__s4.next = (p_rst ? value<1>{0u} : (p_en ? (p_a__ge__b ? p_sA : p_sB) : p_s__big__s4.curr));
	}
	// cells $procdff$725 $procmux$323 $procmux$320
	if (posedge_p_clk) {
		p_gate0__trip__out.next = (p_rst ? value<1>{0u} : (p_en ? p_gate0__s4.curr : p_gate0__trip__out.curr));
	}
	// cells $procdff$724 $procmux$328 $procmux$325 $procmux$358 $procmux$343 $procmux$340 $procmux$337 $procmux$334 $procmux$331 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:308$ge$161 $procmux$355 $procmux$352 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:303$shl$157 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:303$sub$156
	if (posedge_p_clk) {
		p_y__out.next = (p_rst ? value<32>{0u} : (p_en ? (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_306_24_le_24_160__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_306_24_le_24_160__Y ? value<32>{0u} : (ge_ss<1>(i_2_5c_e__norm_5b_9_3a_0_5d_, value<10>{0xffu}) ? p_s__big__s4.curr.concat(value<31>{0x7f7fffffu}).val() : p_s__big__s4.curr.concat(i_2_5c_e__norm_5b_9_3a_0_5d_.slice<7,0>()).concat((i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y ? value<28>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_299_24_eq_24_153__Y ? value<1>{0u}.concat(p_m__sum__s4.curr.slice<27,1>()).val() : shl_uu<28>(p_m__sum__s4.curr, sub_uu<5>(value<5>{0x1au}, p_sum__msb)))).slice<25,3>()).val())))))) : p_y__out.curr));
	}
	return converged;
}

void p_eml__cell__mf::debug_eval() {
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:306.17-306.33
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_306_24_le_24_160__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:294.5-313.8
	value<10> i_2_5c_e__norm_5b_9_3a_0_5d_;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:299.17-299.33
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_299_24_eq_24_153__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:295.13-295.30
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:215.13-215.31
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_215_24_eq_24_118__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:184.22-184.47
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:181.13-181.36
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:179.39-179.62
	value<10> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_179_24_add_24_108__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175.37-175.96
	value<25> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_175_24_add_24_107__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:122.40-122.67
	value<32> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:63.34-63.85
	value<32> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:55.22-55.39
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_55_24_ge_24_15__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:53.22-53.39
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_53_24_ge_24_14__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:51.13-51.25
	value<1> i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y;
	// connection
	p_ln__neg__s2 = p_ln__b__q23__s2.curr.slice<31>().val();
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:202$ternary$115 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:202$neg$114
	p_ln__abs__s2 = (p_ln__neg__s2 ? neg_s<32>(p_ln__b__q23__s2.curr) : p_ln__b__q23__s2.curr);
	// connection
	p_ea__0 = p_a__in.slice<30,23>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:47.34-47.65
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:47$sub$11
	p_ea__unb__0 = sub_ss<9>(value<1>{0u}.concat(p_ea__0).val(), value<9>{0x7fu});
	// connection
	p_ma__0 = p_a__in.slice<22,0>().val();
	// connection
	p_ma__full__0 = value<9>{0x1u}.concat(p_ma__0).val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:55.22-55.39
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:55$ge$15
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_55_24_ge_24_15__Y = ge_ss<1>(p_ea__unb__0, value<9>{0u});
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:53.22-53.39
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:53$ge$14
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_53_24_ge_24_14__Y = ge_ss<1>(p_ea__unb__0, value<9>{0x7u});
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:51.13-51.25
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:51$eq$13
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y = logic_not<1>(p_ea__0);
	// connection
	p_er__ext = value<3>{0u}.concat(p_exp2__rem__s2.curr).val();
	// connection
	p_e__s1 = p_exp2__word__s2.curr.slice<9,7>().val();
	// connection
	p_e__s2 = p_exp2__word__s2.curr.slice<4,1>().val();
	// connection
	p_e__sg1 = p_exp2__word__s2.curr.slice<11,10>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:169.23-169.37
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:169$shr$93
	p_et1 = shr_uu<16>(p_er__ext, p_e__s1);
	// connection
	p_e__s0 = p_exp2__word__s2.curr.slice<12>().val();
	// connection
	p_e__sg2 = p_exp2__word__s2.curr.slice<6,5>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:170.23-170.37
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:170$shr$94
	p_et2 = shr_uu<16>(p_er__ext, p_e__s2);
	// connection
	p_lr__ext = value<3>{0u}.concat(p_log2__rem__s1.curr).val();
	// connection
	p_l__s1 = p_log2__word__s1.curr.slice<9,7>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:168.23-168.52
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:168$ternary$92
	p_et0 = (p_e__s0 ? value<4>{0u}.concat(p_exp2__rem__s2.curr.slice<12,1>()).val() : p_er__ext);
	// connection
	p_e__y0 = p_exp2__word__s2.curr.slice<35,13>().val();
	// connection
	p_l__s2 = p_log2__word__s1.curr.slice<4,1>().val();
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:171$ternary$99 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:171$eq$95 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:172$ternary$98 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:172$eq$96 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:172$neg$97
	p_e__d1 = (eq_uu<1>(p_e__sg1, value<2>{0x1u}) ? value<1>{0u}.concat(p_et1).val() : (eq_uu<1>(p_e__sg1, value<2>{0x2u}) ? neg_s<17>(value<1>{0u}.concat(p_et1).val()) : value<17>{0u}));
	// connection
	p_l__sg1 = p_log2__word__s1.curr.slice<11,10>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:115.23-115.37
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:115$shr$52
	p_lt1 = shr_uu<16>(p_lr__ext, p_l__s1);
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:173$ternary$104 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:173$eq$100 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:174$ternary$103 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:174$eq$101 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:174$neg$102
	p_e__d2 = (eq_uu<1>(p_e__sg2, value<2>{0x1u}) ? value<1>{0u}.concat(p_et2).val() : (eq_uu<1>(p_e__sg2, value<2>{0x2u}) ? neg_s<17>(value<1>{0u}.concat(p_et2).val()) : value<17>{0u}));
	// connection
	p_l__s0 = p_log2__word__s1.curr.slice<12>().val();
	// connection
	p_l__sg2 = p_log2__word__s1.curr.slice<6,5>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:116.23-116.37
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:116$shr$53
	p_lt2 = shr_uu<16>(p_lr__ext, p_l__s2);
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175$add$107 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:173$ternary$104 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:173$eq$100 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:174$ternary$103 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:174$eq$101 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:174$neg$102 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175$add$106 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:171$ternary$99 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:171$eq$95 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:172$ternary$98 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:172$eq$96 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:172$neg$97 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175$add$105 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:168$ternary$92
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_175_24_add_24_107__Y = add_ss<25>(add_ss<25>(add_ss<25>(value<2>{0u}.concat(p_e__y0).val(), value<9>{0u}.concat(p_et0).val()), p_e__d1), p_e__d2);
	// connection
	p_e__frac__raw = i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_175_24_add_24_107__Y;
	// connection
	p_eB = p_fl__negln__s3.curr.slice<30,23>().val();
	// connection
	p_eA = p_fl__exp__s3.curr.slice<30,23>().val();
	// cells $procmux$367 $procmux$370 $procmux$373 $procmux$376 $procmux$379 $procmux$382 $procmux$385 $procmux$388 $procmux$391 $procmux$394 $procmux$397 $procmux$400 $procmux$403 $procmux$406 $procmux$409 $procmux$412 $procmux$415 $procmux$418 $procmux$421 $procmux$424 $procmux$427 $procmux$430 $procmux$433 $procmux$436 $procmux$439 $procmux$442 $procmux$445
	p_sum__msb = (p_m__sum__s4.curr.slice<27>().val() ? value<5>{0x1bu} : (p_m__sum__s4.curr.slice<26>().val() ? value<5>{0x1au} : (p_m__sum__s4.curr.slice<25>().val() ? value<5>{0x19u} : (p_m__sum__s4.curr.slice<24>().val() ? value<5>{0x18u} : (p_m__sum__s4.curr.slice<23>().val() ? value<5>{0x17u} : (p_m__sum__s4.curr.slice<22>().val() ? value<5>{0x16u} : (p_m__sum__s4.curr.slice<21>().val() ? value<5>{0x15u} : (p_m__sum__s4.curr.slice<20>().val() ? value<5>{0x14u} : (p_m__sum__s4.curr.slice<19>().val() ? value<5>{0x13u} : (p_m__sum__s4.curr.slice<18>().val() ? value<5>{0x12u} : (p_m__sum__s4.curr.slice<17>().val() ? value<5>{0x11u} : (p_m__sum__s4.curr.slice<16>().val() ? value<5>{0x10u} : (p_m__sum__s4.curr.slice<15>().val() ? value<5>{0xfu} : (p_m__sum__s4.curr.slice<14>().val() ? value<5>{0xeu} : (p_m__sum__s4.curr.slice<13>().val() ? value<5>{0xdu} : (p_m__sum__s4.curr.slice<12>().val() ? value<5>{0xcu} : (p_m__sum__s4.curr.slice<11>().val() ? value<5>{0xbu} : (p_m__sum__s4.curr.slice<10>().val() ? value<5>{0xau} : (p_m__sum__s4.curr.slice<9>().val() ? value<5>{0x9u} : (p_m__sum__s4.curr.slice<8>().val() ? value<5>{0x8u} : (p_m__sum__s4.curr.slice<7>().val() ? value<5>{0x7u} : (p_m__sum__s4.curr.slice<6>().val() ? value<5>{0x6u} : (p_m__sum__s4.curr.slice<5>().val() ? value<5>{0x5u} : (p_m__sum__s4.curr.slice<4>().val() ? value<5>{0x4u} : (p_m__sum__s4.curr.slice<3>().val() ? value<5>{0x3u} : (p_m__sum__s4.curr.slice<2>().val() ? value<5>{0x2u} : (p_m__sum__s4.curr.slice<1>().val() ? value<5>{0x1u} : value<5>{0u})))))))))))))))))))))))))));
	// cells $procmux$722 $procmux$719 $procmux$716 $procmux$713 $procmux$710 $procmux$707 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:56$shl$16 $procmux$704 $procmux$701 $procmux$698 $procmux$695 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:57$gt$17 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:58$shr$19 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:58$neg$18
	p_a__mag__q23__0 = (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_53_24_ge_24_14__Y ? value<32>{0x7f000000u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_53_24_ge_24_14__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_55_24_ge_24_15__Y ? shl_uu<32>(p_ma__full__0, p_ea__unb__0.slice<2,0>().val()) : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_51_24_eq_24_13__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_53_24_ge_24_14__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_55_24_ge_24_15__Y ? value<32>{0u} : (gt_ss<1>(p_ea__unb__0, value<9>{0x1e8u}) ? shr_uu<32>(p_ma__full__0, neg_u<5>(p_ea__unb__0.slice<4,0>().val())) : value<32>{0u}))))))))));
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:114.23-114.52
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:114$ternary$51
	p_lt0 = (p_l__s0 ? value<4>{0u}.concat(p_log2__rem__s1.curr.slice<12,1>()).val() : p_lr__ext);
	// connection
	p_l__y0 = p_log2__word__s1.curr.slice<35,13>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:179.39-179.62
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:179$add$108
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_179_24_add_24_108__Y = add_ss<10>(p_exp__ipart__s2.curr, value<10>{0x7fu});
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:299.17-299.33
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:299$eq$153
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_299_24_eq_24_153__Y = eq_uu<1>(p_sum__msb, value<5>{0x1bu});
	// connection
	p_sa__0 = p_a__in.slice<31>().val();
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:117$ternary$58 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:117$eq$54 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$ternary$57 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$eq$55 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$neg$56
	p_l__d1 = (eq_uu<1>(p_l__sg1, value<2>{0x1u}) ? value<1>{0u}.concat(p_lt1).val() : (eq_uu<1>(p_l__sg1, value<2>{0x2u}) ? neg_s<17>(value<1>{0u}.concat(p_lt1).val()) : value<17>{0u}));
	// connection
	p_exp__biased__s2 = i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_179_24_add_24_108__Y;
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:295.13-295.30
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:295$eq$152
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y = logic_not<1>(p_m__sum__s4.curr);
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:63$ternary$21 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:63$neg$20
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y = (p_sa__0 ? neg_s<32>(p_a__mag__q23__0) : p_a__mag__q23__0);
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:119$ternary$63 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:119$eq$59 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$ternary$62 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$eq$60 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$neg$61
	p_l__d2 = (eq_uu<1>(p_l__sg2, value<2>{0x1u}) ? value<1>{0u}.concat(p_lt2).val() : (eq_uu<1>(p_l__sg2, value<2>{0x2u}) ? neg_s<17>(value<1>{0u}.concat(p_lt2).val()) : value<17>{0u}));
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:184.22-184.47
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:184$ge$111
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y = ge_ss<1>(p_exp__biased__s2, value<10>{0xfeu});
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:248$ternary$130 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:248$eq$129
	p_mB = (logic_not<1>(p_eB) ? value<24>{0u} : value<1>{0x1u}.concat(p_fl__negln__s3.curr.slice<22,0>()).val());
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:245$ternary$128 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:245$eq$127
	p_mA = (logic_not<1>(p_eA) ? value<24>{0u} : value<1>{0x1u}.concat(p_fl__exp__s3.curr.slice<22,0>()).val());
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:181.13-181.36
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:181$le$110
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y = le_ss<1>(p_exp__biased__s2, value<10>{0u});
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121$add$66 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:119$ternary$63 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:119$eq$59 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$ternary$62 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$eq$60 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$neg$61 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121$add$65 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:117$ternary$58 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:117$eq$54 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$ternary$57 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$eq$55 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$neg$56 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121$add$64 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:114$ternary$51
	p_l__frac = add_ss<25>(add_ss<25>(add_ss<25>(value<2>{0u}.concat(p_l__y0).val(), value<9>{0u}.concat(p_lt0).val()), p_l__d1), p_l__d2);
	// cells $procmux$349 $procmux$346 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:301$add$155 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:304$sub$159 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:304$sub$158
	i_2_5c_e__norm_5b_9_3a_0_5d_ = (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y ? value<10>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_299_24_eq_24_153__Y ? add_ss<10>(value<2>{0u}.concat(p_e__big__s4.curr).val(), value<10>{0x1u}) : sub_ss<10>(value<2>{0u}.concat(p_e__big__s4.curr).val(), value<5>{0u}.concat(sub_uu<5>(value<5>{0x1au}, p_sum__msb)).val())));
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:122$add$68 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121$add$66 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:119$ternary$63 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:119$eq$59 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$ternary$62 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$eq$60 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:120$neg$61 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121$add$65 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:117$ternary$58 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:117$eq$54 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$ternary$57 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$eq$55 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:118$neg$56 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121$add$64 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:114$ternary$51
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y = add_ss<32>(p_eb__unb__s1.curr.concat(value<23>{0u}).val(), p_l__frac);
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250$logic_or$135 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250$logic_and$134 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250$ge$133 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250$eq$132 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250$gt$131
	p_a__ge__b = logic_or<1>(gt_uu<1>(p_eA, p_eB), logic_and<1>(eq_uu<1>(p_eA, p_eB), ge_uu<1>(p_mA, p_mB)));
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:306.17-306.33
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:306$le$160
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_306_24_le_24_160__Y = le_ss<1>(i_2_5c_e__norm_5b_9_3a_0_5d_, value<10>{0u});
	// cells $procmux$497 $procmux$500 $procmux$503 $procmux$506 $procmux$509 $procmux$512 $procmux$515 $procmux$518 $procmux$521 $procmux$524 $procmux$527 $procmux$530 $procmux$533 $procmux$536 $procmux$539 $procmux$542 $procmux$545 $procmux$548 $procmux$551 $procmux$554 $procmux$557 $procmux$560 $procmux$563 $procmux$566 $procmux$569 $procmux$572 $procmux$575 $procmux$578 $procmux$581 $procmux$584 $procmux$587
	p_ln__msb__s2 = (p_ln__abs__s2.slice<31>().val() ? value<5>{0x1fu} : (p_ln__abs__s2.slice<30>().val() ? value<5>{0x1eu} : (p_ln__abs__s2.slice<29>().val() ? value<5>{0x1du} : (p_ln__abs__s2.slice<28>().val() ? value<5>{0x1cu} : (p_ln__abs__s2.slice<27>().val() ? value<5>{0x1bu} : (p_ln__abs__s2.slice<26>().val() ? value<5>{0x1au} : (p_ln__abs__s2.slice<25>().val() ? value<5>{0x19u} : (p_ln__abs__s2.slice<24>().val() ? value<5>{0x18u} : (p_ln__abs__s2.slice<23>().val() ? value<5>{0x17u} : (p_ln__abs__s2.slice<22>().val() ? value<5>{0x16u} : (p_ln__abs__s2.slice<21>().val() ? value<5>{0x15u} : (p_ln__abs__s2.slice<20>().val() ? value<5>{0x14u} : (p_ln__abs__s2.slice<19>().val() ? value<5>{0x13u} : (p_ln__abs__s2.slice<18>().val() ? value<5>{0x12u} : (p_ln__abs__s2.slice<17>().val() ? value<5>{0x11u} : (p_ln__abs__s2.slice<16>().val() ? value<5>{0x10u} : (p_ln__abs__s2.slice<15>().val() ? value<5>{0xfu} : (p_ln__abs__s2.slice<14>().val() ? value<5>{0xeu} : (p_ln__abs__s2.slice<13>().val() ? value<5>{0xdu} : (p_ln__abs__s2.slice<12>().val() ? value<5>{0xcu} : (p_ln__abs__s2.slice<11>().val() ? value<5>{0xbu} : (p_ln__abs__s2.slice<10>().val() ? value<5>{0xau} : (p_ln__abs__s2.slice<9>().val() ? value<5>{0x9u} : (p_ln__abs__s2.slice<8>().val() ? value<5>{0x8u} : (p_ln__abs__s2.slice<7>().val() ? value<5>{0x7u} : (p_ln__abs__s2.slice<6>().val() ? value<5>{0x6u} : (p_ln__abs__s2.slice<5>().val() ? value<5>{0x5u} : (p_ln__abs__s2.slice<4>().val() ? value<5>{0x4u} : (p_ln__abs__s2.slice<3>().val() ? value<5>{0x3u} : (p_ln__abs__s2.slice<2>().val() ? value<5>{0x2u} : (p_ln__abs__s2.slice<1>().val() ? value<5>{0x1u} : value<5>{0u})))))))))))))))))))))))))))))));
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:254.26-254.42
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:254$ternary$139
	p_e__sml = (p_a__ge__b ? p_eB : p_eA);
	// connection
	p_e__big = (p_a__ge__b ? p_eA : p_eB);
	// connection
	p_eb__0 = p_b__in.slice<30,23>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:215.13-215.31
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:215$eq$118
	i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_215_24_eq_24_118__Y = logic_not<1>(p_ln__abs__s2);
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:256$sub$141 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:254$ternary$139
	p_ediff = sub_uu<8>(p_e__big, p_e__sml);
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:255.26-255.42
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:255$ternary$140
	p_m__sml = (p_a__ge__b ? p_mB : p_mA);
	// connection
	p_sb__0 = p_b__in.slice<31>().val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:253.26-253.42
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:253$ternary$138
	p_m__big = (p_a__ge__b ? p_mA : p_mB);
	// connection
	p_sB = p_fl__negln__s3.curr.slice<31>().val();
	// connection
	p_sA = p_fl__exp__s3.curr.slice<31>().val();
	// connection
	p_gate0__0 = or_uu<1>(p_sb__0, logic_not<1>(p_eb__0));
	// connection
	p_mb__0 = p_b__in.slice<22,0>().val();
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:258$ternary$144 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:258$ge$142 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:258$shr$143 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:255$ternary$140
	p_m__sml__g = (ge_uu<1>(p_ediff, value<8>{0x1bu}) ? value<27>{0u} : shr_uu<27>(p_m__sml.concat(value<3>{0u}).val(), p_ediff.slice<4,0>().val()));
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:253.26-253.42
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:253$ternary$138
	p_m__big__g = p_m__big.concat(value<3>{0u}).val();
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:259.30-259.38
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:259$eq$145
	p_same__sign = eq_uu<1>(p_sA, p_sB);
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:42.30-42.59
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:42$ternary$7
	p_log2__idx__0 = (p_gate0__0 ? value<10>{0u} : p_mb__0.slice<22,13>().val());
	// connection
	p_exp2__idx__s1 = p_x__q23__s1.curr.slice<22,13>().val();
	// cells $procmux$491 $procmux$488 $procmux$485 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:218$ge$119 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:219$shr$121 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:219$sub$120 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:221$shl$123 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:221$sub$122 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:223$add$124 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:223$not$125
	p_fl__negln__s2 = (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_215_24_eq_24_118__Y ? value<32>{0u} : not_u<1>(p_ln__neg__s2).concat(add_uu<8>(value<8>{0x68u}, value<3>{0u}.concat(p_ln__msb__s2).val())).concat((i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_215_24_eq_24_118__Y ? value<32>{0u} : (ge_uu<1>(p_ln__msb__s2, value<5>{0x17u}) ? shr_uu<32>(p_ln__abs__s2, sub_uu<5>(p_ln__msb__s2, value<5>{0x17u})) : shl_uu<32>(p_ln__abs__s2, sub_uu<5>(value<5>{0x17u}, p_ln__msb__s2)))).slice<22,0>()).val());
	// cells $procmux$645 $procmux$636 $procmux$633 $procmux$621 $procmux$618 $procmux$615 $procmux$601 $procmux$598 $procmux$595 $procmux$592 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:190$lt$113
	p_exp__m__s2 = (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<23>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<23>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<23>{0x7fffffu} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<23>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<23>{0u} : (p_e__frac__raw.slice<23>().val() ? i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_175_24_add_24_107__Y.slice<22,0>().val() : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<23>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<23>{0u} : (p_e__frac__raw.slice<23>().val() ? value<23>{0u} : (lt_ss<1>(p_e__frac__raw, value<25>{0u}) ? value<23>{0u} : i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_175_24_add_24_107__Y.slice<22,0>().val()))))))))));
	// cells $procmux$648 $procmux$642 $procmux$639 $procmux$630 $procmux$627 $procmux$624 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:188$add$112 $procmux$612 $procmux$609 $procmux$606
	p_exp__e__s2 = (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<8>{0x1u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<8>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<8>{0xfeu} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<8>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<8>{0u} : (p_e__frac__raw.slice<23>().val() ? add_uu<8>(p_exp__biased__s2.slice<7,0>().val(), value<8>{0x1u}) : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_181_24_le_24_110__Y ? value<8>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_184_24_ge_24_111__Y ? value<8>{0u} : (p_e__frac__raw.slice<23>().val() ? value<8>{0u} : i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_179_24_add_24_108__Y.slice<7,0>().val())))))))));
	// cells $procmux$358 $procmux$343 $procmux$340 $procmux$337 $procmux$334 $procmux$331 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:308$ge$161 $procmux$355 $procmux$352 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:303$shl$157 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:303$sub$156
	p_y__next = (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_306_24_le_24_160__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_306_24_le_24_160__Y ? value<32>{0u} : (ge_ss<1>(i_2_5c_e__norm_5b_9_3a_0_5d_, value<10>{0xffu}) ? p_s__big__s4.curr.concat(value<31>{0x7f7fffffu}).val() : p_s__big__s4.curr.concat(i_2_5c_e__norm_5b_9_3a_0_5d_.slice<7,0>()).concat((i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_295_24_eq_24_152__Y ? value<28>{0u} : (i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_299_24_eq_24_153__Y ? value<1>{0u}.concat(p_m__sum__s4.curr.slice<27,1>()).val() : shl_uu<28>(p_m__sum__s4.curr, sub_uu<5>(value<5>{0x1au}, p_sum__msb)))).slice<25,3>()).val()))))));
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$87 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$85 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$83 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$81 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$79 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$77 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$75 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$73 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:128$add$71
	p_ln__prod__s1 = add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<2>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<23>{0u}).val(), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<4>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<21>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<5>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<20>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<9>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<16>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<11>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<14>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<12>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<13>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<13>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<12>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<16>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<9>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<21>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<4>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y.slice<31>().val().repeat<22>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y).concat(value<3>{0u}).val());
	// connection
	p_log2__b__q23__s1 = i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_122_24_add_24_68__Y;
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$46 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$44 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$42 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$40 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$38 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$36 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$34 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$32 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$30 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$28 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$26 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:69$add$24
	p_x__prod__0 = add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(add_ss<57>(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<24>{0u}).val(), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<3>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<22>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<4>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<21>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<5>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<20>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<9>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<16>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<11>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<14>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<13>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<12>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<15>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<10>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<19>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<6>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<20>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<5>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<21>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<4>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<23>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<2>{0u}).val()), i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y.slice<31>().val().repeat<24>().concat(i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y).concat(value<1>{0u}).val());
	// connection
	p_a__q23__0 = i_hardware_2f_eml__fpga_2f_arch__neon__array_2f_eml__neon__simd__cluster_2e_v_3a_63_24_ternary_24_21__Y;
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:260$ternary$148 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:259$eq$145 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:260$add$146 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:261$sub$147
	p_m__sum__s3 = (p_same__sign ? add_uu<28>(value<1>{0u}.concat(p_m__big__g).val(), value<1>{0u}.concat(p_m__sml__g).val()) : sub_uu<28>(value<1>{0u}.concat(p_m__big__g).val(), value<1>{0u}.concat(p_m__sml__g).val()));
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:251.26-251.42
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:251$ternary$136
	p_s__big = (p_a__ge__b ? p_sA : p_sB);
	// cells $procmux$645 $procmux$636 $procmux$633 $procmux$621 $procmux$618 $procmux$615 $procmux$601 $procmux$598 $procmux$595 $procmux$592 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:190$lt$113 $procmux$648 $procmux$642 $procmux$639 $procmux$630 $procmux$627 $procmux$624 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:188$add$112 $procmux$612 $procmux$609 $procmux$606
	p_fl__exp__s2 = value<1>{0u}.concat(p_exp__e__s2).concat(p_exp__m__s2).val();
	// connection
	p_ln__b__q23__s1 = p_ln__prod__s1.slice<55,24>().val();
	// connection
	p_lx = p_log2__b__q23__s1.slice<31>().val().repeat<25>().concat(p_log2__b__q23__s1).val();
	// connection
	p_exp__ipart__s1 = p_x__q23__s1.curr.slice<31,23>().val();
	// connection
	p_exp2__rem__s1 = p_x__q23__s1.curr.slice<12,0>().val();
	// connection
	p_x__q23__0 = p_x__prod__0.slice<55,24>().val();
	// connection
	p_ax = p_a__q23__0.slice<31>().val().repeat<25>().concat(p_a__q23__0).val();
	// cells $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:44$ternary$10 $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:44$sub$9
	p_eb__unb__0 = (p_gate0__0 ? value<9>{0x1eau} : sub_ss<9>(value<1>{0u}.concat(p_eb__0).val(), value<9>{0x7fu}));
	// \src: hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:43.30-43.58
	// cell $hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:43$ternary$8
	p_log2__rem__0 = (p_gate0__0 ? value<13>{0u} : p_mb__0.slice<12,0>().val());
}

CXXRTL_EXTREMELY_COLD
void p_eml__cell__mf::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "eml_cell_mf", metadata_map({
			{ "top", UINT64_C(1) },
			{ "src", "hardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:16.1-324.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		items->add(path, "e_norm", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:293.22-293.28\000", debug_eval_outline, p_e__norm);
		items->add(path, "m_norm", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:292.16-292.22\000", debug_eval_outline, p_m__norm);
		items->add(path, "y_next", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:291.16-291.22\000", debug_eval_outline, p_y__next);
		static const value<32> const_p_si = value<32>{0x1cu};
		items->add(path, "si", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:283.16-283.18\000", const_p_si);
		items->add(path, "sum_msb", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:282.16-282.23\000", debug_eval_outline, p_sum__msb);
		items->add(path, "gate0_s4", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:266.16-266.24\000", p_gate0__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "m_sum_s4", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:265.16-265.24\000", p_m__sum__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "e_big_s4", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:264.16-264.24\000", p_e__big__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s_big_s4", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:263.16-263.24\000", p_s__big__s4, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "m_sum_s3", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:260.17-260.25\000", debug_eval_outline, p_m__sum__s3);
		items->add(path, "same_sign", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:259.17-259.26\000", debug_eval_outline, p_same__sign);
		items->add(path, "m_sml_g", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:258.17-258.24\000", debug_eval_outline, p_m__sml__g);
		items->add(path, "m_big_g", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:257.17-257.24\000", debug_eval_outline, p_m__big__g);
		items->add(path, "ediff", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:256.17-256.22\000", debug_eval_outline, p_ediff);
		items->add(path, "m_sml", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:255.17-255.22\000", debug_eval_outline, p_m__sml);
		items->add(path, "e_sml", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:254.17-254.22\000", debug_eval_outline, p_e__sml);
		items->add(path, "m_big", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:253.17-253.22\000", debug_eval_outline, p_m__big);
		items->add(path, "e_big", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:252.17-252.22\000", debug_eval_outline, p_e__big);
		items->add(path, "s_big", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:251.17-251.22\000", debug_eval_outline, p_s__big);
		items->add(path, "a_ge_b", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:250.17-250.23\000", debug_eval_outline, p_a__ge__b);
		items->add(path, "mB", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:248.17-248.19\000", debug_eval_outline, p_mB);
		items->add(path, "eB", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:247.17-247.19\000", debug_eval_outline, p_eB);
		items->add(path, "sB", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:246.17-246.19\000", debug_eval_outline, p_sB);
		items->add(path, "mA", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:245.17-245.19\000", debug_eval_outline, p_mA);
		items->add(path, "eA", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:244.17-244.19\000", debug_eval_outline, p_eA);
		items->add(path, "sA", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:243.17-243.19\000", debug_eval_outline, p_sA);
		items->add(path, "gate0_s3", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:229.16-229.24\000", p_gate0__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "fl_negln_s3", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:228.16-228.27\000", p_fl__negln__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "fl_exp_s3", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:227.16-227.25\000", p_fl__exp__s3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_norm_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:213.16-213.26\000", debug_eval_outline, p_ln__norm__s2);
		items->add(path, "fl_negln_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:212.16-212.27\000", debug_eval_outline, p_fl__negln__s2);
		static const value<32> const_p_bi = value<32>{0x20u};
		items->add(path, "bi", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:205.17-205.19\000", const_p_bi);
		items->add(path, "ln_msb_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:204.17-204.26\000", debug_eval_outline, p_ln__msb__s2);
		items->add(path, "ln_abs_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:202.17-202.26\000", debug_eval_outline, p_ln__abs__s2);
		items->add(path, "ln_neg_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:201.17-201.26\000", debug_eval_outline, p_ln__neg__s2);
		items->add(path, "fl_exp_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:198.17-198.26\000", debug_eval_outline, p_fl__exp__s2);
		items->add(path, "exp_biased_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:179.23-179.36\000", debug_eval_outline, p_exp__biased__s2);
		items->add(path, "exp_m_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:178.16-178.24\000", debug_eval_outline, p_exp__m__s2);
		items->add(path, "exp_e_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:177.16-177.24\000", debug_eval_outline, p_exp__e__s2);
		items->add(path, "e_frac_raw", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:175.24-175.34\000", debug_eval_outline, p_e__frac__raw);
		items->add(path, "e_d2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:173.24-173.28\000", debug_eval_outline, p_e__d2);
		items->add(path, "e_d1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:171.24-171.28\000", debug_eval_outline, p_e__d1);
		items->add(path, "et2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:170.17-170.20\000", debug_eval_outline, p_et2);
		items->add(path, "et1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:169.17-169.20\000", debug_eval_outline, p_et1);
		items->add(path, "et0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:168.17-168.20\000", debug_eval_outline, p_et0);
		items->add(path, "er_ext", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:167.17-167.23\000", debug_eval_outline, p_er__ext);
		items->add(path, "e_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:165.17-165.21\000", debug_eval_outline, p_e__s2);
		items->add(path, "e_sg2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:164.17-164.22\000", debug_eval_outline, p_e__sg2);
		items->add(path, "e_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:163.17-163.21\000", debug_eval_outline, p_e__s1);
		items->add(path, "e_sg1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:162.17-162.22\000", debug_eval_outline, p_e__sg1);
		items->add(path, "e_s0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:161.17-161.21\000", debug_eval_outline, p_e__s0);
		items->add(path, "e_y0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:160.17-160.21\000", debug_eval_outline, p_e__y0);
		items->add(path, "gate0_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:137.23-137.31\000", p_gate0__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_b_q23_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:136.23-136.34\000", p_ln__b__q23__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "exp_ipart_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:135.23-135.35\000", p_exp__ipart__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "exp2_rem_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:134.23-134.34\000", p_exp2__rem__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "exp2_word_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:133.23-133.35\000", p_exp2__word__s2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_b_q23_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:131.24-131.35\000", debug_eval_outline, p_ln__b__q23__s1);
		items->add(path, "ln_prod_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:127.24-127.34\000", debug_eval_outline, p_ln__prod__s1);
		items->add(path, "lx", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:126.24-126.26\000", debug_eval_outline, p_lx);
		items->add(path, "log2_b_q23_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:122.24-122.37\000", debug_eval_outline, p_log2__b__q23__s1);
		items->add(path, "l_frac", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:121.24-121.30\000", debug_eval_outline, p_l__frac);
		items->add(path, "l_d2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:119.24-119.28\000", debug_eval_outline, p_l__d2);
		items->add(path, "l_d1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:117.24-117.28\000", debug_eval_outline, p_l__d1);
		items->add(path, "lt2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:116.17-116.20\000", debug_eval_outline, p_lt2);
		items->add(path, "lt1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:115.17-115.20\000", debug_eval_outline, p_lt1);
		items->add(path, "lt0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:114.17-114.20\000", debug_eval_outline, p_lt0);
		items->add(path, "lr_ext", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:113.17-113.23\000", debug_eval_outline, p_lr__ext);
		items->add(path, "l_s2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:111.17-111.21\000", debug_eval_outline, p_l__s2);
		items->add(path, "l_sg2", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:110.17-110.22\000", debug_eval_outline, p_l__sg2);
		items->add(path, "l_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:109.17-109.21\000", debug_eval_outline, p_l__s1);
		items->add(path, "l_sg1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:108.17-108.22\000", debug_eval_outline, p_l__sg1);
		items->add(path, "l_s0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:107.17-107.21\000", debug_eval_outline, p_l__s0);
		items->add(path, "l_y0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:106.17-106.21\000", debug_eval_outline, p_l__y0);
		items->add(path, "exp_ipart_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:103.23-103.35\000", debug_eval_outline, p_exp__ipart__s1);
		items->add(path, "exp2_rem_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:102.17-102.28\000", debug_eval_outline, p_exp2__rem__s1);
		items->add(path, "exp2_idx_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:101.17-101.28\000", debug_eval_outline, p_exp2__idx__s1);
		items->add(path, "gate0_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:78.23-78.31\000", p_gate0__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "eb_unb_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:77.23-77.32\000", p_eb__unb__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "log2_rem_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:76.23-76.34\000", p_log2__rem__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "log2_word_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:75.23-75.35\000", p_log2__word__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "x_q23_s1", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:74.23-74.31\000", p_x__q23__s1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "x_q23_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:72.24-72.31\000", debug_eval_outline, p_x__q23__0);
		items->add(path, "x_prod_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:68.24-68.32\000", debug_eval_outline, p_x__prod__0);
		items->add(path, "ax", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:67.24-67.26\000", debug_eval_outline, p_ax);
		items->add(path, "a_q23_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:63.24-63.31\000", debug_eval_outline, p_a__q23__0);
		items->add(path, "a_mag_q23_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:49.17-49.28\000", debug_eval_outline, p_a__mag__q23__0);
		items->add(path, "ma_full_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:48.17-48.26\000", debug_eval_outline, p_ma__full__0);
		items->add(path, "ea_unb_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:47.23-47.31\000", debug_eval_outline, p_ea__unb__0);
		items->add(path, "eb_unb_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:44.23-44.31\000", debug_eval_outline, p_eb__unb__0);
		items->add(path, "log2_rem_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:43.17-43.27\000", debug_eval_outline, p_log2__rem__0);
		items->add(path, "log2_idx_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:42.17-42.27\000", debug_eval_outline, p_log2__idx__0);
		items->add(path, "gate0_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:41.10-41.17\000", debug_eval_outline, p_gate0__0);
		items->add(path, "mb_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:39.17-39.21\000", debug_eval_outline, p_mb__0);
		items->add(path, "eb_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:38.17-38.21\000", debug_eval_outline, p_eb__0);
		items->add(path, "sb_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:37.17-37.21\000", debug_eval_outline, p_sb__0);
		items->add(path, "ma_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:36.17-36.21\000", debug_eval_outline, p_ma__0);
		items->add(path, "ea_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:35.17-35.21\000", debug_eval_outline, p_ea__0);
		items->add(path, "sa_0", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:34.17-34.21\000", debug_eval_outline, p_sa__0);
		items->add(path, "gate0_trip_out", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:23.24-23.38\000", p_gate0__trip__out, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "y_out", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:22.24-22.29\000", p_y__out, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "b_in", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:21.24-21.28\000", p_b__in, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "a_in", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:20.24-20.28\000", p_a__in, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "en", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:19.24-19.26\000", p_en, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rst", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:18.24-18.27\000", p_rst, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:17.24-17.27\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "log2_rom", "rom_style\000sblock\000src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:27.42-27.50\000", memory_p_log2__rom, 0);
		items->add(path, "exp2_rom", "rom_style\000sblock\000src\000shardware/eml_fpga/arch_neon_array/eml_neon_simd_cluster.v:26.42-26.50\000", memory_p_exp2__rom, 0);
	}
}

} // namespace cxxrtl_design

extern "C"
cxxrtl_toplevel cxxrtl_design_create() {
	return new _cxxrtl_toplevel { std::unique_ptr<cxxrtl_design::p_eml__cell__mf>(new cxxrtl_design::p_eml__cell__mf) };
}
