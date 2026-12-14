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

// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:20.1-43.10
struct p_champion__v2__slotbank__ultra : public module {
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:37.13-37.28
	wire<32> i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:37.13-37.28
	wire<32> i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:37.13-37.28
	wire<12> i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:28.24-28.26
	/*output*/ wire<32> p_qb;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:27.24-27.26
	/*output*/ wire<32> p_qa;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:26.24-26.26
	/*input*/ value<32> p_wd;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:25.24-25.26
	/*input*/ value<12> p_rb;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:24.24-24.26
	/*input*/ value<12> p_ra;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:23.24-23.26
	/*input*/ value<12> p_wa;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:22.24-22.26
	/*input*/ value<1> p_we;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:21.24-21.27
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:33.17-33.21
	/*outline*/ value<12> p_addr;
	// \ram_style: ultra
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:32.42-32.45
	memory<32> memory_p_mem { 4032u };

	p_champion__v2__slotbank__ultra(interior) {}
	p_champion__v2__slotbank__ultra() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__DATA.commit(observer)) changed = true;
		if (i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__ADDR.commit(observer)) changed = true;
		if (p_qb.commit(observer)) changed = true;
		if (p_qa.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		if (memory_p_mem.commit(observer)) changed = true;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&p_champion__v2__slotbank__ultra::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_champion__v2__slotbank__ultra

void p_champion__v2__slotbank__ultra::reset() {
}

bool p_champion__v2__slotbank__ultra::eval(performer *performer) {
	bool converged = true;
	bool posedge_p_clk = this->posedge_p_clk();
	value<12> i_procmux_24_4283__Y;
	value<32> i_procmux_24_4280__Y;
	value<32> i_procmux_24_4277__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:41.15-41.18
	value<32> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_41_24_memrd_24_13_24__5c_mem__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:39.19-39.22
	value<32> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_39_24_memrd_24_12_24__5c_mem__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:33.24-33.36
	value<12> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_33_24_ternary_24_4__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:33.24-33.36
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:33$ternary$4
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_33_24_ternary_24_4__Y = (p_we ? p_wa : p_ra);
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:36.13-36.15|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:36.9-40.12
	// cell $procmux$4283
	i_procmux_24_4283__Y = (p_we ? i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_33_24_ternary_24_4__Y : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:36.13-36.15|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:36.9-40.12
	// cell $procmux$4280
	i_procmux_24_4280__Y = (p_we ? p_wd : value<32>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:36.13-36.15|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:36.9-40.12
	// cell $procmux$4277
	i_procmux_24_4277__Y = (p_we ? value<32>{0xffffffffu} : value<32>{0u});
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:39.19-39.22
	// memory \mem read port 0
	auto tmp_0 = memory_index(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_33_24_ternary_24_4__Y, 0, 4032);
	CXXRTL_ASSERT(tmp_0.valid && "out of bounds read");
	if(tmp_0.valid) {
		value<32> tmp_1 = memory_p_mem[tmp_0.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_39_24_memrd_24_12_24__5c_mem__DATA = tmp_1;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_39_24_memrd_24_12_24__5c_mem__DATA = value<32> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:41.15-41.18
	// memory \mem read port 1
	auto tmp_2 = memory_index(p_rb, 0, 4032);
	CXXRTL_ASSERT(tmp_2.valid && "out of bounds read");
	if(tmp_2.valid) {
		value<32> tmp_3 = memory_p_mem[tmp_2.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_41_24_memrd_24_13_24__5c_mem__DATA = tmp_3;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_41_24_memrd_24_13_24__5c_mem__DATA = value<32> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:37.13-37.28
	// memory \mem write port 0
	if (posedge_p_clk) {
		auto tmp_4 = memory_index(i_procmux_24_4283__Y, 0, 4032);
		CXXRTL_ASSERT(tmp_4.valid && "out of bounds write");
		if (tmp_4.valid) {
			memory_p_mem.update(tmp_4.index, i_procmux_24_4280__Y, i_procmux_24_4277__Y, 0);
		}
	}
	// cells $procdff$4740 $procmux$4286
	if (posedge_p_clk) {
		p_qa.next = (p_we ? p_qa.curr : i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_39_24_memrd_24_12_24__5c_mem__DATA);
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:35.5-42.8
	// cell $procdff$4741
	if (posedge_p_clk) {
		p_qb.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_41_24_memrd_24_13_24__5c_mem__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:35.5-42.8
	// cell $procdff$4742
	if (posedge_p_clk) {
		i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__ADDR.next = i_procmux_24_4283__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:35.5-42.8
	// cell $procdff$4743
	if (posedge_p_clk) {
		i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__DATA.next = i_procmux_24_4280__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:35.5-42.8
	// cell $procdff$4744
	if (posedge_p_clk) {
		i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__EN.next = i_procmux_24_4277__Y;
	}
	return converged;
}

void p_champion__v2__slotbank__ultra::debug_eval() {
	// connection
	p_addr = (p_we ? p_wa : p_ra);
}

CXXRTL_EXTREMELY_COLD
void p_champion__v2__slotbank__ultra::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "champion_v2_slotbank_ultra", metadata_map({
			{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:20.1-43.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		items->add(path, "memwr$\\mem$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:37$3_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:37.13-37.28\000", i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\mem$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:37$3_DATA", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:37.13-37.28\000", i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\mem$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:37$3_ADDR", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:37.13-37.28\000", i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_37_24_3__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "addr", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:33.17-33.21\000", debug_eval_outline, p_addr);
		items->add(path, "qb", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:28.24-28.26\000", p_qb, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "qa", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:27.24-27.26\000", p_qa, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "wd", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:26.24-26.26\000", p_wd, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rb", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:25.24-25.26\000", p_rb, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "ra", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:24.24-24.26\000", p_ra, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "wa", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:23.24-23.26\000", p_wa, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "we", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:22.24-22.26\000", p_we, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:21.24-21.27\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "mem", "ram_style\000sultra\000src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:32.42-32.45\000", memory_p_mem, 0);
	}
}

// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:46.1-63.10
struct p_champion__v2__progbank__ultra : public module {
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:58.13-58.26
	wire<27> i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:58.13-58.26
	wire<27> i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:58.13-58.26
	wire<12> i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:55.16-55.18
	wire<27> p_q0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:52.24-52.25
	/*output*/ wire<27> p_q;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:51.24-51.26
	/*input*/ value<27> p_wd;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:50.24-50.26
	/*input*/ value<12> p_ra;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:49.24-49.26
	/*input*/ value<12> p_wa;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:48.24-48.26
	/*input*/ value<1> p_we;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:47.24-47.27
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \cascade_height: 1
	// \ram_style: ultra
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:54.62-54.65
	memory<27> memory_p_mem { 4096u };

	p_champion__v2__progbank__ultra(interior) {}
	p_champion__v2__progbank__ultra() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__DATA.commit(observer)) changed = true;
		if (i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__ADDR.commit(observer)) changed = true;
		if (p_q0.commit(observer)) changed = true;
		if (p_q.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		if (memory_p_mem.commit(observer)) changed = true;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_champion__v2__progbank__ultra

void p_champion__v2__progbank__ultra::reset() {
}

bool p_champion__v2__progbank__ultra::eval(performer *performer) {
	bool converged = true;
	bool posedge_p_clk = this->posedge_p_clk();
	value<12> i_procmux_24_4274__Y;
	value<27> i_procmux_24_4271__Y;
	value<27> i_procmux_24_4268__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:60.15-60.18
	value<27> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_60_24_memrd_24_22_24__5c_mem__DATA;
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:57.13-57.15|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:57.9-59.12
	// cell $procmux$4274
	i_procmux_24_4274__Y = (p_we ? p_wa : value<12>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:57.13-57.15|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:57.9-59.12
	// cell $procmux$4271
	i_procmux_24_4271__Y = (p_we ? p_wd : value<27>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:57.13-57.15|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:57.9-59.12
	// cell $procmux$4268
	i_procmux_24_4268__Y = (p_we ? value<27>{0x7ffffffu} : value<27>{0u});
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:60.15-60.18
	// memory \mem read port 0
	auto tmp_5 = memory_index(p_ra, 0, 4096);
	CXXRTL_ASSERT(tmp_5.valid && "out of bounds read");
	if(tmp_5.valid) {
		value<27> tmp_6 = memory_p_mem[tmp_5.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_60_24_memrd_24_22_24__5c_mem__DATA = tmp_6;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_60_24_memrd_24_22_24__5c_mem__DATA = value<27> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:58.13-58.26
	// memory \mem write port 0
	if (posedge_p_clk) {
		auto tmp_7 = memory_index(i_procmux_24_4274__Y, 0, 4096);
		CXXRTL_ASSERT(tmp_7.valid && "out of bounds write");
		if (tmp_7.valid) {
			memory_p_mem.update(tmp_7.index, i_procmux_24_4271__Y, i_procmux_24_4268__Y, 0);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:56.5-62.8
	// cell $procdff$4735
	if (posedge_p_clk) {
		p_q.next = p_q0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:56.5-62.8
	// cell $procdff$4736
	if (posedge_p_clk) {
		p_q0.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_60_24_memrd_24_22_24__5c_mem__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:56.5-62.8
	// cell $procdff$4737
	if (posedge_p_clk) {
		i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__ADDR.next = i_procmux_24_4274__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:56.5-62.8
	// cell $procdff$4738
	if (posedge_p_clk) {
		i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__DATA.next = i_procmux_24_4271__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:56.5-62.8
	// cell $procdff$4739
	if (posedge_p_clk) {
		i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__EN.next = i_procmux_24_4268__Y;
	}
	return converged;
}

void p_champion__v2__progbank__ultra::debug_eval() {
}

CXXRTL_EXTREMELY_COLD
void p_champion__v2__progbank__ultra::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "champion_v2_progbank_ultra", metadata_map({
			{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:46.1-63.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		items->add(path, "memwr$\\mem$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:58$14_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:58.13-58.26\000", i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\mem$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:58$14_DATA", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:58.13-58.26\000", i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\mem$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:58$14_ADDR", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:58.13-58.26\000", i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_58_24_14__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "q0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:55.16-55.18\000", p_q0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "q", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:52.24-52.25\000", p_q, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "wd", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:51.24-51.26\000", p_wd, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "ra", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:50.24-50.26\000", p_ra, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "wa", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:49.24-49.26\000", p_wa, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "we", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:48.24-48.26\000", p_we, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:47.24-47.27\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "mem", "cascade_height\000i\000\000\000\000\000\000\000\001ram_style\000sultra\000src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:54.62-54.65\000", memory_p_mem, 0);
	}
}

// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:66.1-99.10
struct p_champion__v2__slr__interp : public module {
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:76.22-76.23
	wire<26> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:75.22-75.27
	wire<4> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_digit;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:74.22-74.27
	wire<22> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_slope;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:73.27-73.27
	wire<26> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:76.22-76.23
	wire<26> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:75.22-75.27
	wire<4> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_digit;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:74.22-74.27
	wire<22> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_slope;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:73.27-73.27
	wire<26> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e__24_result;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:76.22-76.23
	wire<26> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_x;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:75.22-75.27
	wire<4> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_digit;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:74.22-74.27
	wire<22> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_slope;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:73.27-73.27
	wire<26> p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e__24_result;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:86.16-86.22
	wire<31> p_anchor;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:85.16-85.20
	wire<35> p_high;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:84.24-84.26
	wire<26> p_g2;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:84.20-84.22
	wire<26> p_g1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:84.16-84.18
	wire<26> p_g0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:71.24-71.29
	/*output*/ wire<32> p_value;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:70.30-70.40
	/*input*/ value<9> p_correction;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:69.24-69.28
	/*input*/ value<13> p_remn;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:68.24-68.31
	/*input*/ value<53> p_word__in;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:67.24-67.27
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:97.17-97.20
	/*outline*/ value<35> p_acc;
	p_champion__v2__slr__interp(interior) {}
	p_champion__v2__slr__interp() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_x.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_digit.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_slope.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e__24_result.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_x.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_digit.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_slope.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e__24_result.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_x.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_digit.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_slope.commit(observer)) changed = true;
		if (p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e__24_result.commit(observer)) changed = true;
		if (p_anchor.commit(observer)) changed = true;
		if (p_high.commit(observer)) changed = true;
		if (p_g2.commit(observer)) changed = true;
		if (p_g1.commit(observer)) changed = true;
		if (p_g0.commit(observer)) changed = true;
		if (p_value.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&p_champion__v2__slr__interp::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_champion__v2__slr__interp

void p_champion__v2__slr__interp::reset() {
}

bool p_champion__v2__slr__interp::eval(performer *performer) {
	bool converged = false;
	bool posedge_p_clk = this->posedge_p_clk();
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4734
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_x.next = value<26>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4733
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_digit.next = value<4>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4732
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_slope.next = value<22>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4731
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e__24_result.next = value<26>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4730
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_x.next = value<26>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4729
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_digit.next = value<4>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4728
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_slope.next = value<22>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4727
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e__24_result.next = value<26>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4726
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_x.next = value<26>{0u};
	}
	// cells $procdff$4718 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$add$48 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:80$add$47 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:80$ternary$46 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:80$ternary$44 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$add$42 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$ternary$41 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$ternary$39
	if (posedge_p_clk) {
		p_g0.next = add_uu<26>(add_uu<26>((p_remn.slice<0>().val() ? value<4>{0u}.concat(p_word__in.slice<21,0>()).val() : value<26>{0u}), (p_remn.slice<1>().val() ? value<3>{0u}.concat(p_word__in.slice<21,0>()).concat(value<1>{0u}).val() : value<26>{0u})), add_uu<26>((p_remn.slice<2>().val() ? value<2>{0u}.concat(p_word__in.slice<21,0>()).concat(value<2>{0u}).val() : value<26>{0u}), (p_remn.slice<3>().val() ? value<1>{0u}.concat(p_word__in.slice<21,0>()).concat(value<3>{0u}).val() : value<26>{0u})));
	}
	// cells $procdff$4719 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$add$58 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:80$add$57 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:80$ternary$56 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:80$ternary$54 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$add$52 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$ternary$51 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$ternary$49
	if (posedge_p_clk) {
		p_g1.next = add_uu<26>(add_uu<26>((p_remn.slice<4>().val() ? value<4>{0u}.concat(p_word__in.slice<21,0>()).val() : value<26>{0u}), (p_remn.slice<5>().val() ? value<3>{0u}.concat(p_word__in.slice<21,0>()).concat(value<1>{0u}).val() : value<26>{0u})), add_uu<26>((p_remn.slice<6>().val() ? value<2>{0u}.concat(p_word__in.slice<21,0>()).concat(value<2>{0u}).val() : value<26>{0u}), (p_remn.slice<7>().val() ? value<1>{0u}.concat(p_word__in.slice<21,0>()).concat(value<3>{0u}).val() : value<26>{0u})));
	}
	// cells $procdff$4720 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$add$68 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:80$add$67 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:80$ternary$66 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:80$ternary$64 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$add$62 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$ternary$61 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:79$ternary$59
	if (posedge_p_clk) {
		p_g2.next = add_uu<26>(add_uu<26>((p_remn.slice<8>().val() ? value<4>{0u}.concat(p_word__in.slice<21,0>()).val() : value<26>{0u}), (p_remn.slice<9>().val() ? value<3>{0u}.concat(p_word__in.slice<21,0>()).concat(value<1>{0u}).val() : value<26>{0u})), add_uu<26>((p_remn.slice<10>().val() ? value<2>{0u}.concat(p_word__in.slice<21,0>()).concat(value<2>{0u}).val() : value<26>{0u}), (p_remn.slice<11>().val() ? value<1>{0u}.concat(p_word__in.slice<21,0>()).concat(value<3>{0u}).val() : value<26>{0u})));
	}
	// cells $procdff$4721 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:92$add$72 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:93$ternary$71 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:93$eq$70 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:92$ternary$69
	if (posedge_p_clk) {
		p_high.next = add_uu<35>((p_remn.slice<12>().val() ? value<1>{0u}.concat(p_word__in.slice<21,0>()).concat(value<12>{0u}).val() : value<35>{0u,0u}), (logic_not<1>(p_remn) ? value<35>{0x1000u,0u} : p_correction.slice<8>().val().repeat<13>().concat(p_correction).concat(value<13>{0x1000u}).val()));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4722
	if (posedge_p_clk) {
		p_anchor.next = p_word__in.slice<52,22>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4723
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e__24_result.next = value<26>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4724
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_slope.next = value<22>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:88.5-95.8
	// cell $procdff$4725
	if (posedge_p_clk) {
		p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_digit.next = value<4>{0u};
	}
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:98$add$76 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:97$add$75 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:97$add$74 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:97$add$73
	p_value.next = add_uu<32>(value<1>{0u}.concat(p_anchor.curr).val(), value<10>{0u}.concat(add_uu<35>(add_uu<35>(p_high.curr, value<1>{0u}.concat(p_g2.curr).concat(value<8>{0u}).val()), add_uu<35>(value<5>{0u}.concat(p_g1.curr).concat(value<4>{0u}).val(), value<9>{0u}.concat(p_g0.curr).val())).slice<34,13>()).val());
	return converged;
}

void p_champion__v2__slr__interp::debug_eval() {
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:97$add$75 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:97$add$74 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:97$add$73
	p_acc = add_uu<35>(add_uu<35>(p_high.curr, value<1>{0u}.concat(p_g2.curr).concat(value<8>{0u}).val()), add_uu<35>(value<5>{0u}.concat(p_g1.curr).concat(value<4>{0u}).val(), value<9>{0u}.concat(p_g0.curr).val()));
}

CXXRTL_EXTREMELY_COLD
void p_champion__v2__slr__interp::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "champion_v2_slr_interp", metadata_map({
			{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:66.1-99.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:91$25.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:76.22-76.23\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:91$25.digit", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:75.22-75.27\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_digit, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:91$25.slope", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:74.22-74.27\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e_slope, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:91$25.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:73.27-73.27\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_91_24_25_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:90$24.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:76.22-76.23\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:90$24.digit", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:75.22-75.27\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_digit, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:90$24.slope", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:74.22-74.27\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e_slope, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:90$24.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:73.27-73.27\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_90_24_24_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:89$23.x", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:76.22-76.23\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_x, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:89$23.digit", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:75.22-75.27\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_digit, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:89$23.slope", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:74.22-74.27\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e_slope, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "group4$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:89$23.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:73.27-73.27\000", p_group4_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_89_24_23_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "acc", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:97.17-97.20\000", debug_eval_outline, p_acc);
		items->add(path, "anchor", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:86.16-86.22\000", p_anchor, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "high", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:85.16-85.20\000", p_high, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "g2", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:84.24-84.26\000", p_g2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "g1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:84.20-84.22\000", p_g1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "g0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:84.16-84.18\000", p_g0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "value", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:71.24-71.29\000", p_value, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "correction", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:70.30-70.40\000", p_correction, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "remn", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:69.24-69.28\000", p_remn, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "word_in", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:68.24-68.31\000", p_word__in, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:67.24-67.27\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
	}
}

// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:101.1-317.10
struct p_champion__v2__eml__math : public module {
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:294.45-294.50
	wire<1> p_expun;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:294.38-294.43
	wire<1> p_expov;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:294.28-294.36
	wire<1> p_negative;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:294.22-294.26
	wire<1> p_zero;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:293.22-293.27
	wire<10> p_bias0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:292.22-292.29
	wire<33> p_aligned;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:276.16-276.21
	wire<33> p_total;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:275.22-275.27
	wire<8> p_base2;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:275.16-275.20
	wire<8> p_base;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:274.27-274.31
	wire<1> p_neg2;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:274.22-274.25
	wire<1> p_neg;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:274.16-274.20
	wire<1> p_plus;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:273.23-273.28
	wire<32> p_minor;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:273.16-273.21
	wire<32> p_major;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:253.20-253.22
	wire<3> p_un;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:253.16-253.18
	wire<3> p_ov;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:252.16-252.18
	wire<8> p_xe;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:251.16-251.18
	wire<32> p_xm;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:224.30-224.34
	wire<1> p_adds;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:224.23-224.28
	wire<1> p_adds0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:223.38-223.41
	wire<8> p_le1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:223.28-223.36
	wire<8> p_le__delay;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:223.23-223.26
	wire<8> p_le0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:222.28-222.31
	wire<32> p_lm1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:222.23-222.26
	wire<32> p_lm0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:220.23-220.32
	wire<6> p_pos__stage;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:219.23-219.31
	wire<39> p_ln__stage;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:217.30-217.35
	wire<1> p_sign1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:217.23-217.28
	wire<1> p_sign0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:216.23-216.28
	wire<39> p_absln;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:215.33-215.41
	wire<10> p_ze__delay;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:215.28-215.31
	wire<10> p_ze1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:215.23-215.26
	wire<10> p_ze0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:214.28-214.31
	wire<13> p_er1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:214.23-214.26
	wire<13> p_er0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:189.32-189.33
	wire<36> p_z;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:189.23-189.30
	wire<36> p_z__delay;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:188.41-188.44
	wire<39> p_ln0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:188.35-188.39
	wire<39> p_lexp;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:188.23-188.33
	wire<39> p_lexp__delay;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:187.23-187.30
	wire<32> p_logmant;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:153.23-153.28
	wire<11> p_flags;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.51-152.53
	wire<36> p_d3;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.47-152.49
	wire<36> p_d2;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.43-152.45
	wire<36> p_d1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.39-152.41
	wire<36> p_d0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.35-152.37
	wire<36> p_c3;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.31-152.33
	wire<36> p_c2;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.27-152.29
	wire<36> p_c1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.23-152.25
	wire<36> p_c0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:151.28-151.31
	wire<13> p_lr1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:151.23-151.26
	wire<13> p_lr0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:150.28-150.31
	wire<39> p_eb1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:150.23-150.26
	wire<39> p_eb0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:149.38-149.41
	wire<53> p_ex1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:149.33-149.36
	wire<53> p_ex0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:149.28-149.31
	wire<53> p_lg1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:149.23-149.26
	wire<53> p_lg0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:135.38-135.41
	wire<9> p_xb1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:135.33-135.36
	wire<9> p_xb0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:135.28-135.31
	wire<9> p_lb1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:135.23-135.26
	wire<9> p_lb0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:125.23-125.29
	wire<32> p_fixeda;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:118.16-118.21
	wire<1> p_minus;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:117.27-117.31
	wire<32> p_bdel;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:117.16-117.25
	wire<32> p_magnitude;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:108.24-108.33
	/*output*/ wire<1> p_underflow;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:107.24-107.32
	/*output*/ wire<1> p_overflow;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:106.24-106.30
	/*output*/ wire<1> p_domain;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:105.24-105.30
	/*output*/ wire<32> p_result;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:104.24-104.25
	/*input*/ value<32> p_b;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:103.24-103.25
	/*input*/ value<32> p_a;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:102.24-102.27
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:200.27-200.27
	/*outline*/ value<6> p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_78_2e__24_result;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:200.27-200.27
	/*outline*/ value<6> p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_77_2e__24_result;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:309.23-309.27
	/*outline*/ value<10> p_bias;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:308.23-308.28
	/*outline*/ value<1> p_carry;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:307.23-307.27
	/*outline*/ value<24> p_frac;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:306.23-306.31
	/*outline*/ value<1> p_round__up;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:290.17-290.21
	/*outline*/ value<33> p_norm;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:271.17-271.24
	/*outline*/ value<32> p_smaller;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:270.17-270.21
	/*outline*/ value<8> p_diff;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269.17-269.19
	/*outline*/ value<1> p_rb;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:221.23-221.33
	/*outline*/ value<39> p_normalized;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:178.28-178.37
	/*outline*/ value<32> p_exp__value;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:178.17-178.26
	/*outline*/ value<32> p_log__value;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:155.10-155.15
	/*outline*/ value<1> p_b__bad;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:113.17-113.20
	/*outline*/ value<32> p_mag;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:112.17-112.21
	/*outline*/ value<32> p_mant;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:111.17-111.19
	/*outline*/ value<8> p_ae;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:134.23-134.30
	memory<9> memory_p_expbias { 512u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:133.23-133.30
	memory<9> memory_p_logbias { 512u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:132.23-132.29
	memory<53> memory_p_exptab { 1024u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:131.23-131.29
	memory<53> memory_p_logtab { 1024u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:130.23-130.31
	memory<39> memory_p_exponent { 256u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:129.23-129.31
	memory<36> memory_p_convert3 { 256u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:128.23-128.31
	memory<36> memory_p_convert2 { 256u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:127.23-127.31
	memory<36> memory_p_convert1 { 256u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:126.23-126.31
	memory<36> memory_p_convert0 { 256u };

	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:226.28-232.6
	p_champion__v2__slr__interp cell_p_u__exp__interp {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:179.28-185.6
	p_champion__v2__slr__interp cell_p_u__log__interp {interior()};

	p_champion__v2__eml__math(interior) {}
	p_champion__v2__eml__math() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (p_expun.commit(observer)) changed = true;
		if (p_expov.commit(observer)) changed = true;
		if (p_negative.commit(observer)) changed = true;
		if (p_zero.commit(observer)) changed = true;
		if (p_bias0.commit(observer)) changed = true;
		if (p_aligned.commit(observer)) changed = true;
		if (p_total.commit(observer)) changed = true;
		if (p_base2.commit(observer)) changed = true;
		if (p_base.commit(observer)) changed = true;
		if (p_neg2.commit(observer)) changed = true;
		if (p_neg.commit(observer)) changed = true;
		if (p_plus.commit(observer)) changed = true;
		if (p_minor.commit(observer)) changed = true;
		if (p_major.commit(observer)) changed = true;
		if (p_un.commit(observer)) changed = true;
		if (p_ov.commit(observer)) changed = true;
		if (p_xe.commit(observer)) changed = true;
		if (p_xm.commit(observer)) changed = true;
		if (p_adds.commit(observer)) changed = true;
		if (p_adds0.commit(observer)) changed = true;
		if (p_le1.commit(observer)) changed = true;
		if (p_le__delay.commit(observer)) changed = true;
		if (p_le0.commit(observer)) changed = true;
		if (p_lm1.commit(observer)) changed = true;
		if (p_lm0.commit(observer)) changed = true;
		if (p_pos__stage.commit(observer)) changed = true;
		if (p_ln__stage.commit(observer)) changed = true;
		if (p_sign1.commit(observer)) changed = true;
		if (p_sign0.commit(observer)) changed = true;
		if (p_absln.commit(observer)) changed = true;
		if (p_ze__delay.commit(observer)) changed = true;
		if (p_ze1.commit(observer)) changed = true;
		if (p_ze0.commit(observer)) changed = true;
		if (p_er1.commit(observer)) changed = true;
		if (p_er0.commit(observer)) changed = true;
		if (p_z.commit(observer)) changed = true;
		if (p_z__delay.commit(observer)) changed = true;
		if (p_ln0.commit(observer)) changed = true;
		if (p_lexp.commit(observer)) changed = true;
		if (p_lexp__delay.commit(observer)) changed = true;
		if (p_logmant.commit(observer)) changed = true;
		if (p_flags.commit(observer)) changed = true;
		if (p_d3.commit(observer)) changed = true;
		if (p_d2.commit(observer)) changed = true;
		if (p_d1.commit(observer)) changed = true;
		if (p_d0.commit(observer)) changed = true;
		if (p_c3.commit(observer)) changed = true;
		if (p_c2.commit(observer)) changed = true;
		if (p_c1.commit(observer)) changed = true;
		if (p_c0.commit(observer)) changed = true;
		if (p_lr1.commit(observer)) changed = true;
		if (p_lr0.commit(observer)) changed = true;
		if (p_eb1.commit(observer)) changed = true;
		if (p_eb0.commit(observer)) changed = true;
		if (p_ex1.commit(observer)) changed = true;
		if (p_ex0.commit(observer)) changed = true;
		if (p_lg1.commit(observer)) changed = true;
		if (p_lg0.commit(observer)) changed = true;
		if (p_xb1.commit(observer)) changed = true;
		if (p_xb0.commit(observer)) changed = true;
		if (p_lb1.commit(observer)) changed = true;
		if (p_lb0.commit(observer)) changed = true;
		if (p_fixeda.commit(observer)) changed = true;
		if (p_minus.commit(observer)) changed = true;
		if (p_bdel.commit(observer)) changed = true;
		if (p_magnitude.commit(observer)) changed = true;
		if (p_underflow.commit(observer)) changed = true;
		if (p_overflow.commit(observer)) changed = true;
		if (p_domain.commit(observer)) changed = true;
		if (p_result.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		if (cell_p_u__exp__interp.commit(observer)) changed = true;
		if (cell_p_u__log__interp.commit(observer)) changed = true;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&p_champion__v2__eml__math::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_champion__v2__eml__math

void p_champion__v2__eml__math::reset() {
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:139.9-139.87
	static const value<9> mem_init_1[512] {
		value<9>{0x1f8u}, value<9>{0x1eau}, value<9>{0x1dcu}, value<9>{0x1cfu},
		value<9>{0x1c3u}, value<9>{0x1b8u}, value<9>{0x1afu}, value<9>{0x1a6u},
		value<9>{0x19eu}, value<9>{0x197u}, value<9>{0x191u}, value<9>{0x18cu},
		value<9>{0x188u}, value<9>{0x185u}, value<9>{0x183u}, value<9>{0x182u},
		value<9>{0x182u}, value<9>{0x183u}, value<9>{0x185u}, value<9>{0x188u},
		value<9>{0x18cu}, value<9>{0x191u}, value<9>{0x197u}, value<9>{0x19eu},
		value<9>{0x1a6u}, value<9>{0x1afu}, value<9>{0x1b8u}, value<9>{0x1c3u},
		value<9>{0x1cfu}, value<9>{0x1dcu}, value<9>{0x1eau}, value<9>{0x1f8u},
		value<9>{0x1f8u}, value<9>{0x1e9u}, value<9>{0x1dau}, value<9>{0x1cdu},
		value<9>{0x1c1u}, value<9>{0x1b5u}, value<9>{0x1abu}, value<9>{0x1a2u},
		value<9>{0x19au}, value<9>{0x192u}, value<9>{0x18cu}, value<9>{0x187u},
		value<9>{0x183u}, value<9>{0x180u}, value<9>{0x17eu}, value<9>{0x17du},
		value<9>{0x17du}, value<9>{0x17eu}, value<9>{0x180u}, value<9>{0x183u},
		value<9>{0x187u}, value<9>{0x18cu}, value<9>{0x192u}, value<9>{0x19au},
		value<9>{0x1a2u}, value<9>{0x1abu}, value<9>{0x1b5u}, value<9>{0x1c1u},
		value<9>{0x1cdu}, value<9>{0x1dau}, value<9>{0x1e9u}, value<9>{0x1f8u},
		value<9>{0x1f8u}, value<9>{0x1e8u}, value<9>{0x1d9u}, value<9>{0x1cbu},
		value<9>{0x1beu}, value<9>{0x1b2u}, value<9>{0x1a7u}, value<9>{0x19eu},
		value<9>{0x195u}, value<9>{0x18eu}, value<9>{0x187u}, value<9>{0x182u},
		value<9>{0x17du}, value<9>{0x17au}, value<9>{0x178u}, value<9>{0x177u},
		value<9>{0x177u}, value<9>{0x178u}, value<9>{0x17au}, value<9>{0x17du},
		value<9>{0x182u}, value<9>{0x187u}, value<9>{0x18eu}, value<9>{0x195u},
		value<9>{0x19eu}, value<9>{0x1a7u}, value<9>{0x1b2u}, value<9>{0x1beu},
		value<9>{0x1cbu}, value<9>{0x1d9u}, value<9>{0x1e8u}, value<9>{0x1f8u},
		value<9>{0x1f7u}, value<9>{0x1e6u}, value<9>{0x1d7u}, value<9>{0x1c8u},
		value<9>{0x1bbu}, value<9>{0x1afu}, value<9>{0x1a3u}, value<9>{0x199u},
		value<9>{0x190u}, value<9>{0x188u}, value<9>{0x182u}, value<9>{0x17cu},
		value<9>{0x178u}, value<9>{0x174u}, value<9>{0x172u}, value<9>{0x171u},
		value<9>{0x171u}, value<9>{0x172u}, value<9>{0x174u}, value<9>{0x178u},
		value<9>{0x17cu}, value<9>{0x182u}, value<9>{0x188u}, value<9>{0x190u},
		value<9>{0x199u}, value<9>{0x1a3u}, value<9>{0x1afu}, value<9>{0x1bbu},
		value<9>{0x1c8u}, value<9>{0x1d7u}, value<9>{0x1e6u}, value<9>{0x1f7u},
		value<9>{0x1f7u}, value<9>{0x1e5u}, value<9>{0x1d5u}, value<9>{0x1c6u},
		value<9>{0x1b8u}, value<9>{0x1abu}, value<9>{0x19fu}, value<9>{0x195u},
		value<9>{0x18bu}, value<9>{0x183u}, value<9>{0x17cu}, value<9>{0x176u},
		value<9>{0x172u}, value<9>{0x16eu}, value<9>{0x16cu}, value<9>{0x16bu},
		value<9>{0x16bu}, value<9>{0x16cu}, value<9>{0x16eu}, value<9>{0x172u},
		value<9>{0x176u}, value<9>{0x17cu}, value<9>{0x183u}, value<9>{0x18bu},
		value<9>{0x195u}, value<9>{0x19fu}, value<9>{0x1abu}, value<9>{0x1b8u},
		value<9>{0x1c6u}, value<9>{0x1d5u}, value<9>{0x1e5u}, value<9>{0x1f7u},
		value<9>{0x1f6u}, value<9>{0x1e4u}, value<9>{0x1d3u}, value<9>{0x1c3u},
		value<9>{0x1b5u}, value<9>{0x1a7u}, value<9>{0x19bu}, value<9>{0x190u},
		value<9>{0x186u}, value<9>{0x17eu}, value<9>{0x176u}, value<9>{0x170u},
		value<9>{0x16bu}, value<9>{0x168u}, value<9>{0x165u}, value<9>{0x164u},
		value<9>{0x164u}, value<9>{0x165u}, value<9>{0x168u}, value<9>{0x16bu},
		value<9>{0x170u}, value<9>{0x176u}, value<9>{0x17eu}, value<9>{0x186u},
		value<9>{0x190u}, value<9>{0x19bu}, value<9>{0x1a7u}, value<9>{0x1b5u},
		value<9>{0x1c3u}, value<9>{0x1d3u}, value<9>{0x1e4u}, value<9>{0x1f6u},
		value<9>{0x1f6u}, value<9>{0x1e3u}, value<9>{0x1d1u}, value<9>{0x1c0u},
		value<9>{0x1b1u}, value<9>{0x1a3u}, value<9>{0x196u}, value<9>{0x18bu},
		value<9>{0x181u}, value<9>{0x178u}, value<9>{0x170u}, value<9>{0x16au},
		value<9>{0x165u}, value<9>{0x161u}, value<9>{0x15eu}, value<9>{0x15du},
		value<9>{0x15du}, value<9>{0x15eu}, value<9>{0x161u}, value<9>{0x165u},
		value<9>{0x16au}, value<9>{0x170u}, value<9>{0x178u}, value<9>{0x181u},
		value<9>{0x18bu}, value<9>{0x196u}, value<9>{0x1a3u}, value<9>{0x1b1u},
		value<9>{0x1c0u}, value<9>{0x1d1u}, value<9>{0x1e3u}, value<9>{0x1f6u},
		value<9>{0x1f6u}, value<9>{0x1e2u}, value<9>{0x1cfu}, value<9>{0x1beu},
		value<9>{0x1aeu}, value<9>{0x19fu}, value<9>{0x192u}, value<9>{0x186u},
		value<9>{0x17bu}, value<9>{0x172u}, value<9>{0x16au}, value<9>{0x163u},
		value<9>{0x15eu}, value<9>{0x15au}, value<9>{0x157u}, value<9>{0x156u},
		value<9>{0x156u}, value<9>{0x157u}, value<9>{0x15au}, value<9>{0x15eu},
		value<9>{0x163u}, value<9>{0x16au}, value<9>{0x172u}, value<9>{0x17bu},
		value<9>{0x186u}, value<9>{0x192u}, value<9>{0x19fu}, value<9>{0x1aeu},
		value<9>{0x1beu}, value<9>{0x1cfu}, value<9>{0x1e2u}, value<9>{0x1f6u},
		value<9>{0x1f5u}, value<9>{0x1e0u}, value<9>{0x1cdu}, value<9>{0x1bbu},
		value<9>{0x1aau}, value<9>{0x19bu}, value<9>{0x18du}, value<9>{0x180u},
		value<9>{0x175u}, value<9>{0x16cu}, value<9>{0x163u}, value<9>{0x15cu},
		value<9>{0x157u}, value<9>{0x153u}, value<9>{0x150u}, value<9>{0x14eu},
		value<9>{0x14eu}, value<9>{0x150u}, value<9>{0x153u}, value<9>{0x157u},
		value<9>{0x15cu}, value<9>{0x163u}, value<9>{0x16cu}, value<9>{0x175u},
		value<9>{0x180u}, value<9>{0x18du}, value<9>{0x19bu}, value<9>{0x1aau},
		value<9>{0x1bbu}, value<9>{0x1cdu}, value<9>{0x1e0u}, value<9>{0x1f5u},
		value<9>{0x1f5u}, value<9>{0x1dfu}, value<9>{0x1cbu}, value<9>{0x1b8u},
		value<9>{0x1a6u}, value<9>{0x196u}, value<9>{0x188u}, value<9>{0x17bu},
		value<9>{0x16fu}, value<9>{0x165u}, value<9>{0x15cu}, value<9>{0x155u},
		value<9>{0x14fu}, value<9>{0x14bu}, value<9>{0x148u}, value<9>{0x147u},
		value<9>{0x147u}, value<9>{0x148u}, value<9>{0x14bu}, value<9>{0x14fu},
		value<9>{0x155u}, value<9>{0x15cu}, value<9>{0x165u}, value<9>{0x16fu},
		value<9>{0x17bu}, value<9>{0x188u}, value<9>{0x196u}, value<9>{0x1a6u},
		value<9>{0x1b8u}, value<9>{0x1cbu}, value<9>{0x1dfu}, value<9>{0x1f5u},
		value<9>{0x1f4u}, value<9>{0x1ddu}, value<9>{0x1c8u}, value<9>{0x1b4u},
		value<9>{0x1a2u}, value<9>{0x192u}, value<9>{0x182u}, value<9>{0x175u},
		value<9>{0x169u}, value<9>{0x15eu}, value<9>{0x155u}, value<9>{0x14du},
		value<9>{0x147u}, value<9>{0x143u}, value<9>{0x140u}, value<9>{0x13eu},
		value<9>{0x13eu}, value<9>{0x140u}, value<9>{0x143u}, value<9>{0x147u},
		value<9>{0x14du}, value<9>{0x155u}, value<9>{0x15eu}, value<9>{0x169u},
		value<9>{0x175u}, value<9>{0x182u}, value<9>{0x192u}, value<9>{0x1a2u},
		value<9>{0x1b4u}, value<9>{0x1c8u}, value<9>{0x1ddu}, value<9>{0x1f4u},
		value<9>{0x1f4u}, value<9>{0x1dcu}, value<9>{0x1c6u}, value<9>{0x1b1u},
		value<9>{0x19eu}, value<9>{0x18du}, value<9>{0x17du}, value<9>{0x16fu},
		value<9>{0x162u}, value<9>{0x157u}, value<9>{0x14du}, value<9>{0x146u},
		value<9>{0x13fu}, value<9>{0x13bu}, value<9>{0x137u}, value<9>{0x136u},
		value<9>{0x136u}, value<9>{0x137u}, value<9>{0x13bu}, value<9>{0x13fu},
		value<9>{0x146u}, value<9>{0x14du}, value<9>{0x157u}, value<9>{0x162u},
		value<9>{0x16fu}, value<9>{0x17du}, value<9>{0x18du}, value<9>{0x19eu},
		value<9>{0x1b1u}, value<9>{0x1c6u}, value<9>{0x1dcu}, value<9>{0x1f4u},
		value<9>{0x1f3u}, value<9>{0x1dau}, value<9>{0x1c3u}, value<9>{0x1aeu},
		value<9>{0x19au}, value<9>{0x188u}, value<9>{0x177u}, value<9>{0x168u},
		value<9>{0x15bu}, value<9>{0x150u}, value<9>{0x146u}, value<9>{0x13du},
		value<9>{0x137u}, value<9>{0x132u}, value<9>{0x12eu}, value<9>{0x12du},
		value<9>{0x12du}, value<9>{0x12eu}, value<9>{0x132u}, value<9>{0x137u},
		value<9>{0x13du}, value<9>{0x146u}, value<9>{0x150u}, value<9>{0x15bu},
		value<9>{0x168u}, value<9>{0x177u}, value<9>{0x188u}, value<9>{0x19au},
		value<9>{0x1aeu}, value<9>{0x1c3u}, value<9>{0x1dau}, value<9>{0x1f3u},
		value<9>{0x1f2u}, value<9>{0x1d9u}, value<9>{0x1c0u}, value<9>{0x1aau},
		value<9>{0x195u}, value<9>{0x182u}, value<9>{0x171u}, value<9>{0x162u},
		value<9>{0x154u}, value<9>{0x148u}, value<9>{0x13du}, value<9>{0x135u},
		value<9>{0x12eu}, value<9>{0x129u}, value<9>{0x125u}, value<9>{0x123u},
		value<9>{0x123u}, value<9>{0x125u}, value<9>{0x129u}, value<9>{0x12eu},
		value<9>{0x135u}, value<9>{0x13du}, value<9>{0x148u}, value<9>{0x154u},
		value<9>{0x162u}, value<9>{0x171u}, value<9>{0x182u}, value<9>{0x195u},
		value<9>{0x1aau}, value<9>{0x1c0u}, value<9>{0x1d9u}, value<9>{0x1f2u},
		value<9>{0x1f2u}, value<9>{0x1d7u}, value<9>{0x1beu}, value<9>{0x1a6u},
		value<9>{0x191u}, value<9>{0x17du}, value<9>{0x16bu}, value<9>{0x15bu},
		value<9>{0x14cu}, value<9>{0x140u}, value<9>{0x135u}, value<9>{0x12cu},
		value<9>{0x125u}, value<9>{0x11fu}, value<9>{0x11cu}, value<9>{0x11au},
		value<9>{0x11au}, value<9>{0x11cu}, value<9>{0x11fu}, value<9>{0x125u},
		value<9>{0x12cu}, value<9>{0x135u}, value<9>{0x140u}, value<9>{0x14cu},
		value<9>{0x15bu}, value<9>{0x16bu}, value<9>{0x17du}, value<9>{0x191u},
		value<9>{0x1a6u}, value<9>{0x1beu}, value<9>{0x1d7u}, value<9>{0x1f2u},
		value<9>{0x1f1u}, value<9>{0x1d5u}, value<9>{0x1bbu}, value<9>{0x1a2u},
		value<9>{0x18cu}, value<9>{0x177u}, value<9>{0x164u}, value<9>{0x153u},
		value<9>{0x144u}, value<9>{0x137u}, value<9>{0x12cu}, value<9>{0x122u},
		value<9>{0x11bu}, value<9>{0x115u}, value<9>{0x111u}, value<9>{0x110u},
		value<9>{0x110u}, value<9>{0x111u}, value<9>{0x115u}, value<9>{0x11bu},
		value<9>{0x122u}, value<9>{0x12cu}, value<9>{0x137u}, value<9>{0x144u},
		value<9>{0x153u}, value<9>{0x164u}, value<9>{0x177u}, value<9>{0x18cu},
		value<9>{0x1a2u}, value<9>{0x1bbu}, value<9>{0x1d5u}, value<9>{0x1f1u},
	};
	std::copy(std::begin(mem_init_1), std::end(mem_init_1), &memory_p_expbias.data[0]);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:138.9-138.87
	static const value<9> mem_init_2[512] {
		value<9>{0x00fu}, value<9>{0x02bu}, value<9>{0x045u}, value<9>{0x05eu},
		value<9>{0x074u}, value<9>{0x089u}, value<9>{0x09cu}, value<9>{0x0adu},
		value<9>{0x0bcu}, value<9>{0x0c9u}, value<9>{0x0d4u}, value<9>{0x0deu},
		value<9>{0x0e5u}, value<9>{0x0ebu}, value<9>{0x0efu}, value<9>{0x0f0u},
		value<9>{0x0f0u}, value<9>{0x0efu}, value<9>{0x0ebu}, value<9>{0x0e5u},
		value<9>{0x0deu}, value<9>{0x0d4u}, value<9>{0x0c9u}, value<9>{0x0bcu},
		value<9>{0x0adu}, value<9>{0x09cu}, value<9>{0x089u}, value<9>{0x074u},
		value<9>{0x05eu}, value<9>{0x045u}, value<9>{0x02bu}, value<9>{0x00fu},
		value<9>{0x00du}, value<9>{0x026u}, value<9>{0x03eu}, value<9>{0x053u},
		value<9>{0x067u}, value<9>{0x07au}, value<9>{0x08bu}, value<9>{0x09au},
		value<9>{0x0a7u}, value<9>{0x0b3u}, value<9>{0x0bdu}, value<9>{0x0c5u},
		value<9>{0x0ccu}, value<9>{0x0d1u}, value<9>{0x0d4u}, value<9>{0x0d6u},
		value<9>{0x0d6u}, value<9>{0x0d4u}, value<9>{0x0d1u}, value<9>{0x0ccu},
		value<9>{0x0c5u}, value<9>{0x0bdu}, value<9>{0x0b3u}, value<9>{0x0a7u},
		value<9>{0x09au}, value<9>{0x08bu}, value<9>{0x07au}, value<9>{0x067u},
		value<9>{0x053u}, value<9>{0x03eu}, value<9>{0x026u}, value<9>{0x00du},
		value<9>{0x00cu}, value<9>{0x022u}, value<9>{0x037u}, value<9>{0x04bu},
		value<9>{0x05du}, value<9>{0x06du}, value<9>{0x07cu}, value<9>{0x089u},
		value<9>{0x095u}, value<9>{0x0a0u}, value<9>{0x0a9u}, value<9>{0x0b0u},
		value<9>{0x0b6u}, value<9>{0x0bbu}, value<9>{0x0beu}, value<9>{0x0bfu},
		value<9>{0x0bfu}, value<9>{0x0beu}, value<9>{0x0bbu}, value<9>{0x0b6u},
		value<9>{0x0b0u}, value<9>{0x0a9u}, value<9>{0x0a0u}, value<9>{0x095u},
		value<9>{0x089u}, value<9>{0x07cu}, value<9>{0x06du}, value<9>{0x05du},
		value<9>{0x04bu}, value<9>{0x037u}, value<9>{0x022u}, value<9>{0x00cu},
		value<9>{0x00bu}, value<9>{0x01fu}, value<9>{0x032u}, value<9>{0x043u},
		value<9>{0x053u}, value<9>{0x062u}, value<9>{0x070u}, value<9>{0x07cu},
		value<9>{0x086u}, value<9>{0x090u}, value<9>{0x098u}, value<9>{0x09fu},
		value<9>{0x0a4u}, value<9>{0x0a8u}, value<9>{0x0abu}, value<9>{0x0acu},
		value<9>{0x0acu}, value<9>{0x0abu}, value<9>{0x0a8u}, value<9>{0x0a4u},
		value<9>{0x09fu}, value<9>{0x098u}, value<9>{0x090u}, value<9>{0x086u},
		value<9>{0x07cu}, value<9>{0x070u}, value<9>{0x062u}, value<9>{0x053u},
		value<9>{0x043u}, value<9>{0x032u}, value<9>{0x01fu}, value<9>{0x00bu},
		value<9>{0x00au}, value<9>{0x01cu}, value<9>{0x02du}, value<9>{0x03du},
		value<9>{0x04bu}, value<9>{0x059u}, value<9>{0x065u}, value<9>{0x070u},
		value<9>{0x07au}, value<9>{0x082u}, value<9>{0x08au}, value<9>{0x090u},
		value<9>{0x094u}, value<9>{0x098u}, value<9>{0x09bu}, value<9>{0x09cu},
		value<9>{0x09cu}, value<9>{0x09bu}, value<9>{0x098u}, value<9>{0x094u},
		value<9>{0x090u}, value<9>{0x08au}, value<9>{0x082u}, value<9>{0x07au},
		value<9>{0x070u}, value<9>{0x065u}, value<9>{0x059u}, value<9>{0x04bu},
		value<9>{0x03du}, value<9>{0x02du}, value<9>{0x01cu}, value<9>{0x00au},
		value<9>{0x009u}, value<9>{0x019u}, value<9>{0x029u}, value<9>{0x037u},
		value<9>{0x045u}, value<9>{0x051u}, value<9>{0x05cu}, value<9>{0x066u},
		value<9>{0x06fu}, value<9>{0x076u}, value<9>{0x07du}, value<9>{0x083u},
		value<9>{0x087u}, value<9>{0x08au}, value<9>{0x08du}, value<9>{0x08eu},
		value<9>{0x08eu}, value<9>{0x08du}, value<9>{0x08au}, value<9>{0x087u},
		value<9>{0x083u}, value<9>{0x07du}, value<9>{0x076u}, value<9>{0x06fu},
		value<9>{0x066u}, value<9>{0x05cu}, value<9>{0x051u}, value<9>{0x045u},
		value<9>{0x037u}, value<9>{0x029u}, value<9>{0x019u}, value<9>{0x009u},
		value<9>{0x008u}, value<9>{0x017u}, value<9>{0x025u}, value<9>{0x032u},
		value<9>{0x03fu}, value<9>{0x04au}, value<9>{0x054u}, value<9>{0x05du},
		value<9>{0x065u}, value<9>{0x06cu}, value<9>{0x072u}, value<9>{0x077u},
		value<9>{0x07bu}, value<9>{0x07eu}, value<9>{0x080u}, value<9>{0x081u},
		value<9>{0x081u}, value<9>{0x080u}, value<9>{0x07eu}, value<9>{0x07bu},
		value<9>{0x077u}, value<9>{0x072u}, value<9>{0x06cu}, value<9>{0x065u},
		value<9>{0x05du}, value<9>{0x054u}, value<9>{0x04au}, value<9>{0x03fu},
		value<9>{0x032u}, value<9>{0x025u}, value<9>{0x017u}, value<9>{0x008u},
		value<9>{0x007u}, value<9>{0x015u}, value<9>{0x022u}, value<9>{0x02eu},
		value<9>{0x039u}, value<9>{0x044u}, value<9>{0x04du}, value<9>{0x055u},
		value<9>{0x05du}, value<9>{0x063u}, value<9>{0x069u}, value<9>{0x06du},
		value<9>{0x071u}, value<9>{0x074u}, value<9>{0x076u}, value<9>{0x077u},
		value<9>{0x077u}, value<9>{0x076u}, value<9>{0x074u}, value<9>{0x071u},
		value<9>{0x06du}, value<9>{0x069u}, value<9>{0x063u}, value<9>{0x05du},
		value<9>{0x055u}, value<9>{0x04du}, value<9>{0x044u}, value<9>{0x039u},
		value<9>{0x02eu}, value<9>{0x022u}, value<9>{0x015u}, value<9>{0x007u},
		value<9>{0x007u}, value<9>{0x014u}, value<9>{0x01fu}, value<9>{0x02bu},
		value<9>{0x035u}, value<9>{0x03eu}, value<9>{0x047u}, value<9>{0x04eu},
		value<9>{0x055u}, value<9>{0x05bu}, value<9>{0x060u}, value<9>{0x065u},
		value<9>{0x068u}, value<9>{0x06bu}, value<9>{0x06cu}, value<9>{0x06du},
		value<9>{0x06du}, value<9>{0x06cu}, value<9>{0x06bu}, value<9>{0x068u},
		value<9>{0x065u}, value<9>{0x060u}, value<9>{0x05bu}, value<9>{0x055u},
		value<9>{0x04eu}, value<9>{0x047u}, value<9>{0x03eu}, value<9>{0x035u},
		value<9>{0x02bu}, value<9>{0x01fu}, value<9>{0x014u}, value<9>{0x007u},
		value<9>{0x006u}, value<9>{0x012u}, value<9>{0x01du}, value<9>{0x027u},
		value<9>{0x031u}, value<9>{0x039u}, value<9>{0x041u}, value<9>{0x048u},
		value<9>{0x04fu}, value<9>{0x054u}, value<9>{0x059u}, value<9>{0x05du},
		value<9>{0x060u}, value<9>{0x062u}, value<9>{0x064u}, value<9>{0x065u},
		value<9>{0x065u}, value<9>{0x064u}, value<9>{0x062u}, value<9>{0x060u},
		value<9>{0x05du}, value<9>{0x059u}, value<9>{0x054u}, value<9>{0x04fu},
		value<9>{0x048u}, value<9>{0x041u}, value<9>{0x039u}, value<9>{0x031u},
		value<9>{0x027u}, value<9>{0x01du}, value<9>{0x012u}, value<9>{0x006u},
		value<9>{0x006u}, value<9>{0x011u}, value<9>{0x01bu}, value<9>{0x024u},
		value<9>{0x02du}, value<9>{0x035u}, value<9>{0x03cu}, value<9>{0x043u},
		value<9>{0x049u}, value<9>{0x04eu}, value<9>{0x052u}, value<9>{0x056u},
		value<9>{0x059u}, value<9>{0x05bu}, value<9>{0x05du}, value<9>{0x05du},
		value<9>{0x05du}, value<9>{0x05du}, value<9>{0x05bu}, value<9>{0x059u},
		value<9>{0x056u}, value<9>{0x052u}, value<9>{0x04eu}, value<9>{0x049u},
		value<9>{0x043u}, value<9>{0x03cu}, value<9>{0x035u}, value<9>{0x02du},
		value<9>{0x024u}, value<9>{0x01bu}, value<9>{0x011u}, value<9>{0x006u},
		value<9>{0x005u}, value<9>{0x00fu}, value<9>{0x019u}, value<9>{0x022u},
		value<9>{0x02au}, value<9>{0x031u}, value<9>{0x038u}, value<9>{0x03eu},
		value<9>{0x044u}, value<9>{0x048u}, value<9>{0x04cu}, value<9>{0x050u},
		value<9>{0x053u}, value<9>{0x055u}, value<9>{0x056u}, value<9>{0x057u},
		value<9>{0x057u}, value<9>{0x056u}, value<9>{0x055u}, value<9>{0x053u},
		value<9>{0x050u}, value<9>{0x04cu}, value<9>{0x048u}, value<9>{0x044u},
		value<9>{0x03eu}, value<9>{0x038u}, value<9>{0x031u}, value<9>{0x02au},
		value<9>{0x022u}, value<9>{0x019u}, value<9>{0x00fu}, value<9>{0x005u},
		value<9>{0x005u}, value<9>{0x00eu}, value<9>{0x017u}, value<9>{0x01fu},
		value<9>{0x027u}, value<9>{0x02eu}, value<9>{0x034u}, value<9>{0x03au},
		value<9>{0x03fu}, value<9>{0x043u}, value<9>{0x047u}, value<9>{0x04au},
		value<9>{0x04du}, value<9>{0x04fu}, value<9>{0x050u}, value<9>{0x051u},
		value<9>{0x051u}, value<9>{0x050u}, value<9>{0x04fu}, value<9>{0x04du},
		value<9>{0x04au}, value<9>{0x047u}, value<9>{0x043u}, value<9>{0x03fu},
		value<9>{0x03au}, value<9>{0x034u}, value<9>{0x02eu}, value<9>{0x027u},
		value<9>{0x01fu}, value<9>{0x017u}, value<9>{0x00eu}, value<9>{0x005u},
		value<9>{0x005u}, value<9>{0x00du}, value<9>{0x016u}, value<9>{0x01du},
		value<9>{0x024u}, value<9>{0x02bu}, value<9>{0x031u}, value<9>{0x036u},
		value<9>{0x03bu}, value<9>{0x03fu}, value<9>{0x042u}, value<9>{0x045u},
		value<9>{0x048u}, value<9>{0x049u}, value<9>{0x04bu}, value<9>{0x04bu},
		value<9>{0x04bu}, value<9>{0x04bu}, value<9>{0x049u}, value<9>{0x048u},
		value<9>{0x045u}, value<9>{0x042u}, value<9>{0x03fu}, value<9>{0x03bu},
		value<9>{0x036u}, value<9>{0x031u}, value<9>{0x02bu}, value<9>{0x024u},
		value<9>{0x01du}, value<9>{0x016u}, value<9>{0x00du}, value<9>{0x005u},
		value<9>{0x004u}, value<9>{0x00du}, value<9>{0x014u}, value<9>{0x01bu},
		value<9>{0x022u}, value<9>{0x028u}, value<9>{0x02eu}, value<9>{0x033u},
		value<9>{0x037u}, value<9>{0x03bu}, value<9>{0x03eu}, value<9>{0x041u},
		value<9>{0x043u}, value<9>{0x045u}, value<9>{0x046u}, value<9>{0x046u},
		value<9>{0x046u}, value<9>{0x046u}, value<9>{0x045u}, value<9>{0x043u},
		value<9>{0x041u}, value<9>{0x03eu}, value<9>{0x03bu}, value<9>{0x037u},
		value<9>{0x033u}, value<9>{0x02eu}, value<9>{0x028u}, value<9>{0x022u},
		value<9>{0x01bu}, value<9>{0x014u}, value<9>{0x00du}, value<9>{0x004u},
		value<9>{0x004u}, value<9>{0x00cu}, value<9>{0x013u}, value<9>{0x01au},
		value<9>{0x020u}, value<9>{0x026u}, value<9>{0x02bu}, value<9>{0x02fu},
		value<9>{0x034u}, value<9>{0x037u}, value<9>{0x03au}, value<9>{0x03du},
		value<9>{0x03fu}, value<9>{0x040u}, value<9>{0x041u}, value<9>{0x042u},
		value<9>{0x042u}, value<9>{0x041u}, value<9>{0x040u}, value<9>{0x03fu},
		value<9>{0x03du}, value<9>{0x03au}, value<9>{0x037u}, value<9>{0x034u},
		value<9>{0x02fu}, value<9>{0x02bu}, value<9>{0x026u}, value<9>{0x020u},
		value<9>{0x01au}, value<9>{0x013u}, value<9>{0x00cu}, value<9>{0x004u},
	};
	std::copy(std::begin(mem_init_2), std::end(mem_init_2), &memory_p_logbias.data[0]);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:146.9-146.74
	static const value<53> mem_init_3[1024] {
		value<53>{0x0016302fu,0x000000u}, value<53>{0x0bd63408u,0x00058cu}, value<53>{0x0dd637e1u,0x000b19u}, value<53>{0x06163bbbu,0x0010a7u},
		value<53>{0xf4d63f95u,0x001635u}, value<53>{0xda164371u,0x001bc5u}, value<53>{0xb656474du,0x002156u}, value<53>{0x89964b2au,0x0026e8u},
		value<53>{0x54164f07u,0x002c7bu}, value<53>{0x15d652e5u,0x00320fu}, value<53>{0xcf1656c3u,0x0037a3u}, value<53>{0x7fd65aa3u,0x003d39u},
		value<53>{0x28965e83u,0x0042d0u}, value<53>{0xc9566263u,0x004867u}, value<53>{0x62166645u,0x004e00u}, value<53>{0xf3566a27u,0x005399u},
		value<53>{0x7d166e09u,0x005934u}, value<53>{0xff5671edu,0x005ecfu}, value<53>{0x7a9675d1u,0x00646cu}, value<53>{0xeed679b6u,0x006a09u},
		value<53>{0x5c567d9bu,0x006fa8u}, value<53>{0xc3168181u,0x007547u}, value<53>{0x23568567u,0x007ae8u}, value<53>{0x7d16894fu,0x008089u},
		value<53>{0xd0d68d38u,0x00862bu}, value<53>{0x1ed69120u,0x008bcfu}, value<53>{0x66d69509u,0x009173u}, value<53>{0xa91698f4u,0x009718u},
		value<53>{0xe6169cdeu,0x009cbeu}, value<53>{0x1d96a0cau,0x00a266u}, value<53>{0x5016a4b6u,0x00a80eu}, value<53>{0x7d96a8a3u,0x00adb7u},
		value<53>{0xa656ac90u,0x00b361u}, value<53>{0xca56b07fu,0x00b90cu}, value<53>{0xea16b46du,0x00beb8u}, value<53>{0x0556b85du,0x00c466u},
		value<53>{0x1c96bc4du,0x00ca14u}, value<53>{0x2fd6c03eu,0x00cfc3u}, value<53>{0x3f56c430u,0x00d573u}, value<53>{0x4b56c822u,0x00db24u},
		value<53>{0x53d6cc15u,0x00e0d6u}, value<53>{0x5916d009u,0x00e689u}, value<53>{0x5b56d3fdu,0x00ec3du}, value<53>{0x5a96d7f2u,0x00f1f2u},
		value<53>{0x5716dbe7u,0x00f7a8u}, value<53>{0x50d6dfdeu,0x00fd5fu}, value<53>{0x4856e3d6u,0x010317u}, value<53>{0x3dd6e7cdu,0x0108d0u},
		value<53>{0x3116ebc5u,0x010e8au}, value<53>{0x2256efbfu,0x011445u}, value<53>{0x1216f3b8u,0x011a01u}, value<53>{0x0016f7b3u,0x011fbeu},
		value<53>{0xecd6fbaeu,0x01257bu}, value<53>{0xd856ffabu,0x012b3au}, value<53>{0xc31703a6u,0x0130fau}, value<53>{0xac9707a4u,0x0136bbu},
		value<53>{0x95970ba2u,0x013c7du}, value<53>{0x7e170fa1u,0x014240u}, value<53>{0x665713a0u,0x014804u}, value<53>{0x4e5717a0u,0x014dc9u},
		value<53>{0x36571ba1u,0x01538fu}, value<53>{0x1e971fa2u,0x015956u}, value<53>{0x071723a5u,0x015f1eu}, value<53>{0xf05727a7u,0x0164e6u},
		value<53>{0xda172babu,0x016ab0u}, value<53>{0xc4d72fafu,0x01707bu}, value<53>{0xb09733b4u,0x017647u}, value<53>{0x9d9737b9u,0x017c14u},
		value<53>{0x8bd73bc0u,0x0181e2u}, value<53>{0x7bd73fc7u,0x0187b1u}, value<53>{0x6d9743cfu,0x018d81u}, value<53>{0x615747d7u,0x019352u},
		value<53>{0x57174be0u,0x019924u}, value<53>{0x4f174feau,0x019ef7u}, value<53>{0x499753f4u,0x01a4cbu}, value<53>{0x46975800u,0x01aaa0u},
		value<53>{0x46975c0bu,0x01b076u}, value<53>{0x49576019u,0x01b64du}, value<53>{0x4f976425u,0x01bc25u}, value<53>{0x58d76834u,0x01c1feu},
		value<53>{0x65d76c42u,0x01c7d8u}, value<53>{0x76577052u,0x01cdb3u}, value<53>{0x8ad77461u,0x01d38fu}, value<53>{0xa3177873u,0x01d96cu},
		value<53>{0xbfd77c84u,0x01df4au}, value<53>{0xe0d78097u,0x01e529u}, value<53>{0x069784a9u,0x01eb0au}, value<53>{0x30d788bdu,0x01f0ebu},
		value<53>{0x60178cd1u,0x01f6cdu}, value<53>{0x945790e7u,0x01fcb0u}, value<53>{0xce1794fcu,0x020294u}, value<53>{0x0d179913u,0x02087au},
		value<53>{0x51d79d2au,0x020e60u}, value<53>{0x9c57a141u,0x021447u}, value<53>{0xec97a55bu,0x021a2fu}, value<53>{0x4357a974u,0x022019u},
		value<53>{0xa057ad8du,0x022603u}, value<53>{0x0397b1a9u,0x022befu}, value<53>{0x6dd7b5c4u,0x0231dbu}, value<53>{0xded7b9e0u,0x0237c8u},
		value<53>{0x56d7bdfdu,0x023db7u}, value<53>{0xd617c21bu,0x0243a6u}, value<53>{0x5cd7c638u,0x024997u}, value<53>{0xead7ca58u,0x024f88u},
		value<53>{0x80d7ce78u,0x02557bu}, value<53>{0x1ed7d298u,0x025b6fu}, value<53>{0xc4d7d6b9u,0x026163u}, value<53>{0x7317dadcu,0x026759u},
		value<53>{0x2a17defdu,0x026d50u}, value<53>{0xe957e321u,0x027347u}, value<53>{0xb197e745u,0x027940u}, value<53>{0x82d7eb6au,0x027f3au},
		value<53>{0x5d57ef90u,0x028535u}, value<53>{0x4157f3b5u,0x028b31u}, value<53>{0x2e97f7dcu,0x02912eu}, value<53>{0x2597fc04u,0x02972cu},
		value<53>{0x2698002du,0x029d2bu}, value<53>{0x31d80455u,0x02a32bu}, value<53>{0x4718087fu,0x02a92cu}, value<53>{0x66d80caau,0x02af2eu},
		value<53>{0x915810d5u,0x02b531u}, value<53>{0xc6981501u,0x02bb35u}, value<53>{0x06d8192eu,0x02c13bu}, value<53>{0x52581d5bu,0x02c741u},
		value<53>{0xa9182189u,0x02cd48u}, value<53>{0x0b5825b8u,0x02d351u}, value<53>{0x795829e7u,0x02d95au}, value<53>{0xf3182e18u,0x02df64u},
		value<53>{0x79183249u,0x02e570u}, value<53>{0x0b58367au,0x02eb7du}, value<53>{0xa9d83aadu,0x02f18au}, value<53>{0x55183ee1u,0x02f799u},
		value<53>{0x0d584314u,0x02fda9u}, value<53>{0xd2584749u,0x0303b9u}, value<53>{0xa4984b7eu,0x0309cbu}, value<53>{0x84184fb4u,0x030fdeu},
		value<53>{0x711853ecu,0x0315f2u}, value<53>{0x6c185822u,0x031c07u}, value<53>{0x74985c5cu,0x03221du}, value<53>{0x8b986094u,0x032834u},
		value<53>{0xb09864ceu,0x032e4cu}, value<53>{0xe4186908u,0x033465u}, value<53>{0x26186d44u,0x033a80u}, value<53>{0x7718717fu,0x03409bu},
		value<53>{0xd6d875bdu,0x0346b7u}, value<53>{0x461879fau,0x034cd5u}, value<53>{0xc4987e38u,0x0352f3u}, value<53>{0x52988277u,0x035913u},
		value<53>{0xf05886b6u,0x035f33u}, value<53>{0x9dd88af7u,0x036555u}, value<53>{0x5b988f38u,0x036b78u}, value<53>{0x2998937au,0x03719cu},
		value<53>{0x081897bdu,0x0377c1u}, value<53>{0xf7589c00u,0x037de6u}, value<53>{0xf758a043u,0x03840du}, value<53>{0x0818a489u,0x038a36u},
		value<53>{0x2a58a8cfu,0x03905fu}, value<53>{0x5e18ad14u,0x039689u}, value<53>{0xa318b15cu,0x039cb4u}, value<53>{0xfa18b5a3u,0x03a2e0u},
		value<53>{0x62d8b9ecu,0x03a90eu}, value<53>{0xddd8be35u,0x03af3cu}, value<53>{0x6b18c280u,0x03b56cu}, value<53>{0x0b18c6cau,0x03bb9du},
		value<53>{0xbd98cb15u,0x03c1ceu}, value<53>{0x82d8cf62u,0x03c801u}, value<53>{0x5b58d3aeu,0x03ce35u}, value<53>{0x46d8d7fdu,0x03d46au},
		value<53>{0x4618dc4bu,0x03daa0u}, value<53>{0x58d8e09au,0x03e0d7u}, value<53>{0x7f58e4eau,0x03e70fu}, value<53>{0xb9d8e93bu,0x03ed48u},
		value<53>{0x0898ed8cu,0x03f383u}, value<53>{0x6b98f1dfu,0x03f9beu}, value<53>{0xe358f631u,0x03fffau}, value<53>{0x6f98fa85u,0x040638u},
		value<53>{0x10d8fedau,0x040c77u}, value<53>{0xc759032eu,0x0412b6u}, value<53>{0x92d90785u,0x0418f7u}, value<53>{0x74190bdcu,0x041f39u},
		value<53>{0x6b191033u,0x04257cu}, value<53>{0x77d9148bu,0x042bc0u}, value<53>{0x9a9918e4u,0x043205u}, value<53>{0xd3991d3eu,0x04384bu},
		value<53>{0x23192198u,0x043e93u}, value<53>{0x891925f4u,0x0444dbu}, value<53>{0x06192a4fu,0x044b25u}, value<53>{0x99d92eadu,0x04516fu},
		value<53>{0x4519330au,0x0457bbu}, value<53>{0x07993768u,0x045e08u}, value<53>{0xe1993bc7u,0x046455u}, value<53>{0xd3594027u,0x046aa4u},
		value<53>{0xdd194487u,0x0470f4u}, value<53>{0xfed948e9u,0x047745u}, value<53>{0x39194d4bu,0x047d98u}, value<53>{0x8bd951adu,0x0483ebu},
		value<53>{0xf7195611u,0x048a3fu}, value<53>{0x7b595a76u,0x049095u}, value<53>{0x18d95edau,0x0496ecu}, value<53>{0xcf596341u,0x049d43u},
		value<53>{0x9f9967a7u,0x04a39cu}, value<53>{0x89596c0eu,0x04a9f6u}, value<53>{0x8cd97077u,0x04b051u}, value<53>{0xaa9974dfu,0x04b6adu},
		value<53>{0xe2597949u,0x04bd0au}, value<53>{0x34997db4u,0x04c369u}, value<53>{0xa199821eu,0x04c9c8u}, value<53>{0x2919868bu,0x04d029u},
		value<53>{0xcbd98af8u,0x04d68au}, value<53>{0x89d98f64u,0x04dcedu}, value<53>{0x62d993d4u,0x04e351u}, value<53>{0x57d99842u,0x04e9b6u},
		value<53>{0x68599cb2u,0x04f01cu}, value<53>{0x94d9a123u,0x04f683u}, value<53>{0xdd99a594u,0x04fcebu}, value<53>{0x4299aa06u,0x050355u},
		value<53>{0xc419ae79u,0x0509bfu}, value<53>{0x6259b2ecu,0x05102bu}, value<53>{0x1d59b761u,0x051698u}, value<53>{0xf599bbd7u,0x051d05u},
		value<53>{0xeb59c04cu,0x052374u}, value<53>{0xfe59c4c3u,0x0529e4u}, value<53>{0x2f19c93au,0x053056u}, value<53>{0x7d99cdb3u,0x0536c8u},
		value<53>{0xea59d22cu,0x053d3bu}, value<53>{0x7559d6a6u,0x0543b0u}, value<53>{0x1ed9db20u,0x054a26u}, value<53>{0xe6d9df9cu,0x05509cu},
		value<53>{0xcdd9e417u,0x055714u}, value<53>{0xd399e895u,0x055d8du}, value<53>{0xf8d9ed13u,0x056407u}, value<53>{0x3d99f191u,0x056a83u},
		value<53>{0xa1d9f610u,0x0570ffu}, value<53>{0x25d9fa91u,0x05777du}, value<53>{0xca19ff11u,0x057dfbu}, value<53>{0x8e5a0393u,0x05847bu},
		value<53>{0x731a0815u,0x058afcu}, value<53>{0x785a0c98u,0x05917eu}, value<53>{0x9e5a111du,0x059801u}, value<53>{0xe59a15a1u,0x059e85u},
		value<53>{0x4dda1a27u,0x05a50bu}, value<53>{0xd79a1eadu,0x05ab91u}, value<53>{0x82da2334u,0x05b219u}, value<53>{0x4fda27bcu,0x05b8a2u},
		value<53>{0x3eda2c45u,0x05bf2cu}, value<53>{0x501a30ceu,0x05c5b7u}, value<53>{0x839a3558u,0x05cc43u}, value<53>{0xd99a39e4u,0x05d2d0u},
		value<53>{0x529a3e6fu,0x05d95fu}, value<53>{0xee5a42fcu,0x05dfeeu}, value<53>{0xad5a4789u,0x05e67fu}, value<53>{0x8f9a4c18u,0x05ed11u},
		value<53>{0x959a50a6u,0x05f3a4u}, value<53>{0xbf1a5537u,0x05fa38u}, value<53>{0x0cda59c6u,0x0600ceu}, value<53>{0x7e5a5e59u,0x060764u},
		value<53>{0x149a62eau,0x060dfcu}, value<53>{0xcf1a677du,0x061494u}, value<53>{0xae5a6c11u,0x061b2eu}, value<53>{0xb29a70a5u,0x0621c9u},
		value<53>{0xdbda753bu,0x062865u}, value<53>{0x2a9a79d1u,0x062f03u}, value<53>{0x9eda7e68u,0x0635a1u}, value<53>{0x38da82ffu,0x063c41u},
		value<53>{0xf89a8798u,0x0642e1u}, value<53>{0xde9a8c32u,0x064983u}, value<53>{0xeb1a90cbu,0x065026u}, value<53>{0x1dda9566u,0x0656cbu},
		value<53>{0x775a9a02u,0x065d70u}, value<53>{0xf7da9e9fu,0x066416u}, value<53>{0x9f9aa33bu,0x066abeu}, value<53>{0x6e5aa7dau,0x067167u},
		value<53>{0x64daac79u,0x067811u}, value<53>{0x831ab118u,0x067ebcu}, value<53>{0xc91ab5b9u,0x068568u}, value<53>{0x375aba5au,0x068c16u},
		value<53>{0xcddabefcu,0x0692c4u}, value<53>{0x8cdac39fu,0x069974u}, value<53>{0x749ac843u,0x06a025u}, value<53>{0x855acce8u,0x06a6d7u},
		value<53>{0xbf5ad18cu,0x06ad8au}, value<53>{0x225ad633u,0x06b43fu}, value<53>{0xaf1adadau,0x06baf4u}, value<53>{0x659adf81u,0x06c1abu},
		value<53>{0x45dae42au,0x06c863u}, value<53>{0x505ae8d3u,0x06cf1cu}, value<53>{0x851aed7du,0x06d5d6u}, value<53>{0xe45af229u,0x06dc91u},
		value<53>{0x6e9af6d4u,0x06e34eu}, value<53>{0x239afb81u,0x06ea0cu}, value<53>{0x03db002eu,0x06f0cbu}, value<53>{0x0f5b04dcu,0x06f78bu},
		value<53>{0x465b098bu,0x06fe4cu}, value<53>{0xa91b0e3bu,0x07050eu}, value<53>{0x37db12ecu,0x070bd2u}, value<53>{0xf2db179du,0x071296u},
		value<53>{0xda1b1c50u,0x07195cu}, value<53>{0xee1b2102u,0x072023u}, value<53>{0x2e9b25b6u,0x0726ecu}, value<53>{0x9c1b2a6cu,0x072db5u},
		value<53>{0x371b2f20u,0x073480u}, value<53>{0xff1b33d7u,0x073b4bu}, value<53>{0xf4db388eu,0x074218u}, value<53>{0x185b3d46u,0x0748e7u},
		value<53>{0x69db41ffu,0x074fb6u}, value<53>{0xe99b46b8u,0x075686u}, value<53>{0x979b4b73u,0x075d58u}, value<53>{0x745b502eu,0x07642bu},
		value<53>{0x7fdb54ebu,0x076affu}, value<53>{0xba9b59a7u,0x0771d4u}, value<53>{0x245b5e64u,0x0778abu}, value<53>{0xbd5b6324u,0x077f82u},
		value<53>{0x865b67e2u,0x07865bu}, value<53>{0x7edb6ca3u,0x078d35u}, value<53>{0xa79b7164u,0x079410u}, value<53>{0x009b7625u,0x079aedu},
		value<53>{0x89db7ae9u,0x07a1cau}, value<53>{0x441b7fabu,0x07a8a9u}, value<53>{0x2edb8470u,0x07af89u}, value<53>{0x4adb8936u,0x07b66au},
		value<53>{0x985b8dfbu,0x07bd4cu}, value<53>{0x171b92c2u,0x07c430u}, value<53>{0xc79b9789u,0x07cb14u}, value<53>{0xa9db9c52u,0x07d1fau},
		value<53>{0xbe5ba11bu,0x07d8e1u}, value<53>{0x051ba5e5u,0x07dfcau}, value<53>{0x7e5baab0u,0x07e6b3u}, value<53>{0x2a5baf7cu,0x07ed9eu},
		value<53>{0x095bb449u,0x07f48au}, value<53>{0x1b9bb916u,0x07fb77u}, value<53>{0x611bbde4u,0x080265u}, value<53>{0xda1bc2b3u,0x080954u},
		value<53>{0x86dbc783u,0x081045u}, value<53>{0x679bcc54u,0x081737u}, value<53>{0x7c9bd126u,0x081e2au}, value<53>{0xc61bd5f8u,0x08251eu},
		value<53>{0x441bdacbu,0x082c14u}, value<53>{0xf6dbdf9fu,0x08330au}, value<53>{0xde9be474u,0x083a02u}, value<53>{0xfb9be94au,0x0840fbu},
		value<53>{0x4e1bee21u,0x0847f6u}, value<53>{0xd65bf2f8u,0x084ef1u}, value<53>{0x945bf7d0u,0x0855eeu}, value<53>{0x885bfcaau,0x085cecu},
		value<53>{0xb2dc0183u,0x0863ebu}, value<53>{0x139c065eu,0x086aecu}, value<53>{0xab1c0b3au,0x0871edu}, value<53>{0x799c1016u,0x0878f0u},
		value<53>{0x7f1c14f4u,0x087ff4u}, value<53>{0xbc1c19d2u,0x0886f9u}, value<53>{0x309c1eb0u,0x088e00u}, value<53>{0xdc9c2391u,0x089507u},
		value<53>{0xc0dc2871u,0x089c10u}, value<53>{0xdd1c2d53u,0x08a31au}, value<53>{0x31dc3236u,0x08aa26u}, value<53>{0xbf5c3718u,0x08b132u},
		value<53>{0x855c3bfdu,0x08b840u}, value<53>{0x849c40e2u,0x08bf4fu}, value<53>{0xbd1c45c7u,0x08c65fu}, value<53>{0x2edc4aaeu,0x08cd71u},
		value<53>{0xda5c4f95u,0x08d483u}, value<53>{0xbf9c547eu,0x08db97u}, value<53>{0xdf1c5967u,0x08e2acu}, value<53>{0x38dc5e51u,0x08e9c3u},
		value<53>{0xcd1c633cu,0x08f0dau}, value<53>{0x9c1c6828u,0x08f7f3u}, value<53>{0xa61c6d14u,0x08ff0du}, value<53>{0xeb1c7202u,0x090628u},
		value<53>{0x6b9c76f0u,0x090d45u}, value<53>{0x279c7bdfu,0x091463u}, value<53>{0x1f5c80d0u,0x091b82u}, value<53>{0x535c85c0u,0x0922a2u},
		value<53>{0xc35c8ab1u,0x0929c3u}, value<53>{0x6f9c8fa5u,0x0930e6u}, value<53>{0x58dc9498u,0x09380au}, value<53>{0x7edc998cu,0x093f2fu},
		value<53>{0xe1dc9e81u,0x094655u}, value<53>{0x821ca377u,0x094d7du}, value<53>{0x5fdca86fu,0x0954a6u}, value<53>{0x7b9cad65u,0x095bd0u},
		value<53>{0xd4dcb25fu,0x0962fbu}, value<53>{0x6c9cb758u,0x096a28u}, value<53>{0x429cbc52u,0x097156u}, value<53>{0x571cc14eu,0x097885u},
		value<53>{0xaa9cc649u,0x097fb5u}, value<53>{0x3cdccb47u,0x0986e7u}, value<53>{0x0e9cd044u,0x098e1au}, value<53>{0x1f9cd543u,0x09954eu},
		value<53>{0x705cda42u,0x099c83u}, value<53>{0x00dcdf43u,0x09a3bau}, value<53>{0xd19ce444u,0x09aaf1u}, value<53>{0xe29ce946u,0x09b22au},
		value<53>{0x341cee49u,0x09b965u}, value<53>{0xc65cf34du,0x09c0a0u}, value<53>{0x999cf852u,0x09c7ddu}, value<53>{0xae1cfd57u,0x09cf1bu},
		value<53>{0x03dd025du,0x09d65bu}, value<53>{0x9b1d0765u,0x09dd9bu}, value<53>{0x745d0c6eu,0x09e4ddu}, value<53>{0x8fdd1176u,0x09ec20u},
		value<53>{0xed5d1680u,0x09f364u}, value<53>{0x8d5d1b8bu,0x09faaau}, value<53>{0x701d2097u,0x0a01f1u}, value<53>{0x95dd25a3u,0x0a0939u},
		value<53>{0xfe9d2ab1u,0x0a1082u}, value<53>{0xaadd2fbfu,0x0a17cdu}, value<53>{0x9a9d34ceu,0x0a1f19u}, value<53>{0xce1d39deu,0x0a2666u},
		value<53>{0x459d3ef0u,0x0a2db5u}, value<53>{0x019d4401u,0x0a3505u}, value<53>{0x01dd4914u,0x0a3c56u}, value<53>{0x46dd4e27u,0x0a43a8u},
		value<53>{0xd09d533cu,0x0a4afbu}, value<53>{0x9f9d5851u,0x0a5250u}, value<53>{0xb3dd5d67u,0x0a59a6u}, value<53>{0x0d9d627fu,0x0a60feu},
		value<53>{0xad5d6796u,0x0a6856u}, value<53>{0x92dd6cb0u,0x0a6fb0u}, value<53>{0xbedd71c9u,0x0a770bu}, value<53>{0x311d76e4u,0x0a7e68u},
		value<53>{0xea1d7bffu,0x0a85c5u}, value<53>{0xe9dd811cu,0x0a8d24u}, value<53>{0x30dd8639u,0x0a9485u}, value<53>{0xbf1d8b57u,0x0a9be6u},
		value<53>{0x94dd9076u,0x0aa349u}, value<53>{0xb25d9596u,0x0aaaadu}, value<53>{0x17dd9ab7u,0x0ab213u}, value<53>{0xc59d9fd9u,0x0ab979u},
		value<53>{0xbbdda4fcu,0x0ac0e1u}, value<53>{0xfaddaa1fu,0x0ac84au}, value<53>{0x829daf43u,0x0acfb5u}, value<53>{0x535db469u,0x0ad721u},
		value<53>{0x6d9db98fu,0x0ade8eu}, value<53>{0xd15dbeb5u,0x0ae5fcu}, value<53>{0x7e9dc3deu,0x0aed6cu}, value<53>{0x761dc907u,0x0af4ddu},
		value<53>{0xb7ddce31u,0x0afc4fu}, value<53>{0x441dd35bu,0x0b03c3u}, value<53>{0x1addd887u,0x0b0b38u}, value<53>{0x3c9dddb3u,0x0b12aeu},
		value<53>{0xa95de2e0u,0x0b1a25u}, value<53>{0x615de80fu,0x0b219eu}, value<53>{0x651ded3eu,0x0b2918u}, value<53>{0xb49df26eu,0x0b3093u},
		value<53>{0x501df79fu,0x0b3810u}, value<53>{0x37ddfcd1u,0x0b3f8eu}, value<53>{0x6c1e0203u,0x0b470du}, value<53>{0xecde0737u,0x0b4e8du},
		value<53>{0xba9e0c6cu,0x0b560fu}, value<53>{0xd59e11a1u,0x0b5d92u}, value<53>{0x3dde16d8u,0x0b6517u}, value<53>{0xf3de1c0eu,0x0b6c9cu},
		value<53>{0xf75e2147u,0x0b7423u}, value<53>{0x491e2680u,0x0b7bacu}, value<53>{0xe91e2bbau,0x0b8335u}, value<53>{0xd79e30f5u,0x0b8ac0u},
		value<53>{0x14de3630u,0x0b924du}, value<53>{0xa0de3b6eu,0x0b99dau}, value<53>{0x7c5e40aau,0x0ba169u}, value<53>{0xa6de45eau,0x0ba8f9u},
		value<53>{0x215e4b29u,0x0bb08bu}, value<53>{0xeb9e5069u,0x0bb81du}, value<53>{0x05de55aau,0x0bbfb2u}, value<53>{0x705e5aecu,0x0bc747u},
		value<53>{0x2b5e6030u,0x0bcedeu}, value<53>{0x375e6573u,0x0bd676u}, value<53>{0x941e6ab9u,0x0bde0fu}, value<53>{0x425e6ffeu,0x0be5aau},
		value<53>{0x41de7545u,0x0bed46u}, value<53>{0x931e7a8cu,0x0bf4e3u}, value<53>{0x361e7fd5u,0x0bfc82u}, value<53>{0x2b5e851fu,0x0c0422u},
		value<53>{0x731e8a69u,0x0c0bc3u}, value<53>{0x0d5e8fb4u,0x0c1366u}, value<53>{0xfa5e9500u,0x0c1b09u}, value<53>{0x3a5e9a4du,0x0c22afu},
		value<53>{0xcd9e9f9cu,0x0c2a55u}, value<53>{0xb49ea4eau,0x0c31fdu}, value<53>{0xef1eaa3bu,0x0c39a6u}, value<53>{0x7ddeaf8bu,0x0c4151u},
		value<53>{0x609eb4ddu,0x0c48fdu}, value<53>{0x97deba2fu,0x0c50aau}, value<53>{0x239ebf83u,0x0c5859u}, value<53>{0x045ec4d8u,0x0c6009u},
		value<53>{0x3a5eca2du,0x0c67bau}, value<53>{0xc59ecf83u,0x0c6f6cu}, value<53>{0xa65ed4dbu,0x0c7720u}, value<53>{0xdd1eda32u,0x0c7ed5u},
		value<53>{0x699edf8cu,0x0c868cu}, value<53>{0x4c9ee4e6u,0x0c8e44u}, value<53>{0x861eea41u,0x0c95fdu}, value<53>{0x165eef9du,0x0c9db8u},
		value<53>{0xfd9ef4fau,0x0ca573u}, value<53>{0x3c1efa57u,0x0cad31u}, value<53>{0xd1deffb6u,0x0cb4efu}, value<53>{0xbf5f0516u,0x0cbcafu},
		value<53>{0x04df0a76u,0x0cc471u}, value<53>{0xa25f0fd8u,0x0ccc33u}, value<53>{0x985f153au,0x0cd3f7u}, value<53>{0xe6df1a9du,0x0cdbbcu},
		value<53>{0x8e1f2002u,0x0ce383u}, value<53>{0x8e9f2567u,0x0ceb4bu}, value<53>{0xe85f2acdu,0x0cf314u}, value<53>{0x9b9f3034u,0x0cfadfu},
		value<53>{0xa89f359du,0x0d02abu}, value<53>{0x0fdf3b05u,0x0d0a79u}, value<53>{0xd11f406fu,0x0d1247u}, value<53>{0xecdf45dau,0x0d1a17u},
		value<53>{0x635f4b46u,0x0d21e9u}, value<53>{0x34df50b2u,0x0d29bcu}, value<53>{0x615f5620u,0x0d3190u}, value<53>{0xe95f5b8fu,0x0d3965u},
		value<53>{0xcd1f60feu,0x0d413cu}, value<53>{0x0c9f666fu,0x0d4915u}, value<53>{0xa85f6be0u,0x0d50eeu}, value<53>{0xa05f7153u,0x0d58c9u},
		value<53>{0xf51f76c6u,0x0d60a5u}, value<53>{0xa69f7c3au,0x0d6883u}, value<53>{0xb51f81afu,0x0d7062u}, value<53>{0x20df8725u,0x0d7843u},
		value<53>{0xea1f8c9du,0x0d8024u}, value<53>{0x115f9215u,0x0d8808u}, value<53>{0x969f978du,0x0d8fecu}, value<53>{0x79df9d08u,0x0d97d2u},
		value<53>{0xbbdfa282u,0x0d9fb9u}, value<53>{0x5c5fa7feu,0x0da7a2u}, value<53>{0x5bdfad7bu,0x0daf8cu}, value<53>{0xba9fb2f9u,0x0db777u},
		value<53>{0x78dfb878u,0x0dbf64u}, value<53>{0x96dfbdf7u,0x0dc752u}, value<53>{0x149fc378u,0x0dcf42u}, value<53>{0xf29fc8f9u,0x0dd732u},
		value<53>{0x30dfce7cu,0x0ddf25u}, value<53>{0xcfdfd3ffu,0x0de718u}, value<53>{0xcf9fd984u,0x0def0du}, value<53>{0x309fdf09u,0x0df704u},
		value<53>{0xf2dfe48fu,0x0dfefbu}, value<53>{0x169fea17u,0x0e06f5u}, value<53>{0x9c5fef9fu,0x0e0eefu}, value<53>{0x841ff528u,0x0e16ebu},
		value<53>{0xce1ffab2u,0x0e1ee8u}, value<53>{0x7aa0003du,0x0e26e7u}, value<53>{0x89e005cau,0x0e2ee7u}, value<53>{0xfc600b56u,0x0e36e8u},
		value<53>{0xd1e010e5u,0x0e3eebu}, value<53>{0x0b201673u,0x0e46f0u}, value<53>{0xa7e01c04u,0x0e4ef5u}, value<53>{0xa8e02194u,0x0e56fcu},
		value<53>{0x0de02727u,0x0e5f05u}, value<53>{0xd7a02cb9u,0x0e670eu}, value<53>{0x05e0324du,0x0e6f1au}, value<53>{0x992037e1u,0x0e7726u},
		value<53>{0x91603d78u,0x0e7f34u}, value<53>{0xef60430eu,0x0e8743u}, value<53>{0xb2e048a5u,0x0e8f54u}, value<53>{0xdc204e3fu,0x0e9766u},
		value<53>{0x6be053d8u,0x0e9f7au}, value<53>{0x61e05972u,0x0ea78fu}, value<53>{0xbe605f0eu,0x0eafa5u}, value<53>{0x81e064abu,0x0eb7bdu},
		value<53>{0xaca06a48u,0x0ebfd6u}, value<53>{0x3ea06fe7u,0x0ec7f1u}, value<53>{0x38607586u,0x0ed00du}, value<53>{0x99e07b26u,0x0ed82au},
		value<53>{0x636080c8u,0x0ee049u}, value<53>{0x9560866au,0x0ee869u}, value<53>{0x2fe08c0eu,0x0ef08bu}, value<53>{0x336091b2u,0x0ef8aeu},
		value<53>{0x9fe09757u,0x0f00d2u}, value<53>{0x75a09cfeu,0x0f08f8u}, value<53>{0xb520a2a4u,0x0f111fu}, value<53>{0x5e20a84du,0x0f1948u},
		value<53>{0x7160adf7u,0x0f2172u}, value<53>{0xef20b3a0u,0x0f299du}, value<53>{0xd720b94cu,0x0f31cau}, value<53>{0x2a20bef7u,0x0f39f9u},
		value<53>{0xe7e0c4a5u,0x0f4228u}, value<53>{0x1120ca53u,0x0f4a5au}, value<53>{0xa5e0d002u,0x0f528cu}, value<53>{0xa660d5b3u,0x0f5ac0u},
		value<53>{0x1320db63u,0x0f62f6u}, value<53>{0xebe0e115u,0x0f6b2cu}, value<53>{0x3120e6c9u,0x0f7365u}, value<53>{0xe360ec7du,0x0f7b9eu},
		value<53>{0x02a0f231u,0x0f83dau}, value<53>{0x8ee0f7e8u,0x0f8c16u}, value<53>{0x88e0fd9eu,0x0f9454u}, value<53>{0xf0610357u,0x0f9c93u},
		value<53>{0xc6210910u,0x0fa4d4u}, value<53>{0x0a210ec9u,0x0fad17u}, value<53>{0xbc611485u,0x0fb55au}, value<53>{0xdda11a40u,0x0fbd9fu},
		value<53>{0x6da11ffeu,0x0fc5e6u}, value<53>{0x6d2125bcu,0x0fce2eu}, value<53>{0xdc212b7au,0x0fd677u}, value<53>{0xbaa1313bu,0x0fdec2u},
		value<53>{0x096136fbu,0x0fe70fu}, value<53>{0xc8213cbdu,0x0fef5cu}, value<53>{0xf7614281u,0x0ff7abu}, value<53>{0x97a14844u,0x0ffffcu},
		value<53>{0xa8a14e09u,0x10084eu}, value<53>{0x2ae153cfu,0x1010a2u}, value<53>{0x1ea15996u,0x1018f7u}, value<53>{0x84215f5fu,0x10214du},
		value<53>{0x5be16527u,0x1029a5u}, value<53>{0xa5a16af1u,0x1031feu}, value<53>{0x61e170bbu,0x103a59u}, value<53>{0x90a17688u,0x1042b5u},
		value<53>{0x32a17c55u,0x104b13u}, value<53>{0x47e18223u,0x105372u}, value<53>{0xd0a187f2u,0x105bd2u}, value<53>{0xcd218dc2u,0x106434u},
		value<53>{0x3da19393u,0x106c98u}, value<53>{0x22619964u,0x1074fdu}, value<53>{0x7b619f38u,0x107d63u}, value<53>{0x4961a50cu,0x1085cbu},
		value<53>{0x8c61aae1u,0x108e34u}, value<53>{0x44a1b0b7u,0x10969fu}, value<53>{0x7261b68eu,0x109f0bu}, value<53>{0x15e1bc66u,0x10a779u},
		value<53>{0x2f61c23fu,0x10afe8u}, value<53>{0xbf21c819u,0x10b858u}, value<53>{0xc561cdf5u,0x10c0cau}, value<53>{0x42a1d3d0u,0x10c93eu},
		value<53>{0x36a1d9aeu,0x10d1b3u}, value<53>{0xa221df8cu,0x10da29u}, value<53>{0x8521e56au,0x10e2a1u}, value<53>{0xdfa1eb4cu,0x10eb1au},
		value<53>{0xb2a1f12cu,0x10f395u}, value<53>{0xfda1f70eu,0x10fc11u}, value<53>{0xc121fcf2u,0x11048fu}, value<53>{0xfda202d6u,0x110d0eu},
		value<53>{0xb32208bcu,0x11158fu}, value<53>{0xe2220ea1u,0x111e11u}, value<53>{0x8a621489u,0x112695u}, value<53>{0xaca21a72u,0x112f1au},
		value<53>{0x4922205bu,0x1137a1u}, value<53>{0x5fe22645u,0x114029u}, value<53>{0xf1222c30u,0x1148b2u}, value<53>{0xfd22321du,0x11513du},
		value<53>{0x8462380bu,0x1159cau}, value<53>{0x87223df9u,0x116258u}, value<53>{0x056243e9u,0x116ae8u}, value<53>{0xffa249d9u,0x117378u},
		value<53>{0x75e24fcau,0x117c0bu}, value<53>{0x686255beu,0x11849fu}, value<53>{0xd7e25bb1u,0x118d34u}, value<53>{0xc42261a6u,0x1195cbu},
		value<53>{0x2da2679bu,0x119e64u}, value<53>{0x14626d92u,0x11a6feu}, value<53>{0x78e2738au,0x11af99u}, value<53>{0x5b627983u,0x11b836u},
		value<53>{0xbc227f7du,0x11c0d4u}, value<53>{0x9b628578u,0x11c974u}, value<53>{0xf9628b73u,0x11d215u}, value<53>{0xd6229171u,0x11dab8u},
		value<53>{0x3262976eu,0x11e35du}, value<53>{0x0de29d6eu,0x11ec03u}, value<53>{0x6962a36du,0x11f4aau}, value<53>{0x44a2a96fu,0x11fd53u},
		value<53>{0xa062af71u,0x1205fdu}, value<53>{0x7ca2b574u,0x120ea9u}, value<53>{0xd9a2bb79u,0x121756u}, value<53>{0xb7e2c17eu,0x122005u},
		value<53>{0x1762c784u,0x1228b6u}, value<53>{0xf862cd8bu,0x123167u}, value<53>{0x5b22d394u,0x123a1bu}, value<53>{0x4022d99du,0x1242d0u},
		value<53>{0xa762dfa8u,0x124b86u}, value<53>{0x9162e5b4u,0x12543eu}, value<53>{0xfe62ebc0u,0x125cf7u}, value<53>{0xee62f1cdu,0x1265b2u},
		value<53>{0x61a2f7ddu,0x126e6fu}, value<53>{0x58e2fdecu,0x12772du}, value<53>{0xd3e303fdu,0x127fecu}, value<53>{0xd3230a0fu,0x1288adu},
		value<53>{0x56e31022u,0x129170u}, value<53>{0x5f631636u,0x129a34u}, value<53>{0xece31c4au,0x12a2f9u}, value<53>{0xff632261u,0x12abc0u},
		value<53>{0x97a32878u,0x12b489u}, value<53>{0xb5a32e90u,0x12bd53u}, value<53>{0x59a334aau,0x12c61fu}, value<53>{0x84233ac4u,0x12ceecu},
		value<53>{0x352340dfu,0x12d7bbu}, value<53>{0x6ce346fbu,0x12e08bu}, value<53>{0x2ba34d19u,0x12e95du}, value<53>{0x71e35338u,0x12f230u},
		value<53>{0x3fe35957u,0x12fb05u}, value<53>{0x95a35f78u,0x1303dbu}, value<53>{0x73a36599u,0x130cb3u}, value<53>{0xd9e36bbdu,0x13158cu},
		value<53>{0xc92371e0u,0x131e67u}, value<53>{0x41237805u,0x132744u}, value<53>{0x42637e2bu,0x133022u}, value<53>{0xcd238452u,0x133901u},
		value<53>{0xe1a38a7bu,0x1341e2u}, value<53>{0x806390a3u,0x134ac5u}, value<53>{0xa92396ceu,0x1353a9u}, value<53>{0x5ca39cf9u,0x135c8fu},
		value<53>{0x9ae3a325u,0x136576u}, value<53>{0x6423a953u,0x136e5fu}, value<53>{0xb8e3af81u,0x137749u}, value<53>{0x9923b5b1u,0x138035u},
		value<53>{0x0563bbe2u,0x138923u}, value<53>{0xfde3c213u,0x139211u}, value<53>{0x82a3c846u,0x139b02u}, value<53>{0x9423ce7au,0x13a3f4u},
		value<53>{0x32a3d4afu,0x13ace8u}, value<53>{0x5e63dae5u,0x13b5ddu}, value<53>{0x17a3e11du,0x13bed4u}, value<53>{0x5ee3e754u,0x13c7ccu},
		value<53>{0x33e3ed8eu,0x13d0c6u}, value<53>{0x9763f3c8u,0x13d9c1u}, value<53>{0x8963fa03u,0x13e2beu}, value<53>{0x0a240040u,0x13ebbdu},
		value<53>{0x1a24067eu,0x13f4bdu}, value<53>{0xb9a40cbcu,0x13fdbeu}, value<53>{0xe8a412fcu,0x1406c1u}, value<53>{0xa7a4193du,0x140fc6u},
		value<53>{0xf6e41f7fu,0x1418ccu}, value<53>{0xd6a425c2u,0x1421d4u}, value<53>{0x47242c05u,0x142adeu}, value<53>{0x4864324bu,0x1433e9u},
		value<53>{0xdb243892u,0x143cf5u}, value<53>{0xffa43ed8u,0x144603u}, value<53>{0xb5a44522u,0x144f13u}, value<53>{0xfe244b6au,0x145824u},
		value<53>{0xd8a451b6u,0x146137u}, value<53>{0x46245801u,0x146a4cu}, value<53>{0x46645e4du,0x147362u}, value<53>{0xd9a4649cu,0x147c79u},
		value<53>{0x00a46aebu,0x148593u}, value<53>{0xbb64713bu,0x148eadu}, value<53>{0x0a24778cu,0x1497cau}, value<53>{0xed247ddeu,0x14a0e7u},
		value<53>{0x64a48432u,0x14aa07u}, value<53>{0x71248a86u,0x14b328u}, value<53>{0x12a490dbu,0x14bc4bu}, value<53>{0x49649733u,0x14c56fu},
		value<53>{0x16249d8au,0x14ce95u}, value<53>{0x78a4a3e3u,0x14d7bcu}, value<53>{0x7164aa3du,0x14e0e5u}, value<53>{0x00a4b098u,0x14ea10u},
		value<53>{0x26a4b6f4u,0x14f33cu}, value<53>{0xe3a4bd51u,0x14fc69u}, value<53>{0x37e4c3b0u,0x150599u}, value<53>{0x23e4ca0fu,0x150ecau},
		value<53>{0xa7a4d070u,0x1517fcu}, value<53>{0xc3a4d6d1u,0x152130u}, value<53>{0x77e4dd35u,0x152a66u}, value<53>{0xc524e398u,0x15339du},
		value<53>{0xab24e9fdu,0x153cd6u}, value<53>{0x2a64f063u,0x154611u}, value<53>{0x4324f6cbu,0x154f4du}, value<53>{0xf5e4fd33u,0x15588au},
		value<53>{0x42a5039cu,0x1561cau}, value<53>{0x29a50a07u,0x156b0bu}, value<53>{0xab651072u,0x15744du}, value<53>{0xc7e516e0u,0x157d91u},
		value<53>{0x7fe51d4du,0x1586d7u}, value<53>{0xd32523bcu,0x15901eu}, value<53>{0xc2252a2cu,0x159967u}, value<53>{0x4d25309eu,0x15a2b2u},
		value<53>{0x74a53710u,0x15abfeu}, value<53>{0x38a53d83u,0x15b54cu}, value<53>{0x996543f8u,0x15be9bu}, value<53>{0x97654a6eu,0x15c7ecu},
		value<53>{0x32e550e4u,0x15d13fu}, value<53>{0x6be5575du,0x15da93u}, value<53>{0x43255dd5u,0x15e3e9u}, value<53>{0xb8656450u,0x15ed40u},
		value<53>{0xcc656acbu,0x15f699u}, value<53>{0x7f257148u,0x15fff4u}, value<53>{0xd12577c5u,0x160950u}, value<53>{0xc2657e43u,0x1612aeu},
		value<53>{0x532584c4u,0x161c0eu}, value<53>{0x84258b44u,0x16256fu}, value<53>{0x552591c7u,0x162ed2u}, value<53>{0xc6e5984au,0x163836u},
		value<53>{0xd9659eceu,0x16419cu}, value<53>{0x8ce5a553u,0x164b04u}, value<53>{0xe1a5abdbu,0x16546du}, value<53>{0xd865b261u,0x165dd8u},
		value<53>{0x70a5b8ebu,0x166745u}, value<53>{0xab65bf75u,0x1670b3u}, value<53>{0x88a5c600u,0x167a23u}, value<53>{0x08a5cc8cu,0x168395u},
		value<53>{0x2ba5d319u,0x168d08u}, value<53>{0xf1e5d9a8u,0x16967cu}, value<53>{0x5be5e038u,0x169ff3u}, value<53>{0x69e5e6c8u,0x16a96bu},
		value<53>{0x1be5ed5bu,0x16b2e5u}, value<53>{0x72a5f3edu,0x16bc60u}, value<53>{0x6de5fa82u,0x16c5ddu}, value<53>{0x0e660117u,0x16cf5cu},
		value<53>{0x542607adu,0x16d8dcu}, value<53>{0x3f660e45u,0x16e25eu}, value<53>{0xd0a614deu,0x16ebe1u}, value<53>{0x08261b78u,0x16f567u},
		value<53>{0xe6262213u,0x16feedu}, value<53>{0x6ae628afu,0x170876u}, value<53>{0x96a62f4cu,0x171200u}, value<53>{0x69a635ebu,0x171b8cu},
		value<53>{0xe4663c8bu,0x172519u}, value<53>{0x0726432bu,0x172ea9u}, value<53>{0xd1e649ceu,0x173839u}, value<53>{0x45665070u,0x1741ccu},
		value<53>{0x61665715u,0x174b60u}, value<53>{0x26a65dbau,0x1754f6u}, value<53>{0x95266460u,0x175e8du}, value<53>{0xad266b09u,0x176826u},
		value<53>{0x6f6671b1u,0x1771c1u}, value<53>{0xdba6785bu,0x177b5du}, value<53>{0xf2667f07u,0x1784fbu}, value<53>{0xb42685b2u,0x178e9bu},
		value<53>{0x20a68c61u,0x17983du}, value<53>{0x38e6930eu,0x17a1e0u}, value<53>{0xfc6699bfu,0x17ab84u}, value<53>{0x6c26a070u,0x17b52bu},
		value<53>{0x8826a721u,0x17bed3u}, value<53>{0x5066add5u,0x17c87du}, value<53>{0xc5a6b48au,0x17d228u}, value<53>{0xe826bb3fu,0x17dbd5u},
		value<53>{0xb7e6c1f6u,0x17e584u}, value<53>{0x3566c8adu,0x17ef35u}, value<53>{0x60a6cf67u,0x17f8e7u}, value<53>{0x3a66d621u,0x18029bu},
		value<53>{0xc2a6dcddu,0x180c50u}, value<53>{0xf9e6e399u,0x181607u}, value<53>{0xe026ea56u,0x181fc0u}, value<53>{0x75a6f116u,0x18297bu},
		value<53>{0xbb26f7d6u,0x183337u}, value<53>{0xb0a6fe97u,0x183cf5u}, value<53>{0x5667055au,0x1846b5u}, value<53>{0xace70c1du,0x185076u},
		value<53>{0xb42712e2u,0x185a39u}, value<53>{0x6ca719a8u,0x1863feu}, value<53>{0xd6a7206fu,0x186dc4u}, value<53>{0xf2672737u,0x18778cu},
		value<53>{0xc0272e01u,0x188156u}, value<53>{0x406734cbu,0x188b22u}, value<53>{0x73273b98u,0x1894efu}, value<53>{0x59274264u,0x189ebeu},
		value<53>{0xf2274932u,0x18a88eu}, value<53>{0x3ea75002u,0x18b261u}, value<53>{0x3f2756d3u,0x18bc35u}, value<53>{0xf3e75da4u,0x18c60au},
		value<53>{0x5ce76477u,0x18cfe2u}, value<53>{0x7aa76b4bu,0x18d9bbu}, value<53>{0x4d677220u,0x18e396u}, value<53>{0xd56778f7u,0x18ed72u},
		value<53>{0x13277fcfu,0x18f751u}, value<53>{0x06e786a7u,0x190131u}, value<53>{0xb0a78d82u,0x190b12u}, value<53>{0x1127945cu,0x1914f6u},
		value<53>{0x28279b39u,0x191edbu}, value<53>{0xf667a217u,0x1928c1u}, value<53>{0x7c27a8f5u,0x1932aau}, value<53>{0xb967afd6u,0x193c94u},
		value<53>{0xaee7b6b6u,0x194680u}, value<53>{0x5c67bd99u,0x19506eu}, value<53>{0xc2a7c47cu,0x195a5du}, value<53>{0xe1a7cb61u,0x19644eu},
		value<53>{0xb9e7d248u,0x196e41u}, value<53>{0x4be7d92eu,0x197836u}, value<53>{0x9767e016u,0x19822cu}, value<53>{0x9ce7e700u,0x198c24u},
		value<53>{0x5ce7edebu,0x19961eu}, value<53>{0xd7a7f4d7u,0x19a019u}, value<53>{0x0d67fbc4u,0x19aa17u}, value<53>{0xfe6802b2u,0x19b415u},
		value<53>{0xaae809a2u,0x19be16u}, value<53>{0x13681092u,0x19c819u}, value<53>{0x37e81784u,0x19d21du}, value<53>{0x18e81e78u,0x19dc23u},
		value<53>{0xb6e8256cu,0x19e62au}, value<53>{0x11e82c61u,0x19f034u}, value<53>{0x2a283358u,0x19fa3fu}, value<53>{0x00283a50u,0x1a044cu},
		value<53>{0x94284149u,0x1a0e5au}, value<53>{0xe6684844u,0x1a186au}, value<53>{0xf7684f3fu,0x1a227cu}, value<53>{0xc728563cu,0x1a2c90u},
		value<53>{0x56285d3au,0x1a36a6u}, value<53>{0xa4a86439u,0x1a40bdu}, value<53>{0xb2e86b3au,0x1a4ad6u}, value<53>{0x8168723bu,0x1a54f1u},
		value<53>{0x1028793fu,0x1a5f0eu}, value<53>{0x5fe88042u,0x1a692cu}, value<53>{0x70688747u,0x1a734cu}, value<53>{0x42288e4eu,0x1a7d6eu},
		value<53>{0xd5a89556u,0x1a8791u}, value<53>{0x2b289c5fu,0x1a91b7u}, value<53>{0x42e8a369u,0x1a9bdeu}, value<53>{0x1d28aa74u,0x1aa607u},
		value<53>{0xba28b181u,0x1ab031u}, value<53>{0x1a68b88eu,0x1aba5eu}, value<53>{0x3de8bf9eu,0x1ac48cu}, value<53>{0x2568c6aeu,0x1acebcu},
		value<53>{0xd0e8cdc0u,0x1ad8edu}, value<53>{0x40e8d4d2u,0x1ae321u}, value<53>{0x7568dbe6u,0x1aed56u}, value<53>{0x6ee8e2fbu,0x1af78du},
		value<53>{0x2da8ea12u,0x1b01c6u}, value<53>{0xb228f129u,0x1b0c00u}, value<53>{0xfc68f843u,0x1b163cu}, value<53>{0x0d28ff5cu,0x1b207bu},
		value<53>{0xe4290678u,0x1b2abau}, value<53>{0x82290d94u,0x1b34fcu}, value<53>{0xe72914b2u,0x1b3f3fu}, value<53>{0x13a91bd1u,0x1b4985u},
		value<53>{0x07e922f1u,0x1b53ccu}, value<53>{0xc4292a13u,0x1b5e14u}, value<53>{0x48e93135u,0x1b685fu}, value<53>{0x9629385au,0x1b72abu},
		value<53>{0xaca93f7eu,0x1b7cf9u}, value<53>{0x8c2946a6u,0x1b8749u}, value<53>{0x35a94dccu,0x1b919bu}, value<53>{0xa8a954f6u,0x1b9beeu},
		value<53>{0xe6295c20u,0x1ba643u}, value<53>{0xee29634bu,0x1bb09au}, value<53>{0xc0e96a78u,0x1bbaf3u}, value<53>{0x5ee971a6u,0x1bc54eu},
		value<53>{0xc86978d5u,0x1bcfaau}, value<53>{0xfda98005u,0x1bda08u}, value<53>{0xfee98737u,0x1be468u}, value<53>{0xcca98e6au,0x1beecau},
		value<53>{0x6729959eu,0x1bf92eu}, value<53>{0xcea99cd3u,0x1c0393u}, value<53>{0x0369a40au,0x1c0dfbu}, value<53>{0x05e9ab42u,0x1c1864u},
		value<53>{0xd669b27bu,0x1c22ceu}, value<53>{0x7529b9b5u,0x1c2d3bu}, value<53>{0xe269c0f1u,0x1c37a9u}, value<53>{0x1ea9c82eu,0x1c421au},
		value<53>{0x2a29cf6cu,0x1c4c8cu}, value<53>{0x0529d6abu,0x1c5700u}, value<53>{0xafe9ddecu,0x1c6175u}, value<53>{0x2ae9e52eu,0x1c6bedu},
		value<53>{0x7669ec71u,0x1c7666u}, value<53>{0x92a9f3b5u,0x1c80e1u}, value<53>{0x7fe9fafbu,0x1c8b5eu}, value<53>{0x3eaa0242u,0x1c95ddu},
		value<53>{0xcf2a098bu,0x1ca05du}, value<53>{0x31ea10d3u,0x1caae0u}, value<53>{0x66aa181fu,0x1cb564u}, value<53>{0x6e6a1f6au,0x1cbfeau},
		value<53>{0x48ea26b8u,0x1cca72u}, value<53>{0xf6ea2e06u,0x1cd4fbu}, value<53>{0x786a3556u,0x1cdf87u}, value<53>{0xcdea3ca7u,0x1cea14u},
		value<53>{0xf7aa43fau,0x1cf4a3u}, value<53>{0xf62a4b4du,0x1cff34u}, value<53>{0xc96a52a1u,0x1d09c7u}, value<53>{0x71aa59f8u,0x1d145cu},
		value<53>{0xefaa6150u,0x1d1ef2u}, value<53>{0x43aa68a8u,0x1d298bu}, value<53>{0x6daa7002u,0x1d3425u}, value<53>{0x6e2a775du,0x1d3ec1u},
		value<53>{0x456a7ebau,0x1d495fu}, value<53>{0xf3ea8617u,0x1d53feu}, value<53>{0x79aa8d77u,0x1d5ea0u}, value<53>{0xd76a94d7u,0x1d6943u},
		value<53>{0x0d2a9c38u,0x1d73e9u}, value<53>{0x1b2aa39cu,0x1d7e90u}, value<53>{0x022aaaffu,0x1d8939u}, value<53>{0xc1eab265u,0x1d93e3u},
		value<53>{0x5b2ab9ccu,0x1d9e90u}, value<53>{0xce2ac134u,0x1da93eu}, value<53>{0x1b2ac89du,0x1db3efu}, value<53>{0x426ad008u,0x1dbea1u},
		value<53>{0x446ad773u,0x1dc955u}, value<53>{0x212adee1u,0x1dd40bu}, value<53>{0xd96ae64fu,0x1ddec2u}, value<53>{0x6d2aedbfu,0x1de97cu},
		value<53>{0xdceaf530u,0x1df437u}, value<53>{0x28eafca2u,0x1dfef5u}, value<53>{0x516b0416u,0x1e09b4u}, value<53>{0x56eb0b8bu,0x1e1475u},
		value<53>{0x39ab1301u,0x1e1f38u}, value<53>{0xf9eb1a78u,0x1e29fcu}, value<53>{0x97eb21f1u,0x1e34c3u}, value<53>{0x142b296bu,0x1e3f8cu},
		value<53>{0x6eeb30e7u,0x1e4a56u}, value<53>{0xa8ab3863u,0x1e5522u}, value<53>{0xc16b3fe1u,0x1e5ff0u}, value<53>{0xb9ab4761u,0x1e6ac0u},
		value<53>{0x91eb4ee1u,0x1e7592u}, value<53>{0x4a2b5663u,0x1e8066u}, value<53>{0xe2eb5de6u,0x1e8b3bu}, value<53>{0x5c6b656au,0x1e9613u},
		value<53>{0xb6eb6cf1u,0x1ea0ecu}, value<53>{0xf32b7477u,0x1eabc7u}, value<53>{0x10eb7c00u,0x1eb6a5u}, value<53>{0x10eb8389u,0x1ec184u},
		value<53>{0xf32b8b15u,0x1ecc64u}, value<53>{0xb86b92a0u,0x1ed747u}, value<53>{0x606b9a2fu,0x1ee22cu}, value<53>{0xec2ba1bdu,0x1eed12u},
		value<53>{0x5b6ba94du,0x1ef7fbu}, value<53>{0xaeabb0dfu,0x1f02e5u}, value<53>{0xe66bb872u,0x1f0dd1u}, value<53>{0x02ebc006u,0x1f18c0u},
		value<53>{0x046bc79cu,0x1f23b0u}, value<53>{0xeb6bcf32u,0x1f2ea1u}, value<53>{0xb7ebd6cau,0x1f3995u}, value<53>{0x6a6bde64u,0x1f448bu},
		value<53>{0x036be5feu,0x1f4f83u}, value<53>{0x82ebed9bu,0x1f5a7cu}, value<53>{0xe9abf538u,0x1f6577u}, value<53>{0x37abfcd7u,0x1f7075u},
		value<53>{0x6d6c0476u,0x1f7b74u}, value<53>{0x8aec0c18u,0x1f8675u}, value<53>{0x90ec13bbu,0x1f9178u}, value<53>{0x7fac1b5eu,0x1f9c7du},
		value<53>{0x572c2304u,0x1fa784u}, value<53>{0x182c2aabu,0x1fb28du}, value<53>{0xc2ec3253u,0x1fbd97u}, value<53>{0x57ac39fbu,0x1fc8a4u},
		value<53>{0xd66c41a7u,0x1fd3b2u}, value<53>{0x402c4952u,0x1fdec3u}, value<53>{0x94ac5100u,0x1fe9d5u}, value<53>{0xd4ac58aeu,0x1ff4e9u},
	};
	std::copy(std::begin(mem_init_3), std::end(mem_init_3), &memory_p_exptab.data[0]);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:145.9-145.74
	static const value<53> mem_init_4[1024] {
		value<53>{0x001ffc01u,0x000000u}, value<53>{0x005ff404u,0x0007ffu}, value<53>{0x015fec0du,0x000ffcu}, value<53>{0x049fe419u,0x0017f7u},
		value<53>{0x0adfdc28u,0x001ff0u}, value<53>{0x14dfd43cu,0x0027e7u}, value<53>{0x23dfcc55u,0x002fdcu}, value<53>{0x391fc46fu,0x0037cfu},
		value<53>{0x54dfbc90u,0x003fc0u}, value<53>{0x78dfb4b3u,0x0047afu}, value<53>{0xa59facdau,0x004f9cu}, value<53>{0xdc1fa506u,0x005787u},
		value<53>{0x1d9f9d35u,0x005f71u}, value<53>{0x6adf9568u,0x006758u}, value<53>{0xc4df8d9fu,0x006f3du}, value<53>{0x2c9f85d9u,0x007721u},
		value<53>{0xa2df7e18u,0x007f02u}, value<53>{0x28df765au,0x0086e2u}, value<53>{0xbf5f6ea1u,0x008ebfu}, value<53>{0x679f66eau,0x00969bu},
		value<53>{0x221f5f39u,0x009e75u}, value<53>{0xf05f5789u,0x00a64cu}, value<53>{0xd29f4fdfu,0x00ae22u}, value<53>{0xca5f4838u,0x00b5f6u},
		value<53>{0xd85f4095u,0x00bdc8u}, value<53>{0xfd9f38f5u,0x00c598u}, value<53>{0x3adf3159u,0x00cd67u}, value<53>{0x911f29c1u,0x00d533u},
		value<53>{0x015f222du,0x00dcfeu}, value<53>{0x8c9f1a9cu,0x00e4c6u}, value<53>{0x339f130eu,0x00ec8du}, value<53>{0xf71f0b86u,0x00f451u},
		value<53>{0xd89f03ffu,0x00fc14u}, value<53>{0xd85efc7eu,0x0103d5u}, value<53>{0xf7def4ffu,0x010b94u}, value<53>{0x379eed84u,0x011352u},
		value<53>{0x989ee60du,0x011b0du}, value<53>{0x1bdede9au,0x0122c7u}, value<53>{0xc25ed729u,0x012a7eu}, value<53>{0x8c9ecfbcu,0x013234u},
		value<53>{0x7b9ec854u,0x0139e8u}, value<53>{0x909ec0efu,0x01419au}, value<53>{0xcc5eb98du,0x01494au}, value<53>{0x2f9eb22eu,0x0150f9u},
		value<53>{0xbb1eaad4u,0x0158a5u}, value<53>{0x701ea37cu,0x016050u}, value<53>{0x4f1e9c29u,0x0167f9u}, value<53>{0x595e94d9u,0x016fa0u},
		value<53>{0x8f9e8d8bu,0x017745u}, value<53>{0xf25e8643u,0x017ee8u}, value<53>{0x831e7efdu,0x01868au}, value<53>{0x425e77bbu,0x018e2au},
		value<53>{0x311e707bu,0x0195c8u}, value<53>{0x4fde6941u,0x019d64u}, value<53>{0xa01e6208u,0x01a4feu}, value<53>{0x221e5ad4u,0x01ac97u},
		value<53>{0xd71e53a3u,0x01b42du}, value<53>{0xbfde4c75u,0x01bbc2u}, value<53>{0xdd1e454bu,0x01c355u}, value<53>{0x2fde3e24u,0x01cae7u},
		value<53>{0xb8de3700u,0x01d276u}, value<53>{0x78de2fe0u,0x01da04u}, value<53>{0x70de28c3u,0x01e190u}, value<53>{0xa19e21aau,0x01e91au},
		value<53>{0x0c1e1a94u,0x01f0a3u}, value<53>{0xb11e1380u,0x01f829u}, value<53>{0x911e0c72u,0x01ffaeu}, value<53>{0xad9e0565u,0x020731u},
		value<53>{0x06ddfe5cu,0x020eb3u}, value<53>{0x9dddf757u,0x021632u}, value<53>{0x739df054u,0x021db0u}, value<53>{0x889de955u,0x02252cu},
		value<53>{0xdddde25au,0x022ca6u}, value<53>{0x745ddb61u,0x02341fu}, value<53>{0x4c9dd46cu,0x023b96u}, value<53>{0x679dcd7au,0x02430bu},
		value<53>{0xc61dc68bu,0x024a7eu}, value<53>{0x68ddbf9fu,0x0251f0u}, value<53>{0x509db8b7u,0x025960u}, value<53>{0x7e5db1d2u,0x0260ceu},
		value<53>{0xf2ddaaf0u,0x02683au}, value<53>{0xaedda411u,0x026fa5u}, value<53>{0xb31d9d36u,0x02770eu}, value<53>{0x009d965du,0x027e76u},
		value<53>{0x97dd8f88u,0x0285dbu}, value<53>{0x79dd88b6u,0x028d3fu}, value<53>{0xa75d81e7u,0x0294a1u}, value<53>{0x211d7b1cu,0x029c02u},
		value<53>{0xe81d7452u,0x02a360u}, value<53>{0xfc9d6d8du,0x02aabdu}, value<53>{0x5fdd66cau,0x02b219u}, value<53>{0x125d600cu,0x02b973u},
		value<53>{0x155d594eu,0x02c0cbu}, value<53>{0x68dd5296u,0x02c821u}, value<53>{0x0e5d4be0u,0x02cf76u}, value<53>{0x065d452cu,0x02d6c9u},
		value<53>{0x515d3e7du,0x02de1au}, value<53>{0xf09d37d0u,0x02e569u}, value<53>{0xe49d3126u,0x02ecb7u}, value<53>{0x2e1d2a7fu,0x02f404u},
		value<53>{0xcddd23dbu,0x02fb4eu}, value<53>{0xc49d1d3au,0x030297u}, value<53>{0x131d169du,0x0309dfu}, value<53>{0xba5d1002u,0x031124u},
		value<53>{0xbadd096au,0x031868u}, value<53>{0x155d02d6u,0x031fabu}, value<53>{0xcadcfc43u,0x0326ebu}, value<53>{0xdb9cf5b5u,0x032e2au},
		value<53>{0x48dcef29u,0x033568u}, value<53>{0x131ce8a0u,0x033ca4u}, value<53>{0x3b1ce21au,0x0343deu}, value<53>{0xc19cdb97u,0x034b16u},
		value<53>{0xa75cd517u,0x03524du}, value<53>{0xed1cce9au,0x035982u}, value<53>{0x939cc820u,0x0360b6u}, value<53>{0x9b9cc1a8u,0x0367e8u},
		value<53>{0x059cbb34u,0x036f19u}, value<53>{0xd29cb4c2u,0x037647u}, value<53>{0x031cae54u,0x037d75u}, value<53>{0x981ca7e8u,0x0384a0u},
		value<53>{0x921ca17fu,0x038bcau}, value<53>{0xf1dc9b19u,0x0392f2u}, value<53>{0xb81c94b6u,0x039a19u}, value<53>{0xe59c8e55u,0x03a13eu},
		value<53>{0x7adc87f8u,0x03a862u}, value<53>{0x78dc819eu,0x03af84u}, value<53>{0xe05c7b45u,0x03b6a4u}, value<53>{0xb19c74f1u,0x03bdc3u},
		value<53>{0xeddc6e9fu,0x03c4e0u}, value<53>{0x959c684fu,0x03cbfcu}, value<53>{0xa95c6202u,0x03d316u}, value<53>{0x29dc5bb9u,0x03da2fu},
		value<53>{0x181c5572u,0x03e146u}, value<53>{0x749c4f2du,0x03e85bu}, value<53>{0x3fdc48ecu,0x03ef6fu}, value<53>{0x7adc42aeu,0x03f681u},
		value<53>{0x265c3c71u,0x03fd92u}, value<53>{0x429c3639u,0x0404a1u}, value<53>{0xd0dc3002u,0x040baeu}, value<53>{0xd15c29ceu,0x0412bau},
		value<53>{0x44dc239du,0x0419c5u}, value<53>{0x2c1c1d6fu,0x0420ceu}, value<53>{0x87dc1743u,0x0427d5u}, value<53>{0x589c111bu,0x042edbu},
		value<53>{0x9f5c0af4u,0x0435dfu}, value<53>{0x5c5c04d1u,0x043ce2u}, value<53>{0x909bfeb0u,0x0443e3u}, value<53>{0x3c9bf892u,0x044ae3u},
		value<53>{0x611bf277u,0x0451e1u}, value<53>{0xfedbec5eu,0x0458ddu}, value<53>{0x165be648u,0x045fd9u}, value<53>{0xa85be034u,0x0466d2u},
		value<53>{0xb55bda24u,0x046dcau}, value<53>{0x3e5bd415u,0x0474c1u}, value<53>{0x439bce0au,0x047bb6u}, value<53>{0xc61bc801u,0x0482a9u},
		value<53>{0xc65bc1fbu,0x04899bu}, value<53>{0x451bbbf7u,0x04908cu}, value<53>{0x42dbb5f6u,0x04977bu}, value<53>{0xc05baff7u,0x049e68u},
		value<53>{0xbe1ba9fcu,0x04a554u}, value<53>{0x3d1ba402u,0x04ac3fu}, value<53>{0x3d9b9e0cu,0x04b328u}, value<53>{0xc09b9817u,0x04ba0fu},
		value<53>{0xc65b9226u,0x04c0f5u}, value<53>{0x4fdb8c36u,0x04c7dau}, value<53>{0x5d5b864bu,0x04cebdu}, value<53>{0xf01b8060u,0x04d59eu},
		value<53>{0x081b7a79u,0x04dc7fu}, value<53>{0xa65b7494u,0x04e35du}, value<53>{0xcb5b6eb2u,0x04ea3au}, value<53>{0x77db68d2u,0x04f116u},
		value<53>{0xac5b62f5u,0x04f7f0u}, value<53>{0x699b5d19u,0x04fec9u}, value<53>{0xafdb5742u,0x0505a0u}, value<53>{0x805b516cu,0x050c76u},
		value<53>{0xdb5b4b98u,0x05134au}, value<53>{0xc15b45c8u,0x051a1du}, value<53>{0x335b3ff9u,0x0520efu}, value<53>{0x319b3a2eu,0x0527bfu},
		value<53>{0xbd1b3464u,0x052e8du}, value<53>{0xd61b2e9du,0x05355au}, value<53>{0x7d5b28d8u,0x053c26u}, value<53>{0xb35b2317u,0x0542f0u},
		value<53>{0x791b1d56u,0x0549b9u}, value<53>{0xce9b179au,0x055080u}, value<53>{0xb51b11dfu,0x055746u}, value<53>{0x2cdb0c27u,0x055e0bu},
		value<53>{0x369b0670u,0x0564ceu}, value<53>{0xd29b00bdu,0x056b8fu}, value<53>{0x01dafb0cu,0x057250u}, value<53>{0xc4daf55eu,0x05790eu},
		value<53>{0x1c5aefb1u,0x057fccu}, value<53>{0x089aea07u,0x058688u}, value<53>{0x8a5ae45fu,0x058d42u}, value<53>{0xa21adebau,0x0593fbu},
		value<53>{0x509ad918u,0x059ab3u}, value<53>{0x969ad377u,0x05a169u}, value<53>{0x745acdd9u,0x05a81eu}, value<53>{0xea9ac83du,0x05aed1u},
		value<53>{0xf9dac2a4u,0x05b583u}, value<53>{0xa2dabd0du,0x05bc34u}, value<53>{0xe61ab778u,0x05c2e3u}, value<53>{0xc41ab1e5u,0x05c991u},
		value<53>{0x3d5aac56u,0x05d03eu}, value<53>{0x52daa6c8u,0x05d6e9u}, value<53>{0x04daa13cu,0x05dd93u}, value<53>{0x53da9bb3u,0x05e43bu},
		value<53>{0x409a962cu,0x05eae2u}, value<53>{0xcb9a90a8u,0x05f187u}, value<53>{0xf59a8b26u,0x05f82bu}, value<53>{0xbf1a85a5u,0x05feceu},
		value<53>{0x285a8028u,0x060570u}, value<53>{0x325a7aadu,0x060c10u}, value<53>{0xdd9a7533u,0x0612aeu}, value<53>{0x2a5a6fbcu,0x06194cu},
		value<53>{0x195a6a48u,0x061fe8u}, value<53>{0xab5a64d5u,0x062682u}, value<53>{0xe09a5f65u,0x062d1bu}, value<53>{0xb9da59f8u,0x0633b3u},
		value<53>{0x37da548bu,0x063a4au}, value<53>{0x5a9a4f22u,0x0640dfu}, value<53>{0x231a49bbu,0x064773u}, value<53>{0x91da4456u,0x064e05u},
		value<53>{0xa75a3ef3u,0x065496u}, value<53>{0x641a3993u,0x065b26u}, value<53>{0xc8da3434u,0x0661b4u}, value<53>{0xd5da2ed7u,0x066841u},
		value<53>{0x8b9a297eu,0x066ecdu}, value<53>{0xeb1a2426u,0x067557u}, value<53>{0xf49a1ed1u,0x067be0u}, value<53>{0xa8da197du,0x068268u},
		value<53>{0x081a142cu,0x0688efu}, value<53>{0x131a0edcu,0x068f74u}, value<53>{0xca1a0990u,0x0695f7u}, value<53>{0x2e1a0445u,0x069c7au},
		value<53>{0x3f59fefcu,0x06a2fbu}, value<53>{0xfe59f9b5u,0x06a97au}, value<53>{0x6b99f472u,0x06aff9u}, value<53>{0x8819ef2fu,0x06b676u},
		value<53>{0x53d9e9eeu,0x06bcf2u}, value<53>{0xcf59e4b1u,0x06c36cu}, value<53>{0xfb99df75u,0x06c9e5u}, value<53>{0xd8d9da3cu,0x06d05du},
		value<53>{0x67d9d503u,0x06d6d4u}, value<53>{0xa899cfceu,0x06dd49u}, value<53>{0x9c19ca9bu,0x06e3bdu}, value<53>{0x42d9c569u,0x06ea30u},
		value<53>{0x9d19c03au,0x06f0a1u}, value<53>{0xab99bb0du,0x06f711u}, value<53>{0x6ed9b5e2u,0x06fd80u}, value<53>{0xe759b0b9u,0x0703edu},
		value<53>{0x1599ab91u,0x070a5au}, value<53>{0xf9d9a66du,0x0710c4u}, value<53>{0x9519a14au,0x07172eu}, value<53>{0xe7999c2au,0x071d96u},
		value<53>{0xf219970au,0x0723fdu}, value<53>{0xb49991eeu,0x072a63u}, value<53>{0x30198cd3u,0x0730c8u}, value<53>{0x64d987bbu,0x07372bu},
		value<53>{0x539982a4u,0x073d8du}, value<53>{0xfc997d90u,0x0743edu}, value<53>{0x6099787du,0x074a4du}, value<53>{0x7fd9736cu,0x0750abu},
		value<53>{0x5ad96e5eu,0x075708u}, value<53>{0xf2596952u,0x075d63u}, value<53>{0x46d96447u,0x0763beu}, value<53>{0x58995f3fu,0x076a17u},
		value<53>{0x28595a38u,0x07706fu}, value<53>{0xb6595533u,0x0776c5u}, value<53>{0x03195032u,0x077d1bu}, value<53>{0x0f994b30u,0x07836fu},
		value<53>{0xdb994632u,0x0789c1u}, value<53>{0x68194136u,0x079013u}, value<53>{0xb5993c3au,0x079663u}, value<53>{0xc4193743u,0x079cb2u},
		value<53>{0x94d9324bu,0x07a300u}, value<53>{0x27992d57u,0x07a94du}, value<53>{0x7d592864u,0x07af98u}, value<53>{0x96592373u,0x07b5e2u},
		value<53>{0x73191e84u,0x07bc2bu}, value<53>{0x14191997u,0x07c273u}, value<53>{0x79d914acu,0x07c8b9u}, value<53>{0xa4d90fc3u,0x07cefeu},
		value<53>{0x95990adcu,0x07d542u}, value<53>{0x4c9905f7u,0x07db85u}, value<53>{0xca590113u,0x07e1c6u}, value<53>{0x0f18fc31u,0x07e807u},
		value<53>{0x1b58f752u,0x07ee46u}, value<53>{0xefd8f275u,0x07f483u}, value<53>{0x8d18ed99u,0x07fac0u}, value<53>{0xf358e8beu,0x0800fbu},
		value<53>{0x22d8e3e7u,0x080736u}, value<53>{0x1c98df11u,0x080d6fu}, value<53>{0xe0d8da3cu,0x0813a6u}, value<53>{0x6fd8d56au,0x0819ddu},
		value<53>{0xca58d09au,0x082012u}, value<53>{0xf0d8cbcbu,0x082646u}, value<53>{0xe398c6feu,0x082c79u}, value<53>{0xa318c234u,0x0832abu},
		value<53>{0x3018bd6au,0x0838dcu}, value<53>{0x8a98b8a3u,0x083f0bu}, value<53>{0xb358b3deu,0x084539u}, value<53>{0xaad8af1au,0x084b66u},
		value<53>{0x7158aa58u,0x085192u}, value<53>{0x0758a599u,0x0857bdu}, value<53>{0x6d98a0dbu,0x085de6u}, value<53>{0xa4589c1eu,0x08640eu},
		value<53>{0xabd89764u,0x086a35u}, value<53>{0x84d892acu,0x08705bu}, value<53>{0x2fd88df5u,0x087680u}, value<53>{0xad18893fu,0x087ca3u},
		value<53>{0xfcd8848du,0x0882c5u}, value<53>{0x20187fdbu,0x0888e7u}, value<53>{0x16d87b2cu,0x088f07u}, value<53>{0xe1d8767eu,0x089525u},
		value<53>{0x815871d2u,0x089b43u}, value<53>{0xf5d86d28u,0x08a15fu}, value<53>{0x3fd86880u,0x08a77bu}, value<53>{0x5fd863d8u,0x08ad95u},
		value<53>{0x55d85f34u,0x08b3aeu}, value<53>{0x22d85a91u,0x08b9c6u}, value<53>{0xc71855f0u,0x08bfdcu}, value<53>{0x43185150u,0x08c5f2u},
		value<53>{0x97184cb2u,0x08cc06u}, value<53>{0xc3984816u,0x08d219u}, value<53>{0xc918437cu,0x08d82bu}, value<53>{0xa8183ee3u,0x08de3cu},
		value<53>{0x60d83a4cu,0x08e44cu}, value<53>{0xf3d835b7u,0x08ea5au}, value<53>{0x61983124u,0x08f068u}, value<53>{0xaa982c93u,0x08f674u},
		value<53>{0xcf582802u,0x08fc7fu}, value<53>{0xcfd82374u,0x090289u}, value<53>{0xacd81ee8u,0x090892u}, value<53>{0x66d81a5du,0x090e9au},
		value<53>{0xfe1815d3u,0x0914a0u}, value<53>{0x72d8114du,0x091aa6u}, value<53>{0xc6180cc7u,0x0920aau}, value<53>{0xf7d80843u,0x0926adu},
		value<53>{0x089803c0u,0x092cb0u}, value<53>{0xf897ff40u,0x0932b0u}, value<53>{0xc897fac2u,0x0938b0u}, value<53>{0x7917f644u,0x093eafu},
		value<53>{0x0a17f1c8u,0x0944adu}, value<53>{0x7c17ed4fu,0x094aa9u}, value<53>{0xcfd7e8d6u,0x0950a4u}, value<53>{0x0557e460u,0x09569fu},
		value<53>{0x1d57dfecu,0x095c98u}, value<53>{0x1857db78u,0x096290u}, value<53>{0xf657d706u,0x096886u}, value<53>{0xb7d7d297u,0x096e7cu},
		value<53>{0x5d97ce28u,0x097471u}, value<53>{0xe797c9bcu,0x097a64u}, value<53>{0x5697c551u,0x098057u}, value<53>{0xaad7c0e8u,0x098648u},
		value<53>{0xe4d7bc80u,0x098c38u}, value<53>{0x04d7b81au,0x099228u}, value<53>{0x0b57b3b5u,0x099816u}, value<53>{0xf897af53u,0x099e02u},
		value<53>{0xcd57aaf2u,0x09a3eeu}, value<53>{0x89d7a692u,0x09a9d9u}, value<53>{0x2e57a234u,0x09afc3u}, value<53>{0xbb579dd8u,0x09b5abu},
		value<53>{0x3157997eu,0x09bb93u}, value<53>{0x90d79524u,0x09c179u}, value<53>{0xd9d790cdu,0x09c75eu}, value<53>{0x0d178c77u,0x09cd43u},
		value<53>{0x2ad78822u,0x09d326u}, value<53>{0x335783d0u,0x09d908u}, value<53>{0x27577f7fu,0x09dee9u}, value<53>{0x07177b30u,0x09e4c9u},
		value<53>{0xd31776e1u,0x09eaa7u}, value<53>{0x8b577295u,0x09f085u}, value<53>{0x30976e4au,0x09f662u}, value<53>{0xc3176a01u,0x09fc3du},
		value<53>{0x435765b9u,0x0a0218u}, value<53>{0xb1976174u,0x0a07f1u}, value<53>{0x0e975d2eu,0x0a0dcau}, value<53>{0x5a1758ecu,0x0a13a1u},
		value<53>{0x951754aau,0x0a1977u}, value<53>{0xbf97506bu,0x0a1f4cu}, value<53>{0xda574c2cu,0x0a2520u}, value<53>{0xe55747efu,0x0a2af3u},
		value<53>{0xe11743b4u,0x0a30c5u}, value<53>{0xce173f7bu,0x0a3696u}, value<53>{0xacd73b42u,0x0a3c66u}, value<53>{0x7d57370cu,0x0a4235u},
		value<53>{0x405732d6u,0x0a4803u}, value<53>{0xf5d72ea3u,0x0a4dcfu}, value<53>{0x9e972a71u,0x0a539bu}, value<53>{0x3ad72640u,0x0a5966u},
		value<53>{0xcad72211u,0x0a5f2fu}, value<53>{0x4f171de4u,0x0a64f8u}, value<53>{0xc81719b8u,0x0a6abfu}, value<53>{0x3617158du,0x0a7086u},
		value<53>{0x99571164u,0x0a764bu}, value<53>{0xf2570d3du,0x0a7c0fu}, value<53>{0x41970916u,0x0a81d3u}, value<53>{0x871704f2u,0x0a8795u},
		value<53>{0xc39700cfu,0x0a8d56u}, value<53>{0xf756fcaeu,0x0a9316u}, value<53>{0x22d6f88du,0x0a98d6u}, value<53>{0x4616f46fu,0x0a9e94u},
		value<53>{0x61d6f052u,0x0aa451u}, value<53>{0x7656ec36u,0x0aaa0du}, value<53>{0x83d6e81cu,0x0aafc8u}, value<53>{0x8ad6e404u,0x0ab582u},
		value<53>{0x8bd6dfecu,0x0abb3bu}, value<53>{0x86d6dbd6u,0x0ac0f3u}, value<53>{0x7c56d7c2u,0x0ac6aau}, value<53>{0x6cd6d3afu,0x0acc60u},
		value<53>{0x5896cf9eu,0x0ad215u}, value<53>{0x4016cb8du,0x0ad7c9u}, value<53>{0x2356c780u,0x0add7cu}, value<53>{0x0356c372u,0x0ae32eu},
		value<53>{0xdfd6bf66u,0x0ae8deu}, value<53>{0xb956bb5du,0x0aee8eu}, value<53>{0x9096b753u,0x0af43du}, value<53>{0x6556b34cu,0x0af9ebu},
		value<53>{0x3856af47u,0x0aff98u}, value<53>{0x0a16ab41u,0x0b0544u}, value<53>{0xda56a73fu,0x0b0aeeu}, value<53>{0xaa16a33du,0x0b1098u},
		value<53>{0x79569f3du,0x0b1641u}, value<53>{0x48969b3fu,0x0b1be9u}, value<53>{0x18569740u,0x0b2190u}, value<53>{0xe8569345u,0x0b2735u},
		value<53>{0xb9968f4au,0x0b2cdau}, value<53>{0x8c168b51u,0x0b327eu}, value<53>{0x60568759u,0x0b3821u}, value<53>{0x36968363u,0x0b3dc3u},
		value<53>{0x0f567f6eu,0x0b4364u}, value<53>{0xead67b7au,0x0b4903u}, value<53>{0xc9567788u,0x0b4ea2u}, value<53>{0xab567397u,0x0b5440u},
		value<53>{0x91166fa8u,0x0b59ddu}, value<53>{0x7b166bbau,0x0b5f79u}, value<53>{0x699667cdu,0x0b6514u}, value<53>{0x5cd663e1u,0x0b6aaeu},
		value<53>{0x55165ff8u,0x0b7047u}, value<53>{0x53165c0fu,0x0b75dfu}, value<53>{0x56d65828u,0x0b7b76u}, value<53>{0x60d65442u,0x0b810cu},
		value<53>{0x7156505du,0x0b86a1u}, value<53>{0x88964c7bu,0x0b8c35u}, value<53>{0xa7564898u,0x0b91c8u}, value<53>{0xcd5644b8u,0x0b975au},
		value<53>{0xfb5640d9u,0x0b9cebu}, value<53>{0x31963cfcu,0x0ba27cu}, value<53>{0x7096391fu,0x0ba80bu}, value<53>{0xb8563543u,0x0bad99u},
		value<53>{0x0916316bu,0x0bb327u}, value<53>{0x63d62d91u,0x0bb8b3u}, value<53>{0xc81629bbu,0x0bbe3eu}, value<53>{0x36d625e5u,0x0bc3c9u},
		value<53>{0xb0162210u,0x0bc952u}, value<53>{0x34161e3eu,0x0bcedbu}, value<53>{0xc3961a6bu,0x0bd462u}, value<53>{0x5e56169bu,0x0bd9e9u},
		value<53>{0x051612ccu,0x0bdf6fu}, value<53>{0xb8160effu,0x0be4f3u}, value<53>{0x77d60b31u,0x0bea77u}, value<53>{0x44160767u,0x0beffau},
		value<53>{0x1dd6039du,0x0bf57cu}, value<53>{0x0515ffd4u,0x0bfafdu}, value<53>{0xfa15fc0cu,0x0c007cu}, value<53>{0xfd15f847u,0x0c05fbu},
		value<53>{0x0ed5f482u,0x0c0b7au}, value<53>{0x2f55f0bfu,0x0c10f7u}, value<53>{0x5f15ecfdu,0x0c1673u}, value<53>{0x9e55e93bu,0x0c1beeu},
		value<53>{0xed15e57cu,0x0c2168u}, value<53>{0x4c15e1beu,0x0c26e2u}, value<53>{0xbb95de01u,0x0c2c5au}, value<53>{0x3bd5da45u,0x0c31d2u},
		value<53>{0xcd15d68bu,0x0c3748u}, value<53>{0x6fd5d2d2u,0x0c3cbeu}, value<53>{0x2455cf19u,0x0c4233u}, value<53>{0xea95cb64u,0x0c47a6u},
		value<53>{0xc395c7adu,0x0c4d19u}, value<53>{0xaed5c3fau,0x0c528bu}, value<53>{0xad55c047u,0x0c57fcu}, value<53>{0xbf15bc95u,0x0c5d6cu},
		value<53>{0xe455b8e5u,0x0c62dbu}, value<53>{0x1d95b535u,0x0c684au}, value<53>{0x6ad5b188u,0x0c6db7u}, value<53>{0xccd5addbu,0x0c7323u},
		value<53>{0x4395aa30u,0x0c788fu}, value<53>{0xcf95a686u,0x0c7df9u}, value<53>{0x7115a2ddu,0x0c8363u}, value<53>{0x28559f36u,0x0c88ccu},
		value<53>{0xf5d59b8eu,0x0c8e33u}, value<53>{0xd95597eau,0x0c939au}, value<53>{0xd3d59446u,0x0c9900u}, value<53>{0xe55590a3u,0x0c9e65u},
		value<53>{0x0e158d02u,0x0ca3cau}, value<53>{0x4e958961u,0x0ca92du}, value<53>{0xa6d585c3u,0x0cae8fu}, value<53>{0x17958224u,0x0cb3f1u},
		value<53>{0xa0957e88u,0x0cb951u}, value<53>{0x42957aedu,0x0cbeb1u}, value<53>{0xfdd57752u,0x0cc40fu}, value<53>{0xd25573b9u,0x0cc96du},
		value<53>{0xc0957022u,0x0ccecau}, value<53>{0xc9156c8bu,0x0cd426u}, value<53>{0xebd568f5u,0x0cd981u}, value<53>{0x29156562u,0x0cdedcu},
		value<53>{0x819561ceu,0x0ce435u}, value<53>{0xf5155e3du,0x0ce98du}, value<53>{0x84555aacu,0x0ceee5u}, value<53>{0x2f55571cu,0x0cf43cu},
		value<53>{0xf655538fu,0x0cf991u}, value<53>{0xda155001u,0x0cfee6u}, value<53>{0xda554c76u,0x0d043au}, value<53>{0xf7d548ebu,0x0d098du},
		value<53>{0x32954561u,0x0d0ee0u}, value<53>{0x8ad541d9u,0x0d1431u}, value<53>{0x01153e52u,0x0d1982u}, value<53>{0x95953accu,0x0d1ed1u},
		value<53>{0x48953747u,0x0d2420u}, value<53>{0x1a5533c3u,0x0d296eu}, value<53>{0x0b153041u,0x0d2ebbu}, value<53>{0x1b552cc0u,0x0d3407u},
		value<53>{0x4b55293fu,0x0d3952u}, value<53>{0x9b1525c1u,0x0d3e9cu}, value<53>{0x0b552242u,0x0d43e6u}, value<53>{0x9bd51ec6u,0x0d492eu},
		value<53>{0x4d551b4bu,0x0d4e76u}, value<53>{0x201517cfu,0x0d53bdu}, value<53>{0x13d51457u,0x0d5903u}, value<53>{0x299510dfu,0x0d5e48u},
		value<53>{0x61550d67u,0x0d638cu}, value<53>{0xbb1509f2u,0x0d68cfu}, value<53>{0x3795067du,0x0d6e12u}, value<53>{0xd6d5030au,0x0d7353u},
		value<53>{0x9954ff97u,0x0d7894u}, value<53>{0x7f14fc25u,0x0d7dd4u}, value<53>{0x8854f8b6u,0x0d8313u}, value<53>{0xb5d4f546u,0x0d8851u},
		value<53>{0x0754f1d9u,0x0d8d8fu}, value<53>{0x7d94ee6cu,0x0d92cbu}, value<53>{0x1894eb00u,0x0d9807u}, value<53>{0xd894e796u,0x0d9d41u},
		value<53>{0xbe14e42cu,0x0da27bu}, value<53>{0xc914e0c3u,0x0da7b4u}, value<53>{0xf9d4dd5du,0x0dacecu}, value<53>{0x5114d9f6u,0x0db224u},
		value<53>{0xce94d692u,0x0db75au}, value<53>{0x7314d32du,0x0dbc90u}, value<53>{0x3e54cfcbu,0x0dc1c5u}, value<53>{0x3114cc69u,0x0dc6f9u},
		value<53>{0x4b54c909u,0x0dcc2cu}, value<53>{0x8d94c5a8u,0x0dd15eu}, value<53>{0xf794c24bu,0x0dd68fu}, value<53>{0x8a54beedu,0x0ddbc0u},
		value<53>{0x4594bb91u,0x0de0f0u}, value<53>{0x29d4b836u,0x0de61fu}, value<53>{0x3754b4dcu,0x0deb4du}, value<53>{0x6e54b182u,0x0df07au},
		value<53>{0xced4ae2bu,0x0df5a6u}, value<53>{0x5994aad4u,0x0dfad2u}, value<53>{0x0e94a77fu,0x0dfffdu}, value<53>{0xee54a429u,0x0e0526u},
		value<53>{0xf894a0d6u,0x0e0a4fu}, value<53>{0x2e149d84u,0x0e0f78u}, value<53>{0x8f149a32u,0x0e149fu}, value<53>{0x1b9496e2u,0x0e19c6u},
		value<53>{0xd4149392u,0x0e1eebu}, value<53>{0xb8949044u,0x0e2410u}, value<53>{0xc9948cf7u,0x0e2934u}, value<53>{0x075489abu,0x0e2e58u},
		value<53>{0x72148660u,0x0e337au}, value<53>{0x0a148316u,0x0e389cu}, value<53>{0xcf947fccu,0x0e3dbcu}, value<53>{0xc2947c85u,0x0e42dcu},
		value<53>{0xe3d4793eu,0x0e47fbu}, value<53>{0x335475f8u,0x0e4d1au}, value<53>{0xb15472b4u,0x0e5237u}, value<53>{0x5e546f70u,0x0e5754u},
		value<53>{0x3a546c2du,0x0e5c70u}, value<53>{0x459468ebu,0x0e618bu}, value<53>{0x805465abu,0x0e66a5u}, value<53>{0xeb14626bu,0x0e6bbeu},
		value<53>{0x85d45f2du,0x0e70d7u}, value<53>{0x51145befu,0x0e75efu}, value<53>{0x4cd458b3u,0x0e7b06u}, value<53>{0x79945577u,0x0e801cu},
		value<53>{0xd754523du,0x0e8531u}, value<53>{0x66944f03u,0x0e8a46u}, value<53>{0x27544bcbu,0x0e8f5au}, value<53>{0x1a144894u,0x0e946du},
		value<53>{0x3f14455du,0x0e997fu}, value<53>{0x96544228u,0x0e9e90u}, value<53>{0x20543ef4u,0x0ea3a1u}, value<53>{0xdd543bc1u,0x0ea8b0u},
		value<53>{0xcd94388eu,0x0eadbfu}, value<53>{0xf114355du,0x0eb2cdu}, value<53>{0x4854322du,0x0eb7dbu}, value<53>{0xd3942efdu,0x0ebce7u},
		value<53>{0x92d42bcfu,0x0ec1f3u}, value<53>{0x869428a2u,0x0ec6feu}, value<53>{0xaf142576u,0x0ecc08u}, value<53>{0x0c94224au,0x0ed112u},
		value<53>{0x9f141f21u,0x0ed61au}, value<53>{0x67541bf6u,0x0edb22u}, value<53>{0x64d418cfu,0x0ee029u}, value<53>{0x989415a8u,0x0ee52fu},
		value<53>{0x02941281u,0x0eea35u}, value<53>{0xa2d40f5bu,0x0eef39u}, value<53>{0x79940c38u,0x0ef43du}, value<53>{0x87940914u,0x0ef940u},
		value<53>{0xcc9405f2u,0x0efe42u}, value<53>{0x491402d0u,0x0f0344u}, value<53>{0xfd13ffb0u,0x0f0844u}, value<53>{0xe913fc91u,0x0f0d44u},
		value<53>{0x0d53f972u,0x0f1244u}, value<53>{0x69d3f655u,0x0f1742u}, value<53>{0xff13f338u,0x0f1c3fu}, value<53>{0xcd13f01du,0x0f213cu},
		value<53>{0xd453ed02u,0x0f2638u}, value<53>{0x14d3e9e9u,0x0f2b34u}, value<53>{0x8f13e6cfu,0x0f302eu}, value<53>{0x42d3e3b9u,0x0f3528u},
		value<53>{0x3113e0a1u,0x0f3a21u}, value<53>{0x5953dd8cu,0x0f3f19u}, value<53>{0xbc53da77u,0x0f4410u}, value<53>{0x5a13d763u,0x0f4907u},
		value<53>{0x32d3d450u,0x0f4dfdu}, value<53>{0x46d3d13fu,0x0f52f2u}, value<53>{0x9693ce2du,0x0f57e6u}, value<53>{0x21d3cb1eu,0x0f5cdau},
		value<53>{0xe953c80eu,0x0f61ccu}, value<53>{0xecd3c500u,0x0f66beu}, value<53>{0x2cd3c1f3u,0x0f6bb0u}, value<53>{0xa993bee7u,0x0f70a0u},
		value<53>{0x6353bbdbu,0x0f7590u}, value<53>{0x5a13b8d1u,0x0f7a7fu}, value<53>{0x8e53b5c7u,0x0f7f6du}, value<53>{0x0013b2bfu,0x0f845bu},
		value<53>{0xafd3afb8u,0x0f8947u}, value<53>{0x9dd3acb1u,0x0f8e33u}, value<53>{0xca13a9abu,0x0f931eu}, value<53>{0x34d3a6a6u,0x0f9809u},
		value<53>{0xde53a3a2u,0x0f9cf2u}, value<53>{0xc6d3a0a0u,0x0fa1dbu}, value<53>{0xeed39d9du,0x0fa6c3u}, value<53>{0x56139a9du,0x0fababu},
		value<53>{0xfd53979cu,0x0fb091u}, value<53>{0xe453949du,0x0fb577u}, value<53>{0x0b93919fu,0x0fba5du}, value<53>{0x73538ea1u,0x0fbf41u},
		value<53>{0x1b938ba5u,0x0fc425u}, value<53>{0x04d388a9u,0x0fc908u}, value<53>{0x2f1385aeu,0x0fcdeau}, value<53>{0x9a9382b5u,0x0fd2cbu},
		value<53>{0x47d37fbcu,0x0fd7acu}, value<53>{0x36d37cc4u,0x0fdc8cu}, value<53>{0x67d379ccu,0x0fe16bu}, value<53>{0xdad376d7u,0x0fe649u},
		value<53>{0x909373e1u,0x0feb27u}, value<53>{0x88d370edu,0x0ff004u}, value<53>{0xc4136dfau,0x0ff4e0u}, value<53>{0x42936b07u,0x0ff9bcu},
		value<53>{0x04536815u,0x0ffe97u}, value<53>{0x09936524u,0x100371u}, value<53>{0x52936235u,0x10084au}, value<53>{0xdfd35f46u,0x100d22u},
		value<53>{0xb1535c57u,0x1011fau}, value<53>{0xc713596au,0x1016d1u}, value<53>{0x2193567eu,0x101ba8u}, value<53>{0xc1135393u,0x10207du},
		value<53>{0xa5d350a7u,0x102552u}, value<53>{0xcf934dbfu,0x102a26u}, value<53>{0x3f534ad5u,0x102efau}, value<53>{0xf49347edu,0x1033ccu},
		value<53>{0xefd34507u,0x10389eu}, value<53>{0x31934220u,0x103d70u}, value<53>{0xb9933f3au,0x104240u}, value<53>{0x88133c57u,0x104710u},
		value<53>{0x9dd33972u,0x104bdfu}, value<53>{0xfa533690u,0x1050adu}, value<53>{0x9e5333aeu,0x10557bu}, value<53>{0x89d330ceu,0x105a48u},
		value<53>{0xbd532dedu,0x105f14u}, value<53>{0x38932b0du,0x1063e0u}, value<53>{0xfbd32830u,0x1068aau}, value<53>{0x07d32551u,0x106d75u},
		value<53>{0x5c132276u,0x10723eu}, value<53>{0xf9931f99u,0x107706u}, value<53>{0xdfd31cbeu,0x107bceu}, value<53>{0x0f5319e4u,0x108096u},
		value<53>{0x8853170bu,0x10855cu}, value<53>{0x4b131432u,0x108a22u}, value<53>{0x5793115bu,0x108ee7u}, value<53>{0xae530e84u,0x1093abu},
		value<53>{0x4f530bafu,0x10986fu}, value<53>{0x3b1308d9u,0x109d32u}, value<53>{0x71530605u,0x10a1f4u}, value<53>{0xf2930331u,0x10a6b5u},
		value<53>{0xbed3005fu,0x10ab76u}, value<53>{0xd692fd8eu,0x10b036u}, value<53>{0x3a12fabcu,0x10b4f6u}, value<53>{0xe912f7edu,0x10b9b4u},
		value<53>{0xe452f51du,0x10be72u}, value<53>{0x2b92f24fu,0x10c330u}, value<53>{0xbf52ef81u,0x10c7ecu}, value<53>{0x9f92ecb5u,0x10cca8u},
		value<53>{0xccd2e9e9u,0x10d163u}, value<53>{0x4712e71eu,0x10d61eu}, value<53>{0x0e92e453u,0x10dad8u}, value<53>{0x2352e18au,0x10df91u},
		value<53>{0x85d2dec2u,0x10e449u}, value<53>{0x3652dbfau,0x10e901u}, value<53>{0x34d2d933u,0x10edb8u}, value<53>{0x8192d66cu,0x10f26eu},
		value<53>{0x1c92d3a8u,0x10f724u}, value<53>{0x0692d0e3u,0x10fbd9u}, value<53>{0x3f52ce1fu,0x11008du}, value<53>{0xc712cb5du,0x110540u},
		value<53>{0x9e52c89au,0x1109f3u}, value<53>{0xc4d2c5d9u,0x110ea5u}, value<53>{0x3b12c319u,0x111357u}, value<53>{0x0152c059u,0x111808u},
		value<53>{0x1792bd9au,0x111cb8u}, value<53>{0x7e12baddu,0x112167u}, value<53>{0x3552b81fu,0x112616u}, value<53>{0x3d12b562u,0x112ac4u},
		value<53>{0x9592b2a7u,0x112f71u}, value<53>{0x3f52afecu,0x11341eu}, value<53>{0x3a52ad33u,0x1138cau}, value<53>{0x8712aa79u,0x113d75u},
		value<53>{0x2552a7c0u,0x114220u}, value<53>{0x1552a509u,0x1146cau}, value<53>{0x5792a252u,0x114b73u}, value<53>{0xec129f9cu,0x11501bu},
		value<53>{0xd3129ce6u,0x1154c3u}, value<53>{0x0c929a33u,0x11596bu}, value<53>{0x9952977eu,0x115e11u}, value<53>{0x78d294ccu,0x1162b7u},
		value<53>{0xabd29219u,0x11675cu}, value<53>{0x32128f68u,0x116c01u}, value<53>{0x0c128cb8u,0x1170a5u}, value<53>{0x3a128a07u,0x117548u},
		value<53>{0xbbd28759u,0x1179eau}, value<53>{0x921284abu,0x117e8cu}, value<53>{0xbcd281fdu,0x11832du}, value<53>{0x3c127f50u,0x1187ceu},
		value<53>{0x10127ca4u,0x118c6eu}, value<53>{0x391279f9u,0x11910du}, value<53>{0xb752774fu,0x1195abu}, value<53>{0x8b1274a6u,0x119a49u},
		value<53>{0xb49271fcu,0x119ee6u}, value<53>{0x33926f54u,0x11a383u}, value<53>{0x08926cadu,0x11a81fu}, value<53>{0x33d26a07u,0x11acbau},
		value<53>{0xb5926761u,0x11b154u}, value<53>{0x8dd264bbu,0x11b5eeu}, value<53>{0xbc926218u,0x11ba87u}, value<53>{0x42925f74u,0x11bf20u},
		value<53>{0x1f925cd1u,0x11c3b8u}, value<53>{0x53d25a2fu,0x11c84fu}, value<53>{0xdf92578eu,0x11cce5u}, value<53>{0xc31254eeu,0x11d17bu},
		value<53>{0xfe92524du,0x11d610u}, value<53>{0x91d24fafu,0x11daa5u}, value<53>{0x7d924d11u,0x11df39u}, value<53>{0xc1d24a73u,0x11e3ccu},
		value<53>{0x5e9247d6u,0x11e85fu}, value<53>{0x5412453au,0x11ecf1u}, value<53>{0xa29242a0u,0x11f182u}, value<53>{0x4a924004u,0x11f613u},
		value<53>{0x4b923d6bu,0x11faa3u}, value<53>{0xa6523ad2u,0x11ff32u}, value<53>{0x5ad23839u,0x1203c1u}, value<53>{0x691235a2u,0x12084fu},
		value<53>{0xd192330bu,0x120cdcu}, value<53>{0x94523076u,0x121169u}, value<53>{0xb1d22ddfu,0x1215f5u}, value<53>{0x29922b4cu,0x121a81u},
		value<53>{0xfc9228b7u,0x121f0bu}, value<53>{0x2a522624u,0x122396u}, value<53>{0xb3522392u,0x12281fu}, value<53>{0x97d22100u,0x122ca8u},
		value<53>{0xd7d21e6fu,0x123130u}, value<53>{0x73921bdfu,0x1235b8u}, value<53>{0x6b52194fu,0x123a3fu}, value<53>{0xbf1216c1u,0x123ec5u},
		value<53>{0x6f521433u,0x12434bu}, value<53>{0x7c1211a5u,0x1247d0u}, value<53>{0xe5520f19u,0x124c54u}, value<53>{0xab920c8cu,0x1250d8u},
		value<53>{0xce920a02u,0x12555bu}, value<53>{0x4f120777u,0x1259deu}, value<53>{0x2cd204edu,0x125e60u}, value<53>{0x68120265u,0x1262e1u},
		value<53>{0x0151ffdcu,0x126762u}, value<53>{0xf851fd54u,0x126be1u}, value<53>{0x4d51faceu,0x127061u}, value<53>{0x00d1f847u,0x1274e0u},
		value<53>{0x1291f5c2u,0x12795eu}, value<53>{0x8311f33du,0x127ddbu}, value<53>{0x5251f0b9u,0x128258u}, value<53>{0x8091ee36u,0x1286d4u},
		value<53>{0x0e11ebb3u,0x128b50u}, value<53>{0xfad1e931u,0x128fcau}, value<53>{0x4711e6b0u,0x129445u}, value<53>{0xf311e42fu,0x1298beu},
		value<53>{0xfed1e1afu,0x129d37u}, value<53>{0x6a91df31u,0x12a1b0u}, value<53>{0x36d1dcb2u,0x12a628u}, value<53>{0x6351da34u,0x12aa9fu},
		value<53>{0xf051d7b7u,0x12af15u}, value<53>{0xde11d53au,0x12b38bu}, value<53>{0x2c91d2bfu,0x12b801u}, value<53>{0xdc51d044u,0x12bc75u},
		value<53>{0xed51cdcau,0x12c0e9u}, value<53>{0x5fd1cb50u,0x12c55du}, value<53>{0x33d1c8d7u,0x12c9d0u}, value<53>{0x6991c65fu,0x12ce42u},
		value<53>{0x0151c3e7u,0x12d2b4u}, value<53>{0xfb11c171u,0x12d724u}, value<53>{0x5751befau,0x12db95u}, value<53>{0x15d1bc85u,0x12e005u},
		value<53>{0x3711ba10u,0x12e474u}, value<53>{0xbb11b79bu,0x12e8e2u}, value<53>{0xa1d1b529u,0x12ed50u}, value<53>{0xec11b2b5u,0x12f1bdu},
		value<53>{0x9951b044u,0x12f62au}, value<53>{0xaa51add2u,0x12fa96u}, value<53>{0x1ed1ab61u,0x12ff02u}, value<53>{0xf711a8f1u,0x13036cu},
		value<53>{0x3351a682u,0x1307d7u}, value<53>{0xd3d1a413u,0x130c40u}, value<53>{0xd891a1a5u,0x1310a9u}, value<53>{0x41d19f38u,0x131512u},
		value<53>{0x0fd19ccau,0x13197au}, value<53>{0x42519a5fu,0x131de1u}, value<53>{0xda1197f4u,0x132247u}, value<53>{0xd7119588u,0x1326adu},
		value<53>{0x3911931fu,0x132b13u}, value<53>{0x00d190b5u,0x132f78u}, value<53>{0x2e118e4cu,0x1333dcu}, value<53>{0xc1118be5u,0x13383fu},
		value<53>{0xba51897du,0x133ca2u}, value<53>{0x19918716u,0x134105u}, value<53>{0xdf1184b0u,0x134566u}, value<53>{0x0b11824au,0x1349c8u},
		value<53>{0x9d917fe6u,0x134e28u}, value<53>{0x97117d82u,0x135288u}, value<53>{0xf7917b1eu,0x1356e7u}, value<53>{0xbf1178bbu,0x135b46u},
		value<53>{0xedd17659u,0x135fa4u}, value<53>{0x841173f8u,0x136402u}, value<53>{0x82117197u,0x13685fu}, value<53>{0xe7d16f36u,0x136cbbu},
		value<53>{0xb5516cd7u,0x137117u}, value<53>{0xeb116a78u,0x137572u}, value<53>{0x89116819u,0x1379cdu}, value<53>{0x8f5165bcu,0x137e27u},
		value<53>{0xfe51635fu,0x138280u}, value<53>{0xd6116103u,0x1386d9u}, value<53>{0x16d15ea7u,0x138b32u}, value<53>{0xc0915c4bu,0x138f89u},
		value<53>{0xd35159f2u,0x1393e0u}, value<53>{0x4fd15797u,0x139837u}, value<53>{0x3591553eu,0x139c8du}, value<53>{0x851152e6u,0x13a0e2u},
		value<53>{0x3e91508eu,0x13a537u}, value<53>{0x62114e36u,0x13a98bu}, value<53>{0xef914be0u,0x13addeu}, value<53>{0xe791498au,0x13b231u},
		value<53>{0x4a114734u,0x13b684u}, value<53>{0x171144e0u,0x13bad6u}, value<53>{0x4f11428cu,0x13bf27u}, value<53>{0xf2114038u,0x13c377u},
		value<53>{0x00113de5u,0x13c7c8u}, value<53>{0x79513b93u,0x13cc17u}, value<53>{0x5e113941u,0x13d066u}, value<53>{0xae5136f1u,0x13d4b4u},
		value<53>{0x6a9134a0u,0x13d902u}, value<53>{0x92913250u,0x13dd4fu}, value<53>{0x26913001u,0x13e19cu}, value<53>{0x26d12db3u,0x13e5e8u},
		value<53>{0x93912b64u,0x13ea33u}, value<53>{0x6c912918u,0x13ee7eu}, value<53>{0xb29126cbu,0x13f2c8u}, value<53>{0x6551247eu,0x13f712u},
		value<53>{0x84d12234u,0x13fb5bu}, value<53>{0x11d11fe8u,0x13ffa4u}, value<53>{0x0bd11d9eu,0x1403ecu}, value<53>{0x73511b55u,0x140833u},
		value<53>{0x4891190cu,0x140c7au}, value<53>{0x8b9116c3u,0x1410c0u}, value<53>{0x3c51147cu,0x141506u}, value<53>{0x5b511234u,0x14194bu},
		value<53>{0xe8510feeu,0x141d8fu}, value<53>{0xe3d10da8u,0x1421d3u}, value<53>{0x4dd10b63u,0x142617u}, value<53>{0x2691091du,0x142a5au},
		value<53>{0x6dd106dau,0x142e9cu}, value<53>{0x24510497u,0x1432deu}, value<53>{0x4a110253u,0x14371fu}, value<53>{0xded10011u,0x143b5fu},
		value<53>{0xe310fdcfu,0x143f9fu}, value<53>{0x56d0fb8eu,0x1443dfu}, value<53>{0x3a50f94eu,0x14481eu}, value<53>{0x8dd0f70eu,0x144c5cu},
		value<53>{0x5150f4ceu,0x14509au}, value<53>{0x84d0f290u,0x1454d7u}, value<53>{0x28d0f051u,0x145914u}, value<53>{0x3d10ee14u,0x145d50u},
		value<53>{0xc210ebd7u,0x14618bu}, value<53>{0xb7d0e99bu,0x1465c6u}, value<53>{0x1e90e75fu,0x146a01u}, value<53>{0xf650e524u,0x146e3au},
		value<53>{0x3f50e2e9u,0x147274u}, value<53>{0xf990e0afu,0x1476acu}, value<53>{0x2550de76u,0x147ae5u}, value<53>{0xc2d0dc3du,0x147f1cu},
		value<53>{0xd210da04u,0x148353u}, value<53>{0x5310d7cdu,0x14878au}, value<53>{0x4650d596u,0x148bc0u}, value<53>{0xabd0d360u,0x148ff5u},
		value<53>{0x83d0d129u,0x14942au}, value<53>{0xce10cef4u,0x14985eu}, value<53>{0x8b10ccc0u,0x149c92u}, value<53>{0xbb10ca8bu,0x14a0c5u},
		value<53>{0x5dd0c857u,0x14a4f8u}, value<53>{0x7390c625u,0x14a92au}, value<53>{0xfcd0c3f2u,0x14ad5bu}, value<53>{0xf950c1c0u,0x14b18cu},
		value<53>{0x6950bf8fu,0x14b5bdu}, value<53>{0x4d10bd5fu,0x14b9edu}, value<53>{0xa4d0bb2eu,0x14be1cu}, value<53>{0x7050b8feu,0x14c24bu},
		value<53>{0xafd0b6d0u,0x14c679u}, value<53>{0x63d0b4a1u,0x14caa7u}, value<53>{0x8c10b273u,0x14ced4u}, value<53>{0x28d0b046u,0x14d301u},
		value<53>{0x3a50ae19u,0x14d72du}, value<53>{0xc090abedu,0x14db58u}, value<53>{0xbbd0a9c1u,0x14df83u}, value<53>{0x2c10a797u,0x14e3aeu},
		value<53>{0x11d0a56cu,0x14e7d8u}, value<53>{0x6cd0a342u,0x14ec01u}, value<53>{0x3d50a118u,0x14f02au}, value<53>{0x83509ef0u,0x14f452u},
		value<53>{0x3f509cc8u,0x14f87au}, value<53>{0x71509aa0u,0x14fca1u}, value<53>{0x19509879u,0x1500c8u}, value<53>{0x37909652u,0x1504eeu},
		value<53>{0xcc10942cu,0x150913u}, value<53>{0xd7109207u,0x150d38u}, value<53>{0x58d08fe2u,0x15115du}, value<53>{0x51508dbeu,0x151581u},
		value<53>{0xc0d08b9au,0x1519a4u}, value<53>{0xa7508977u,0x151dc7u}, value<53>{0x05108754u,0x1521eau}, value<53>{0xda108531u,0x15260bu},
		value<53>{0x26508311u,0x152a2du}, value<53>{0xea9080efu,0x152e4du}, value<53>{0x26507ecfu,0x15326eu}, value<53>{0xda107cafu,0x15368du},
		value<53>{0x05d07a8fu,0x153aadu}, value<53>{0xa9907871u,0x153ecbu}, value<53>{0xc5d07653u,0x1542e9u}, value<53>{0x5a907434u,0x154707u},
		value<53>{0x67907218u,0x154b24u}, value<53>{0xed906ffbu,0x154f40u}, value<53>{0xec506ddfu,0x15535cu}, value<53>{0x64106bc3u,0x155778u},
		value<53>{0x54d069a8u,0x155b93u}, value<53>{0xbed0678eu,0x155fadu}, value<53>{0xa2506573u,0x1563c7u}, value<53>{0xff10635bu,0x1567e0u},
		value<53>{0xd5d06141u,0x156bf9u}, value<53>{0x26105f29u,0x157012u}, value<53>{0xf0505d12u,0x157429u}, value<53>{0x34d05afau,0x157841u},
		value<53>{0xf35058e3u,0x157c57u}, value<53>{0x2c1056cdu,0x15806eu}, value<53>{0xdf5054b8u,0x158483u}, value<53>{0x0d5052a2u,0x158899u},
		value<53>{0xb5d0508eu,0x158cadu}, value<53>{0xd9504e7au,0x1590c1u}, value<53>{0x77d04c66u,0x1594d5u}, value<53>{0x91504a53u,0x1598e8u},
		value<53>{0x26104841u,0x159cfbu}, value<53>{0x3650462eu,0x15a10du}, value<53>{0xc1d0441du,0x15a51eu}, value<53>{0xc910420du,0x15a92fu},
		value<53>{0x4c503ffcu,0x15ad40u}, value<53>{0x4b503decu,0x15b150u}, value<53>{0xc6503bddu,0x15b55fu}, value<53>{0xbd9039ceu,0x15b96eu},
		value<53>{0x311037bfu,0x15bd7du}, value<53>{0x20d035b2u,0x15c18bu}, value<53>{0x8d5033a5u,0x15c598u}, value<53>{0x76903198u,0x15c9a5u},
		value<53>{0xdc902f8bu,0x15cdb1u}, value<53>{0xbf502d80u,0x15d1bdu}, value<53>{0x1f502b75u,0x15d5c9u}, value<53>{0xfc90296au,0x15d9d3u},
		value<53>{0x57102760u,0x15dddeu}, value<53>{0x2f102557u,0x15e1e8u}, value<53>{0x84d0234du,0x15e5f1u}, value<53>{0x58102145u,0x15e9fau},
		value<53>{0xa9501f3cu,0x15ee02u}, value<53>{0x78501d35u,0x15f20au}, value<53>{0xc5901b2eu,0x15f611u}, value<53>{0x91101927u,0x15fa18u},
		value<53>{0xdad01722u,0x15fe1eu}, value<53>{0xa350151bu,0x160224u}, value<53>{0xea101317u,0x160629u}, value<53>{0xafd01112u,0x160a2eu},
		value<53>{0xf4500f0eu,0x160e32u}, value<53>{0xb7d00d0bu,0x161236u}, value<53>{0xfa900b07u,0x161639u}, value<53>{0xbc500906u,0x161a3cu},
		value<53>{0xfdd00703u,0x161e3eu}, value<53>{0xbe900501u,0x162240u}, value<53>{0xfed00301u,0x162641u}, value<53>{0xbf100100u,0x162a42u},
	};
	std::copy(std::begin(mem_init_4), std::end(mem_init_4), &memory_p_logtab.data[0]);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:144.9-144.81
	static const value<39> mem_init_5[256] {
		value<39>{0xfc330e07u,0x53u}, value<39>{0x54ec1a03u,0x54u}, value<39>{0xada525ffu,0x54u}, value<39>{0x065e31fbu,0x55u},
		value<39>{0x5f173df7u,0x55u}, value<39>{0xb7d049f3u,0x55u}, value<39>{0x108955efu,0x56u}, value<39>{0x694261ebu,0x56u},
		value<39>{0xc1fb6de7u,0x56u}, value<39>{0x1ab479e3u,0x57u}, value<39>{0x736d85dfu,0x57u}, value<39>{0xcc2691dau,0x57u},
		value<39>{0x24df9dd6u,0x58u}, value<39>{0x7d98a9d2u,0x58u}, value<39>{0xd651b5ceu,0x58u}, value<39>{0x2f0ac1cau,0x59u},
		value<39>{0x87c3cdc6u,0x59u}, value<39>{0xe07cd9c2u,0x59u}, value<39>{0x3935e5beu,0x5au}, value<39>{0x91eef1bau,0x5au},
		value<39>{0xeaa7fdb6u,0x5au}, value<39>{0x436109b2u,0x5bu}, value<39>{0x9c1a15adu,0x5bu}, value<39>{0xf4d321a9u,0x5bu},
		value<39>{0x4d8c2da5u,0x5cu}, value<39>{0xa64539a1u,0x5cu}, value<39>{0xfefe459du,0x5cu}, value<39>{0x57b75199u,0x5du},
		value<39>{0xb0705d95u,0x5du}, value<39>{0x09296991u,0x5eu}, value<39>{0x61e2758du,0x5eu}, value<39>{0xba9b8189u,0x5eu},
		value<39>{0x13548d85u,0x5fu}, value<39>{0x6c0d9980u,0x5fu}, value<39>{0xc4c6a57cu,0x5fu}, value<39>{0x1d7fb178u,0x60u},
		value<39>{0x7638bd74u,0x60u}, value<39>{0xcef1c970u,0x60u}, value<39>{0x27aad56cu,0x61u}, value<39>{0x8063e168u,0x61u},
		value<39>{0xd91ced64u,0x61u}, value<39>{0x31d5f960u,0x62u}, value<39>{0x8a8f055cu,0x62u}, value<39>{0xe3481158u,0x62u},
		value<39>{0x3c011d53u,0x63u}, value<39>{0x94ba294fu,0x63u}, value<39>{0xed73354bu,0x63u}, value<39>{0x462c4147u,0x64u},
		value<39>{0x9ee54d43u,0x64u}, value<39>{0xf79e593fu,0x64u}, value<39>{0x5057653bu,0x65u}, value<39>{0xa9107137u,0x65u},
		value<39>{0x01c97d33u,0x66u}, value<39>{0x5a82892fu,0x66u}, value<39>{0xb33b952bu,0x66u}, value<39>{0x0bf4a126u,0x67u},
		value<39>{0x64adad22u,0x67u}, value<39>{0xbd66b91eu,0x67u}, value<39>{0x161fc51au,0x68u}, value<39>{0x6ed8d116u,0x68u},
		value<39>{0xc791dd12u,0x68u}, value<39>{0x204ae90eu,0x69u}, value<39>{0x7903f50au,0x69u}, value<39>{0xd1bd0106u,0x69u},
		value<39>{0x2a760d02u,0x6au}, value<39>{0x832f18feu,0x6au}, value<39>{0xdbe824fau,0x6au}, value<39>{0x34a130f5u,0x6bu},
		value<39>{0x8d5a3cf1u,0x6bu}, value<39>{0xe61348edu,0x6bu}, value<39>{0x3ecc54e9u,0x6cu}, value<39>{0x978560e5u,0x6cu},
		value<39>{0xf03e6ce1u,0x6cu}, value<39>{0x48f778ddu,0x6du}, value<39>{0xa1b084d9u,0x6du}, value<39>{0xfa6990d5u,0x6du},
		value<39>{0x53229cd1u,0x6eu}, value<39>{0xabdba8cdu,0x6eu}, value<39>{0x0494b4c8u,0x6fu}, value<39>{0x5d4dc0c4u,0x6fu},
		value<39>{0xb606ccc0u,0x6fu}, value<39>{0x0ebfd8bcu,0x70u}, value<39>{0x6778e4b8u,0x70u}, value<39>{0xc031f0b4u,0x70u},
		value<39>{0x18eafcb0u,0x71u}, value<39>{0x71a408acu,0x71u}, value<39>{0xca5d14a8u,0x71u}, value<39>{0x231620a4u,0x72u},
		value<39>{0x7bcf2ca0u,0x72u}, value<39>{0xd488389bu,0x72u}, value<39>{0x2d414497u,0x73u}, value<39>{0x85fa5093u,0x73u},
		value<39>{0xdeb35c8fu,0x73u}, value<39>{0x376c688bu,0x74u}, value<39>{0x90257487u,0x74u}, value<39>{0xe8de8083u,0x74u},
		value<39>{0x41978c7fu,0x75u}, value<39>{0x9a50987bu,0x75u}, value<39>{0xf309a477u,0x75u}, value<39>{0x4bc2b073u,0x76u},
		value<39>{0xa47bbc6eu,0x76u}, value<39>{0xfd34c86au,0x76u}, value<39>{0x55edd466u,0x77u}, value<39>{0xaea6e062u,0x77u},
		value<39>{0x075fec5eu,0x78u}, value<39>{0x6018f85au,0x78u}, value<39>{0xb8d20456u,0x78u}, value<39>{0x118b1052u,0x79u},
		value<39>{0x6a441c4eu,0x79u}, value<39>{0xc2fd284au,0x79u}, value<39>{0x1bb63446u,0x7au}, value<39>{0x746f4041u,0x7au},
		value<39>{0xcd284c3du,0x7au}, value<39>{0x25e15839u,0x7bu}, value<39>{0x7e9a6435u,0x7bu}, value<39>{0xd7537031u,0x7bu},
		value<39>{0x300c7c2du,0x7cu}, value<39>{0x88c58829u,0x7cu}, value<39>{0xe17e9425u,0x7cu}, value<39>{0x3a37a021u,0x7du},
		value<39>{0x92f0ac1du,0x7du}, value<39>{0xeba9b819u,0x7du}, value<39>{0x4462c414u,0x7eu}, value<39>{0x9d1bd010u,0x7eu},
		value<39>{0xf5d4dc0cu,0x7eu}, value<39>{0x4e8de808u,0x7fu}, value<39>{0xa746f404u,0x7fu}, value<39>{0x00000000u,0x00u},
		value<39>{0x58b90bfcu,0x00u}, value<39>{0xb17217f8u,0x00u}, value<39>{0x0a2b23f4u,0x01u}, value<39>{0x62e42ff0u,0x01u},
		value<39>{0xbb9d3becu,0x01u}, value<39>{0x145647e7u,0x02u}, value<39>{0x6d0f53e3u,0x02u}, value<39>{0xc5c85fdfu,0x02u},
		value<39>{0x1e816bdbu,0x03u}, value<39>{0x773a77d7u,0x03u}, value<39>{0xcff383d3u,0x03u}, value<39>{0x28ac8fcfu,0x04u},
		value<39>{0x81659bcbu,0x04u}, value<39>{0xda1ea7c7u,0x04u}, value<39>{0x32d7b3c3u,0x05u}, value<39>{0x8b90bfbfu,0x05u},
		value<39>{0xe449cbbau,0x05u}, value<39>{0x3d02d7b6u,0x06u}, value<39>{0x95bbe3b2u,0x06u}, value<39>{0xee74efaeu,0x06u},
		value<39>{0x472dfbaau,0x07u}, value<39>{0x9fe707a6u,0x07u}, value<39>{0xf8a013a2u,0x07u}, value<39>{0x51591f9eu,0x08u},
		value<39>{0xaa122b9au,0x08u}, value<39>{0x02cb3796u,0x09u}, value<39>{0x5b844392u,0x09u}, value<39>{0xb43d4f8du,0x09u},
		value<39>{0x0cf65b89u,0x0au}, value<39>{0x65af6785u,0x0au}, value<39>{0xbe687381u,0x0au}, value<39>{0x17217f7du,0x0bu},
		value<39>{0x6fda8b79u,0x0bu}, value<39>{0xc8939775u,0x0bu}, value<39>{0x214ca371u,0x0cu}, value<39>{0x7a05af6du,0x0cu},
		value<39>{0xd2bebb69u,0x0cu}, value<39>{0x2b77c765u,0x0du}, value<39>{0x8430d360u,0x0du}, value<39>{0xdce9df5cu,0x0du},
		value<39>{0x35a2eb58u,0x0eu}, value<39>{0x8e5bf754u,0x0eu}, value<39>{0xe7150350u,0x0eu}, value<39>{0x3fce0f4cu,0x0fu},
		value<39>{0x98871b48u,0x0fu}, value<39>{0xf1402744u,0x0fu}, value<39>{0x49f93340u,0x10u}, value<39>{0xa2b23f3cu,0x10u},
		value<39>{0xfb6b4b38u,0x10u}, value<39>{0x54245733u,0x11u}, value<39>{0xacdd632fu,0x11u}, value<39>{0x05966f2bu,0x12u},
		value<39>{0x5e4f7b27u,0x12u}, value<39>{0xb7088723u,0x12u}, value<39>{0x0fc1931fu,0x13u}, value<39>{0x687a9f1bu,0x13u},
		value<39>{0xc133ab17u,0x13u}, value<39>{0x19ecb713u,0x14u}, value<39>{0x72a5c30fu,0x14u}, value<39>{0xcb5ecf0bu,0x14u},
		value<39>{0x2417db06u,0x15u}, value<39>{0x7cd0e702u,0x15u}, value<39>{0xd589f2feu,0x15u}, value<39>{0x2e42fefau,0x16u},
		value<39>{0x86fc0af6u,0x16u}, value<39>{0xdfb516f2u,0x16u}, value<39>{0x386e22eeu,0x17u}, value<39>{0x91272eeau,0x17u},
		value<39>{0xe9e03ae6u,0x17u}, value<39>{0x429946e2u,0x18u}, value<39>{0x9b5252deu,0x18u}, value<39>{0xf40b5edau,0x18u},
		value<39>{0x4cc46ad5u,0x19u}, value<39>{0xa57d76d1u,0x19u}, value<39>{0xfe3682cdu,0x19u}, value<39>{0x56ef8ec9u,0x1au},
		value<39>{0xafa89ac5u,0x1au}, value<39>{0x0861a6c1u,0x1bu}, value<39>{0x611ab2bdu,0x1bu}, value<39>{0xb9d3beb9u,0x1bu},
		value<39>{0x128ccab5u,0x1cu}, value<39>{0x6b45d6b1u,0x1cu}, value<39>{0xc3fee2adu,0x1cu}, value<39>{0x1cb7eea8u,0x1du},
		value<39>{0x7570faa4u,0x1du}, value<39>{0xce2a06a0u,0x1du}, value<39>{0x26e3129cu,0x1eu}, value<39>{0x7f9c1e98u,0x1eu},
		value<39>{0xd8552a94u,0x1eu}, value<39>{0x310e3690u,0x1fu}, value<39>{0x89c7428cu,0x1fu}, value<39>{0xe2804e88u,0x1fu},
		value<39>{0x3b395a84u,0x20u}, value<39>{0x93f26680u,0x20u}, value<39>{0xecab727bu,0x20u}, value<39>{0x45647e77u,0x21u},
		value<39>{0x9e1d8a73u,0x21u}, value<39>{0xf6d6966fu,0x21u}, value<39>{0x4f8fa26bu,0x22u}, value<39>{0xa848ae67u,0x22u},
		value<39>{0x0101ba63u,0x23u}, value<39>{0x59bac65fu,0x23u}, value<39>{0xb273d25bu,0x23u}, value<39>{0x0b2cde57u,0x24u},
		value<39>{0x63e5ea53u,0x24u}, value<39>{0xbc9ef64eu,0x24u}, value<39>{0x1558024au,0x25u}, value<39>{0x6e110e46u,0x25u},
		value<39>{0xc6ca1a42u,0x25u}, value<39>{0x1f83263eu,0x26u}, value<39>{0x783c323au,0x26u}, value<39>{0xd0f53e36u,0x26u},
		value<39>{0x29ae4a32u,0x27u}, value<39>{0x8267562eu,0x27u}, value<39>{0xdb20622au,0x27u}, value<39>{0x33d96e26u,0x28u},
		value<39>{0x8c927a21u,0x28u}, value<39>{0xe54b861du,0x28u}, value<39>{0x3e049219u,0x29u}, value<39>{0x96bd9e15u,0x29u},
		value<39>{0xef76aa11u,0x29u}, value<39>{0x482fb60du,0x2au}, value<39>{0xa0e8c209u,0x2au}, value<39>{0xf9a1ce05u,0x2au},
		value<39>{0x525ada01u,0x2bu}, value<39>{0xab13e5fdu,0x2bu}, value<39>{0x03ccf1f9u,0x2cu}, value<39>{0x5c85fdf4u,0x2cu},
	};
	std::copy(std::begin(mem_init_5), std::end(mem_init_5), &memory_p_exponent.data[0]);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:143.9-143.81
	static const value<36> mem_init_6[256] {
		value<36>{0x00000000u,0x0u}, value<36>{0x05c551d9u,0x0u}, value<36>{0x0b8aa3b3u,0x0u}, value<36>{0x114ff58cu,0x0u},
		value<36>{0x17154765u,0x0u}, value<36>{0x1cda993eu,0x0u}, value<36>{0x229feb18u,0x0u}, value<36>{0x28653cf1u,0x0u},
		value<36>{0x2e2a8ecau,0x0u}, value<36>{0x33efe0a4u,0x0u}, value<36>{0x39b5327du,0x0u}, value<36>{0x3f7a8456u,0x0u},
		value<36>{0x453fd630u,0x0u}, value<36>{0x4b052809u,0x0u}, value<36>{0x50ca79e2u,0x0u}, value<36>{0x568fcbbbu,0x0u},
		value<36>{0x5c551d95u,0x0u}, value<36>{0x621a6f6eu,0x0u}, value<36>{0x67dfc147u,0x0u}, value<36>{0x6da51321u,0x0u},
		value<36>{0x736a64fau,0x0u}, value<36>{0x792fb6d3u,0x0u}, value<36>{0x7ef508acu,0x0u}, value<36>{0x84ba5a86u,0x0u},
		value<36>{0x8a7fac5fu,0x0u}, value<36>{0x9044fe38u,0x0u}, value<36>{0x960a5012u,0x0u}, value<36>{0x9bcfa1ebu,0x0u},
		value<36>{0xa194f3c4u,0x0u}, value<36>{0xa75a459du,0x0u}, value<36>{0xad1f9777u,0x0u}, value<36>{0xb2e4e950u,0x0u},
		value<36>{0xb8aa3b29u,0x0u}, value<36>{0xbe6f8d03u,0x0u}, value<36>{0xc434dedcu,0x0u}, value<36>{0xc9fa30b5u,0x0u},
		value<36>{0xcfbf828fu,0x0u}, value<36>{0xd584d468u,0x0u}, value<36>{0xdb4a2641u,0x0u}, value<36>{0xe10f781au,0x0u},
		value<36>{0xe6d4c9f4u,0x0u}, value<36>{0xec9a1bcdu,0x0u}, value<36>{0xf25f6da6u,0x0u}, value<36>{0xf824bf80u,0x0u},
		value<36>{0xfdea1159u,0x0u}, value<36>{0x03af6332u,0x1u}, value<36>{0x0974b50bu,0x1u}, value<36>{0x0f3a06e5u,0x1u},
		value<36>{0x14ff58beu,0x1u}, value<36>{0x1ac4aa97u,0x1u}, value<36>{0x2089fc71u,0x1u}, value<36>{0x264f4e4au,0x1u},
		value<36>{0x2c14a023u,0x1u}, value<36>{0x31d9f1fdu,0x1u}, value<36>{0x379f43d6u,0x1u}, value<36>{0x3d6495afu,0x1u},
		value<36>{0x4329e788u,0x1u}, value<36>{0x48ef3962u,0x1u}, value<36>{0x4eb48b3bu,0x1u}, value<36>{0x5479dd14u,0x1u},
		value<36>{0x5a3f2eeeu,0x1u}, value<36>{0x600480c7u,0x1u}, value<36>{0x65c9d2a0u,0x1u}, value<36>{0x6b8f2479u,0x1u},
		value<36>{0x71547653u,0x1u}, value<36>{0x7719c82cu,0x1u}, value<36>{0x7cdf1a05u,0x1u}, value<36>{0x82a46bdfu,0x1u},
		value<36>{0x8869bdb8u,0x1u}, value<36>{0x8e2f0f91u,0x1u}, value<36>{0x93f4616au,0x1u}, value<36>{0x99b9b344u,0x1u},
		value<36>{0x9f7f051du,0x1u}, value<36>{0xa54456f6u,0x1u}, value<36>{0xab09a8d0u,0x1u}, value<36>{0xb0cefaa9u,0x1u},
		value<36>{0xb6944c82u,0x1u}, value<36>{0xbc599e5cu,0x1u}, value<36>{0xc21ef035u,0x1u}, value<36>{0xc7e4420eu,0x1u},
		value<36>{0xcda993e7u,0x1u}, value<36>{0xd36ee5c1u,0x1u}, value<36>{0xd934379au,0x1u}, value<36>{0xdef98973u,0x1u},
		value<36>{0xe4bedb4du,0x1u}, value<36>{0xea842d26u,0x1u}, value<36>{0xf0497effu,0x1u}, value<36>{0xf60ed0d8u,0x1u},
		value<36>{0xfbd422b2u,0x1u}, value<36>{0x0199748bu,0x2u}, value<36>{0x075ec664u,0x2u}, value<36>{0x0d24183eu,0x2u},
		value<36>{0x12e96a17u,0x2u}, value<36>{0x18aebbf0u,0x2u}, value<36>{0x1e740dc9u,0x2u}, value<36>{0x24395fa3u,0x2u},
		value<36>{0x29feb17cu,0x2u}, value<36>{0x2fc40355u,0x2u}, value<36>{0x3589552fu,0x2u}, value<36>{0x3b4ea708u,0x2u},
		value<36>{0x4113f8e1u,0x2u}, value<36>{0x46d94abbu,0x2u}, value<36>{0x4c9e9c94u,0x2u}, value<36>{0x5263ee6du,0x2u},
		value<36>{0x58294046u,0x2u}, value<36>{0x5dee9220u,0x2u}, value<36>{0x63b3e3f9u,0x2u}, value<36>{0x697935d2u,0x2u},
		value<36>{0x6f3e87acu,0x2u}, value<36>{0x7503d985u,0x2u}, value<36>{0x7ac92b5eu,0x2u}, value<36>{0x808e7d37u,0x2u},
		value<36>{0x8653cf11u,0x2u}, value<36>{0x8c1920eau,0x2u}, value<36>{0x91de72c3u,0x2u}, value<36>{0x97a3c49du,0x2u},
		value<36>{0x9d691676u,0x2u}, value<36>{0xa32e684fu,0x2u}, value<36>{0xa8f3ba29u,0x2u}, value<36>{0xaeb90c02u,0x2u},
		value<36>{0xb47e5ddbu,0x2u}, value<36>{0xba43afb4u,0x2u}, value<36>{0xc009018eu,0x2u}, value<36>{0xc5ce5367u,0x2u},
		value<36>{0xcb93a540u,0x2u}, value<36>{0xd158f71au,0x2u}, value<36>{0xd71e48f3u,0x2u}, value<36>{0xdce39accu,0x2u},
		value<36>{0x1d57135bu,0xdu}, value<36>{0x231c6534u,0xdu}, value<36>{0x28e1b70du,0xdu}, value<36>{0x2ea708e6u,0xdu},
		value<36>{0x346c5ac0u,0xdu}, value<36>{0x3a31ac99u,0xdu}, value<36>{0x3ff6fe72u,0xdu}, value<36>{0x45bc504cu,0xdu},
		value<36>{0x4b81a225u,0xdu}, value<36>{0x5146f3feu,0xdu}, value<36>{0x570c45d7u,0xdu}, value<36>{0x5cd197b1u,0xdu},
		value<36>{0x6296e98au,0xdu}, value<36>{0x685c3b63u,0xdu}, value<36>{0x6e218d3du,0xdu}, value<36>{0x73e6df16u,0xdu},
		value<36>{0x79ac30efu,0xdu}, value<36>{0x7f7182c9u,0xdu}, value<36>{0x8536d4a2u,0xdu}, value<36>{0x8afc267bu,0xdu},
		value<36>{0x90c17854u,0xdu}, value<36>{0x9686ca2eu,0xdu}, value<36>{0x9c4c1c07u,0xdu}, value<36>{0xa2116de0u,0xdu},
		value<36>{0xa7d6bfbau,0xdu}, value<36>{0xad9c1193u,0xdu}, value<36>{0xb361636cu,0xdu}, value<36>{0xb926b545u,0xdu},
		value<36>{0xbeec071fu,0xdu}, value<36>{0xc4b158f8u,0xdu}, value<36>{0xca76aad1u,0xdu}, value<36>{0xd03bfcabu,0xdu},
		value<36>{0xd6014e84u,0xdu}, value<36>{0xdbc6a05du,0xdu}, value<36>{0xe18bf237u,0xdu}, value<36>{0xe7514410u,0xdu},
		value<36>{0xed1695e9u,0xdu}, value<36>{0xf2dbe7c2u,0xdu}, value<36>{0xf8a1399cu,0xdu}, value<36>{0xfe668b75u,0xdu},
		value<36>{0x042bdd4eu,0xeu}, value<36>{0x09f12f28u,0xeu}, value<36>{0x0fb68101u,0xeu}, value<36>{0x157bd2dau,0xeu},
		value<36>{0x1b4124b3u,0xeu}, value<36>{0x2106768du,0xeu}, value<36>{0x26cbc866u,0xeu}, value<36>{0x2c911a3fu,0xeu},
		value<36>{0x32566c19u,0xeu}, value<36>{0x381bbdf2u,0xeu}, value<36>{0x3de10fcbu,0xeu}, value<36>{0x43a661a4u,0xeu},
		value<36>{0x496bb37eu,0xeu}, value<36>{0x4f310557u,0xeu}, value<36>{0x54f65730u,0xeu}, value<36>{0x5abba90au,0xeu},
		value<36>{0x6080fae3u,0xeu}, value<36>{0x66464cbcu,0xeu}, value<36>{0x6c0b9e96u,0xeu}, value<36>{0x71d0f06fu,0xeu},
		value<36>{0x77964248u,0xeu}, value<36>{0x7d5b9421u,0xeu}, value<36>{0x8320e5fbu,0xeu}, value<36>{0x88e637d4u,0xeu},
		value<36>{0x8eab89adu,0xeu}, value<36>{0x9470db87u,0xeu}, value<36>{0x9a362d60u,0xeu}, value<36>{0x9ffb7f39u,0xeu},
		value<36>{0xa5c0d112u,0xeu}, value<36>{0xab8622ecu,0xeu}, value<36>{0xb14b74c5u,0xeu}, value<36>{0xb710c69eu,0xeu},
		value<36>{0xbcd61878u,0xeu}, value<36>{0xc29b6a51u,0xeu}, value<36>{0xc860bc2au,0xeu}, value<36>{0xce260e03u,0xeu},
		value<36>{0xd3eb5fddu,0xeu}, value<36>{0xd9b0b1b6u,0xeu}, value<36>{0xdf76038fu,0xeu}, value<36>{0xe53b5569u,0xeu},
		value<36>{0xeb00a742u,0xeu}, value<36>{0xf0c5f91bu,0xeu}, value<36>{0xf68b4af5u,0xeu}, value<36>{0xfc509cceu,0xeu},
		value<36>{0x0215eea7u,0xfu}, value<36>{0x07db4080u,0xfu}, value<36>{0x0da0925au,0xfu}, value<36>{0x1365e433u,0xfu},
		value<36>{0x192b360cu,0xfu}, value<36>{0x1ef087e6u,0xfu}, value<36>{0x24b5d9bfu,0xfu}, value<36>{0x2a7b2b98u,0xfu},
		value<36>{0x30407d71u,0xfu}, value<36>{0x3605cf4bu,0xfu}, value<36>{0x3bcb2124u,0xfu}, value<36>{0x419072fdu,0xfu},
		value<36>{0x4755c4d7u,0xfu}, value<36>{0x4d1b16b0u,0xfu}, value<36>{0x52e06889u,0xfu}, value<36>{0x58a5ba63u,0xfu},
		value<36>{0x5e6b0c3cu,0xfu}, value<36>{0x64305e15u,0xfu}, value<36>{0x69f5afeeu,0xfu}, value<36>{0x6fbb01c8u,0xfu},
		value<36>{0x758053a1u,0xfu}, value<36>{0x7b45a57au,0xfu}, value<36>{0x810af754u,0xfu}, value<36>{0x86d0492du,0xfu},
		value<36>{0x8c959b06u,0xfu}, value<36>{0x925aecdfu,0xfu}, value<36>{0x98203eb9u,0xfu}, value<36>{0x9de59092u,0xfu},
		value<36>{0xa3aae26bu,0xfu}, value<36>{0xa9703445u,0xfu}, value<36>{0xaf35861eu,0xfu}, value<36>{0xb4fad7f7u,0xfu},
		value<36>{0xbac029d0u,0xfu}, value<36>{0xc0857baau,0xfu}, value<36>{0xc64acd83u,0xfu}, value<36>{0xcc101f5cu,0xfu},
		value<36>{0xd1d57136u,0xfu}, value<36>{0xd79ac30fu,0xfu}, value<36>{0xdd6014e8u,0xfu}, value<36>{0xe32566c2u,0xfu},
		value<36>{0xe8eab89bu,0xfu}, value<36>{0xeeb00a74u,0xfu}, value<36>{0xf4755c4du,0xfu}, value<36>{0xfa3aae27u,0xfu},
	};
	std::copy(std::begin(mem_init_6), std::end(mem_init_6), &memory_p_convert3.data[0]);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:142.9-142.81
	static const value<36> mem_init_7[256] {
		value<36>{0x00000000u,0x0u}, value<36>{0x0005c552u,0x0u}, value<36>{0x000b8aa4u,0x0u}, value<36>{0x00114ff6u,0x0u},
		value<36>{0x00171547u,0x0u}, value<36>{0x001cda99u,0x0u}, value<36>{0x00229febu,0x0u}, value<36>{0x0028653du,0x0u},
		value<36>{0x002e2a8fu,0x0u}, value<36>{0x0033efe1u,0x0u}, value<36>{0x0039b532u,0x0u}, value<36>{0x003f7a84u,0x0u},
		value<36>{0x00453fd6u,0x0u}, value<36>{0x004b0528u,0x0u}, value<36>{0x0050ca7au,0x0u}, value<36>{0x00568fccu,0x0u},
		value<36>{0x005c551eu,0x0u}, value<36>{0x00621a6fu,0x0u}, value<36>{0x0067dfc1u,0x0u}, value<36>{0x006da513u,0x0u},
		value<36>{0x00736a65u,0x0u}, value<36>{0x00792fb7u,0x0u}, value<36>{0x007ef509u,0x0u}, value<36>{0x0084ba5bu,0x0u},
		value<36>{0x008a7facu,0x0u}, value<36>{0x009044feu,0x0u}, value<36>{0x00960a50u,0x0u}, value<36>{0x009bcfa2u,0x0u},
		value<36>{0x00a194f4u,0x0u}, value<36>{0x00a75a46u,0x0u}, value<36>{0x00ad1f97u,0x0u}, value<36>{0x00b2e4e9u,0x0u},
		value<36>{0x00b8aa3bu,0x0u}, value<36>{0x00be6f8du,0x0u}, value<36>{0x00c434dfu,0x0u}, value<36>{0x00c9fa31u,0x0u},
		value<36>{0x00cfbf83u,0x0u}, value<36>{0x00d584d4u,0x0u}, value<36>{0x00db4a26u,0x0u}, value<36>{0x00e10f78u,0x0u},
		value<36>{0x00e6d4cau,0x0u}, value<36>{0x00ec9a1cu,0x0u}, value<36>{0x00f25f6eu,0x0u}, value<36>{0x00f824bfu,0x0u},
		value<36>{0x00fdea11u,0x0u}, value<36>{0x0103af63u,0x0u}, value<36>{0x010974b5u,0x0u}, value<36>{0x010f3a07u,0x0u},
		value<36>{0x0114ff59u,0x0u}, value<36>{0x011ac4abu,0x0u}, value<36>{0x012089fcu,0x0u}, value<36>{0x01264f4eu,0x0u},
		value<36>{0x012c14a0u,0x0u}, value<36>{0x0131d9f2u,0x0u}, value<36>{0x01379f44u,0x0u}, value<36>{0x013d6496u,0x0u},
		value<36>{0x014329e8u,0x0u}, value<36>{0x0148ef39u,0x0u}, value<36>{0x014eb48bu,0x0u}, value<36>{0x015479ddu,0x0u},
		value<36>{0x015a3f2fu,0x0u}, value<36>{0x01600481u,0x0u}, value<36>{0x0165c9d3u,0x0u}, value<36>{0x016b8f24u,0x0u},
		value<36>{0x01715476u,0x0u}, value<36>{0x017719c8u,0x0u}, value<36>{0x017cdf1au,0x0u}, value<36>{0x0182a46cu,0x0u},
		value<36>{0x018869beu,0x0u}, value<36>{0x018e2f10u,0x0u}, value<36>{0x0193f461u,0x0u}, value<36>{0x0199b9b3u,0x0u},
		value<36>{0x019f7f05u,0x0u}, value<36>{0x01a54457u,0x0u}, value<36>{0x01ab09a9u,0x0u}, value<36>{0x01b0cefbu,0x0u},
		value<36>{0x01b6944du,0x0u}, value<36>{0x01bc599eu,0x0u}, value<36>{0x01c21ef0u,0x0u}, value<36>{0x01c7e442u,0x0u},
		value<36>{0x01cda994u,0x0u}, value<36>{0x01d36ee6u,0x0u}, value<36>{0x01d93438u,0x0u}, value<36>{0x01def989u,0x0u},
		value<36>{0x01e4bedbu,0x0u}, value<36>{0x01ea842du,0x0u}, value<36>{0x01f0497fu,0x0u}, value<36>{0x01f60ed1u,0x0u},
		value<36>{0x01fbd423u,0x0u}, value<36>{0x02019975u,0x0u}, value<36>{0x02075ec6u,0x0u}, value<36>{0x020d2418u,0x0u},
		value<36>{0x0212e96au,0x0u}, value<36>{0x0218aebcu,0x0u}, value<36>{0x021e740eu,0x0u}, value<36>{0x02243960u,0x0u},
		value<36>{0x0229feb1u,0x0u}, value<36>{0x022fc403u,0x0u}, value<36>{0x02358955u,0x0u}, value<36>{0x023b4ea7u,0x0u},
		value<36>{0x024113f9u,0x0u}, value<36>{0x0246d94bu,0x0u}, value<36>{0x024c9e9du,0x0u}, value<36>{0x025263eeu,0x0u},
		value<36>{0x02582940u,0x0u}, value<36>{0x025dee92u,0x0u}, value<36>{0x0263b3e4u,0x0u}, value<36>{0x02697936u,0x0u},
		value<36>{0x026f3e88u,0x0u}, value<36>{0x027503dau,0x0u}, value<36>{0x027ac92bu,0x0u}, value<36>{0x02808e7du,0x0u},
		value<36>{0x028653cfu,0x0u}, value<36>{0x028c1921u,0x0u}, value<36>{0x0291de73u,0x0u}, value<36>{0x0297a3c5u,0x0u},
		value<36>{0x029d6916u,0x0u}, value<36>{0x02a32e68u,0x0u}, value<36>{0x02a8f3bau,0x0u}, value<36>{0x02aeb90cu,0x0u},
		value<36>{0x02b47e5eu,0x0u}, value<36>{0x02ba43b0u,0x0u}, value<36>{0x02c00902u,0x0u}, value<36>{0x02c5ce53u,0x0u},
		value<36>{0x02cb93a5u,0x0u}, value<36>{0x02d158f7u,0x0u}, value<36>{0x02d71e49u,0x0u}, value<36>{0x02dce39bu,0x0u},
		value<36>{0x02e2a8edu,0x0u}, value<36>{0x02e86e3eu,0x0u}, value<36>{0x02ee3390u,0x0u}, value<36>{0x02f3f8e2u,0x0u},
		value<36>{0x02f9be34u,0x0u}, value<36>{0x02ff8386u,0x0u}, value<36>{0x030548d8u,0x0u}, value<36>{0x030b0e2au,0x0u},
		value<36>{0x0310d37bu,0x0u}, value<36>{0x031698cdu,0x0u}, value<36>{0x031c5e1fu,0x0u}, value<36>{0x03222371u,0x0u},
		value<36>{0x0327e8c3u,0x0u}, value<36>{0x032dae15u,0x0u}, value<36>{0x03337367u,0x0u}, value<36>{0x033938b8u,0x0u},
		value<36>{0x033efe0au,0x0u}, value<36>{0x0344c35cu,0x0u}, value<36>{0x034a88aeu,0x0u}, value<36>{0x03504e00u,0x0u},
		value<36>{0x03561352u,0x0u}, value<36>{0x035bd8a3u,0x0u}, value<36>{0x03619df5u,0x0u}, value<36>{0x03676347u,0x0u},
		value<36>{0x036d2899u,0x0u}, value<36>{0x0372edebu,0x0u}, value<36>{0x0378b33du,0x0u}, value<36>{0x037e788fu,0x0u},
		value<36>{0x03843de0u,0x0u}, value<36>{0x038a0332u,0x0u}, value<36>{0x038fc884u,0x0u}, value<36>{0x03958dd6u,0x0u},
		value<36>{0x039b5328u,0x0u}, value<36>{0x03a1187au,0x0u}, value<36>{0x03a6ddccu,0x0u}, value<36>{0x03aca31du,0x0u},
		value<36>{0x03b2686fu,0x0u}, value<36>{0x03b82dc1u,0x0u}, value<36>{0x03bdf313u,0x0u}, value<36>{0x03c3b865u,0x0u},
		value<36>{0x03c97db7u,0x0u}, value<36>{0x03cf4308u,0x0u}, value<36>{0x03d5085au,0x0u}, value<36>{0x03dacdacu,0x0u},
		value<36>{0x03e092feu,0x0u}, value<36>{0x03e65850u,0x0u}, value<36>{0x03ec1da2u,0x0u}, value<36>{0x03f1e2f4u,0x0u},
		value<36>{0x03f7a845u,0x0u}, value<36>{0x03fd6d97u,0x0u}, value<36>{0x040332e9u,0x0u}, value<36>{0x0408f83bu,0x0u},
		value<36>{0x040ebd8du,0x0u}, value<36>{0x041482dfu,0x0u}, value<36>{0x041a4830u,0x0u}, value<36>{0x04200d82u,0x0u},
		value<36>{0x0425d2d4u,0x0u}, value<36>{0x042b9826u,0x0u}, value<36>{0x04315d78u,0x0u}, value<36>{0x043722cau,0x0u},
		value<36>{0x043ce81cu,0x0u}, value<36>{0x0442ad6du,0x0u}, value<36>{0x044872bfu,0x0u}, value<36>{0x044e3811u,0x0u},
		value<36>{0x0453fd63u,0x0u}, value<36>{0x0459c2b5u,0x0u}, value<36>{0x045f8807u,0x0u}, value<36>{0x04654d59u,0x0u},
		value<36>{0x046b12aau,0x0u}, value<36>{0x0470d7fcu,0x0u}, value<36>{0x04769d4eu,0x0u}, value<36>{0x047c62a0u,0x0u},
		value<36>{0x048227f2u,0x0u}, value<36>{0x0487ed44u,0x0u}, value<36>{0x048db295u,0x0u}, value<36>{0x049377e7u,0x0u},
		value<36>{0x04993d39u,0x0u}, value<36>{0x049f028bu,0x0u}, value<36>{0x04a4c7ddu,0x0u}, value<36>{0x04aa8d2fu,0x0u},
		value<36>{0x04b05281u,0x0u}, value<36>{0x04b617d2u,0x0u}, value<36>{0x04bbdd24u,0x0u}, value<36>{0x04c1a276u,0x0u},
		value<36>{0x04c767c8u,0x0u}, value<36>{0x04cd2d1au,0x0u}, value<36>{0x04d2f26cu,0x0u}, value<36>{0x04d8b7bdu,0x0u},
		value<36>{0x04de7d0fu,0x0u}, value<36>{0x04e44261u,0x0u}, value<36>{0x04ea07b3u,0x0u}, value<36>{0x04efcd05u,0x0u},
		value<36>{0x04f59257u,0x0u}, value<36>{0x04fb57a9u,0x0u}, value<36>{0x05011cfau,0x0u}, value<36>{0x0506e24cu,0x0u},
		value<36>{0x050ca79eu,0x0u}, value<36>{0x05126cf0u,0x0u}, value<36>{0x05183242u,0x0u}, value<36>{0x051df794u,0x0u},
		value<36>{0x0523bce6u,0x0u}, value<36>{0x05298237u,0x0u}, value<36>{0x052f4789u,0x0u}, value<36>{0x05350cdbu,0x0u},
		value<36>{0x053ad22du,0x0u}, value<36>{0x0540977fu,0x0u}, value<36>{0x05465cd1u,0x0u}, value<36>{0x054c2222u,0x0u},
		value<36>{0x0551e774u,0x0u}, value<36>{0x0557acc6u,0x0u}, value<36>{0x055d7218u,0x0u}, value<36>{0x0563376au,0x0u},
		value<36>{0x0568fcbcu,0x0u}, value<36>{0x056ec20eu,0x0u}, value<36>{0x0574875fu,0x0u}, value<36>{0x057a4cb1u,0x0u},
		value<36>{0x05801203u,0x0u}, value<36>{0x0585d755u,0x0u}, value<36>{0x058b9ca7u,0x0u}, value<36>{0x059161f9u,0x0u},
		value<36>{0x0597274bu,0x0u}, value<36>{0x059cec9cu,0x0u}, value<36>{0x05a2b1eeu,0x0u}, value<36>{0x05a87740u,0x0u},
		value<36>{0x05ae3c92u,0x0u}, value<36>{0x05b401e4u,0x0u}, value<36>{0x05b9c736u,0x0u}, value<36>{0x05bf8c87u,0x0u},
	};
	std::copy(std::begin(mem_init_7), std::end(mem_init_7), &memory_p_convert2.data[0]);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:141.9-141.81
	static const value<36> mem_init_8[256] {
		value<36>{0x00000000u,0x0u}, value<36>{0x000005c5u,0x0u}, value<36>{0x00000b8bu,0x0u}, value<36>{0x00001150u,0x0u},
		value<36>{0x00001715u,0x0u}, value<36>{0x00001cdbu,0x0u}, value<36>{0x000022a0u,0x0u}, value<36>{0x00002865u,0x0u},
		value<36>{0x00002e2bu,0x0u}, value<36>{0x000033f0u,0x0u}, value<36>{0x000039b5u,0x0u}, value<36>{0x00003f7bu,0x0u},
		value<36>{0x00004540u,0x0u}, value<36>{0x00004b05u,0x0u}, value<36>{0x000050cau,0x0u}, value<36>{0x00005690u,0x0u},
		value<36>{0x00005c55u,0x0u}, value<36>{0x0000621au,0x0u}, value<36>{0x000067e0u,0x0u}, value<36>{0x00006da5u,0x0u},
		value<36>{0x0000736au,0x0u}, value<36>{0x00007930u,0x0u}, value<36>{0x00007ef5u,0x0u}, value<36>{0x000084bau,0x0u},
		value<36>{0x00008a80u,0x0u}, value<36>{0x00009045u,0x0u}, value<36>{0x0000960au,0x0u}, value<36>{0x00009bd0u,0x0u},
		value<36>{0x0000a195u,0x0u}, value<36>{0x0000a75au,0x0u}, value<36>{0x0000ad20u,0x0u}, value<36>{0x0000b2e5u,0x0u},
		value<36>{0x0000b8aau,0x0u}, value<36>{0x0000be70u,0x0u}, value<36>{0x0000c435u,0x0u}, value<36>{0x0000c9fau,0x0u},
		value<36>{0x0000cfc0u,0x0u}, value<36>{0x0000d585u,0x0u}, value<36>{0x0000db4au,0x0u}, value<36>{0x0000e10fu,0x0u},
		value<36>{0x0000e6d5u,0x0u}, value<36>{0x0000ec9au,0x0u}, value<36>{0x0000f25fu,0x0u}, value<36>{0x0000f825u,0x0u},
		value<36>{0x0000fdeau,0x0u}, value<36>{0x000103afu,0x0u}, value<36>{0x00010975u,0x0u}, value<36>{0x00010f3au,0x0u},
		value<36>{0x000114ffu,0x0u}, value<36>{0x00011ac5u,0x0u}, value<36>{0x0001208au,0x0u}, value<36>{0x0001264fu,0x0u},
		value<36>{0x00012c15u,0x0u}, value<36>{0x000131dau,0x0u}, value<36>{0x0001379fu,0x0u}, value<36>{0x00013d65u,0x0u},
		value<36>{0x0001432au,0x0u}, value<36>{0x000148efu,0x0u}, value<36>{0x00014eb5u,0x0u}, value<36>{0x0001547au,0x0u},
		value<36>{0x00015a3fu,0x0u}, value<36>{0x00016005u,0x0u}, value<36>{0x000165cau,0x0u}, value<36>{0x00016b8fu,0x0u},
		value<36>{0x00017154u,0x0u}, value<36>{0x0001771au,0x0u}, value<36>{0x00017cdfu,0x0u}, value<36>{0x000182a4u,0x0u},
		value<36>{0x0001886au,0x0u}, value<36>{0x00018e2fu,0x0u}, value<36>{0x000193f4u,0x0u}, value<36>{0x000199bau,0x0u},
		value<36>{0x00019f7fu,0x0u}, value<36>{0x0001a544u,0x0u}, value<36>{0x0001ab0au,0x0u}, value<36>{0x0001b0cfu,0x0u},
		value<36>{0x0001b694u,0x0u}, value<36>{0x0001bc5au,0x0u}, value<36>{0x0001c21fu,0x0u}, value<36>{0x0001c7e4u,0x0u},
		value<36>{0x0001cdaau,0x0u}, value<36>{0x0001d36fu,0x0u}, value<36>{0x0001d934u,0x0u}, value<36>{0x0001defau,0x0u},
		value<36>{0x0001e4bfu,0x0u}, value<36>{0x0001ea84u,0x0u}, value<36>{0x0001f049u,0x0u}, value<36>{0x0001f60fu,0x0u},
		value<36>{0x0001fbd4u,0x0u}, value<36>{0x00020199u,0x0u}, value<36>{0x0002075fu,0x0u}, value<36>{0x00020d24u,0x0u},
		value<36>{0x000212e9u,0x0u}, value<36>{0x000218afu,0x0u}, value<36>{0x00021e74u,0x0u}, value<36>{0x00022439u,0x0u},
		value<36>{0x000229ffu,0x0u}, value<36>{0x00022fc4u,0x0u}, value<36>{0x00023589u,0x0u}, value<36>{0x00023b4fu,0x0u},
		value<36>{0x00024114u,0x0u}, value<36>{0x000246d9u,0x0u}, value<36>{0x00024c9fu,0x0u}, value<36>{0x00025264u,0x0u},
		value<36>{0x00025829u,0x0u}, value<36>{0x00025defu,0x0u}, value<36>{0x000263b4u,0x0u}, value<36>{0x00026979u,0x0u},
		value<36>{0x00026f3fu,0x0u}, value<36>{0x00027504u,0x0u}, value<36>{0x00027ac9u,0x0u}, value<36>{0x0002808eu,0x0u},
		value<36>{0x00028654u,0x0u}, value<36>{0x00028c19u,0x0u}, value<36>{0x000291deu,0x0u}, value<36>{0x000297a4u,0x0u},
		value<36>{0x00029d69u,0x0u}, value<36>{0x0002a32eu,0x0u}, value<36>{0x0002a8f4u,0x0u}, value<36>{0x0002aeb9u,0x0u},
		value<36>{0x0002b47eu,0x0u}, value<36>{0x0002ba44u,0x0u}, value<36>{0x0002c009u,0x0u}, value<36>{0x0002c5ceu,0x0u},
		value<36>{0x0002cb94u,0x0u}, value<36>{0x0002d159u,0x0u}, value<36>{0x0002d71eu,0x0u}, value<36>{0x0002dce4u,0x0u},
		value<36>{0x0002e2a9u,0x0u}, value<36>{0x0002e86eu,0x0u}, value<36>{0x0002ee34u,0x0u}, value<36>{0x0002f3f9u,0x0u},
		value<36>{0x0002f9beu,0x0u}, value<36>{0x0002ff84u,0x0u}, value<36>{0x00030549u,0x0u}, value<36>{0x00030b0eu,0x0u},
		value<36>{0x000310d3u,0x0u}, value<36>{0x00031699u,0x0u}, value<36>{0x00031c5eu,0x0u}, value<36>{0x00032223u,0x0u},
		value<36>{0x000327e9u,0x0u}, value<36>{0x00032daeu,0x0u}, value<36>{0x00033373u,0x0u}, value<36>{0x00033939u,0x0u},
		value<36>{0x00033efeu,0x0u}, value<36>{0x000344c3u,0x0u}, value<36>{0x00034a89u,0x0u}, value<36>{0x0003504eu,0x0u},
		value<36>{0x00035613u,0x0u}, value<36>{0x00035bd9u,0x0u}, value<36>{0x0003619eu,0x0u}, value<36>{0x00036763u,0x0u},
		value<36>{0x00036d29u,0x0u}, value<36>{0x000372eeu,0x0u}, value<36>{0x000378b3u,0x0u}, value<36>{0x00037e79u,0x0u},
		value<36>{0x0003843eu,0x0u}, value<36>{0x00038a03u,0x0u}, value<36>{0x00038fc9u,0x0u}, value<36>{0x0003958eu,0x0u},
		value<36>{0x00039b53u,0x0u}, value<36>{0x0003a118u,0x0u}, value<36>{0x0003a6deu,0x0u}, value<36>{0x0003aca3u,0x0u},
		value<36>{0x0003b268u,0x0u}, value<36>{0x0003b82eu,0x0u}, value<36>{0x0003bdf3u,0x0u}, value<36>{0x0003c3b8u,0x0u},
		value<36>{0x0003c97eu,0x0u}, value<36>{0x0003cf43u,0x0u}, value<36>{0x0003d508u,0x0u}, value<36>{0x0003daceu,0x0u},
		value<36>{0x0003e093u,0x0u}, value<36>{0x0003e658u,0x0u}, value<36>{0x0003ec1eu,0x0u}, value<36>{0x0003f1e3u,0x0u},
		value<36>{0x0003f7a8u,0x0u}, value<36>{0x0003fd6eu,0x0u}, value<36>{0x00040333u,0x0u}, value<36>{0x000408f8u,0x0u},
		value<36>{0x00040ebeu,0x0u}, value<36>{0x00041483u,0x0u}, value<36>{0x00041a48u,0x0u}, value<36>{0x0004200eu,0x0u},
		value<36>{0x000425d3u,0x0u}, value<36>{0x00042b98u,0x0u}, value<36>{0x0004315du,0x0u}, value<36>{0x00043723u,0x0u},
		value<36>{0x00043ce8u,0x0u}, value<36>{0x000442adu,0x0u}, value<36>{0x00044873u,0x0u}, value<36>{0x00044e38u,0x0u},
		value<36>{0x000453fdu,0x0u}, value<36>{0x000459c3u,0x0u}, value<36>{0x00045f88u,0x0u}, value<36>{0x0004654du,0x0u},
		value<36>{0x00046b13u,0x0u}, value<36>{0x000470d8u,0x0u}, value<36>{0x0004769du,0x0u}, value<36>{0x00047c63u,0x0u},
		value<36>{0x00048228u,0x0u}, value<36>{0x000487edu,0x0u}, value<36>{0x00048db3u,0x0u}, value<36>{0x00049378u,0x0u},
		value<36>{0x0004993du,0x0u}, value<36>{0x00049f03u,0x0u}, value<36>{0x0004a4c8u,0x0u}, value<36>{0x0004aa8du,0x0u},
		value<36>{0x0004b053u,0x0u}, value<36>{0x0004b618u,0x0u}, value<36>{0x0004bbddu,0x0u}, value<36>{0x0004c1a2u,0x0u},
		value<36>{0x0004c768u,0x0u}, value<36>{0x0004cd2du,0x0u}, value<36>{0x0004d2f2u,0x0u}, value<36>{0x0004d8b8u,0x0u},
		value<36>{0x0004de7du,0x0u}, value<36>{0x0004e442u,0x0u}, value<36>{0x0004ea08u,0x0u}, value<36>{0x0004efcdu,0x0u},
		value<36>{0x0004f592u,0x0u}, value<36>{0x0004fb58u,0x0u}, value<36>{0x0005011du,0x0u}, value<36>{0x000506e2u,0x0u},
		value<36>{0x00050ca8u,0x0u}, value<36>{0x0005126du,0x0u}, value<36>{0x00051832u,0x0u}, value<36>{0x00051df8u,0x0u},
		value<36>{0x000523bdu,0x0u}, value<36>{0x00052982u,0x0u}, value<36>{0x00052f48u,0x0u}, value<36>{0x0005350du,0x0u},
		value<36>{0x00053ad2u,0x0u}, value<36>{0x00054097u,0x0u}, value<36>{0x0005465du,0x0u}, value<36>{0x00054c22u,0x0u},
		value<36>{0x000551e7u,0x0u}, value<36>{0x000557adu,0x0u}, value<36>{0x00055d72u,0x0u}, value<36>{0x00056337u,0x0u},
		value<36>{0x000568fdu,0x0u}, value<36>{0x00056ec2u,0x0u}, value<36>{0x00057487u,0x0u}, value<36>{0x00057a4du,0x0u},
		value<36>{0x00058012u,0x0u}, value<36>{0x000585d7u,0x0u}, value<36>{0x00058b9du,0x0u}, value<36>{0x00059162u,0x0u},
		value<36>{0x00059727u,0x0u}, value<36>{0x00059cedu,0x0u}, value<36>{0x0005a2b2u,0x0u}, value<36>{0x0005a877u,0x0u},
		value<36>{0x0005ae3du,0x0u}, value<36>{0x0005b402u,0x0u}, value<36>{0x0005b9c7u,0x0u}, value<36>{0x0005bf8du,0x0u},
	};
	std::copy(std::begin(mem_init_8), std::end(mem_init_8), &memory_p_convert1.data[0]);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:140.9-140.81
	static const value<36> mem_init_9[256] {
		value<36>{0x00000000u,0x0u}, value<36>{0x00000006u,0x0u}, value<36>{0x0000000cu,0x0u}, value<36>{0x00000011u,0x0u},
		value<36>{0x00000017u,0x0u}, value<36>{0x0000001du,0x0u}, value<36>{0x00000023u,0x0u}, value<36>{0x00000028u,0x0u},
		value<36>{0x0000002eu,0x0u}, value<36>{0x00000034u,0x0u}, value<36>{0x0000003au,0x0u}, value<36>{0x0000003fu,0x0u},
		value<36>{0x00000045u,0x0u}, value<36>{0x0000004bu,0x0u}, value<36>{0x00000051u,0x0u}, value<36>{0x00000057u,0x0u},
		value<36>{0x0000005cu,0x0u}, value<36>{0x00000062u,0x0u}, value<36>{0x00000068u,0x0u}, value<36>{0x0000006eu,0x0u},
		value<36>{0x00000073u,0x0u}, value<36>{0x00000079u,0x0u}, value<36>{0x0000007fu,0x0u}, value<36>{0x00000085u,0x0u},
		value<36>{0x0000008au,0x0u}, value<36>{0x00000090u,0x0u}, value<36>{0x00000096u,0x0u}, value<36>{0x0000009cu,0x0u},
		value<36>{0x000000a2u,0x0u}, value<36>{0x000000a7u,0x0u}, value<36>{0x000000adu,0x0u}, value<36>{0x000000b3u,0x0u},
		value<36>{0x000000b9u,0x0u}, value<36>{0x000000beu,0x0u}, value<36>{0x000000c4u,0x0u}, value<36>{0x000000cau,0x0u},
		value<36>{0x000000d0u,0x0u}, value<36>{0x000000d6u,0x0u}, value<36>{0x000000dbu,0x0u}, value<36>{0x000000e1u,0x0u},
		value<36>{0x000000e7u,0x0u}, value<36>{0x000000edu,0x0u}, value<36>{0x000000f2u,0x0u}, value<36>{0x000000f8u,0x0u},
		value<36>{0x000000feu,0x0u}, value<36>{0x00000104u,0x0u}, value<36>{0x00000109u,0x0u}, value<36>{0x0000010fu,0x0u},
		value<36>{0x00000115u,0x0u}, value<36>{0x0000011bu,0x0u}, value<36>{0x00000121u,0x0u}, value<36>{0x00000126u,0x0u},
		value<36>{0x0000012cu,0x0u}, value<36>{0x00000132u,0x0u}, value<36>{0x00000138u,0x0u}, value<36>{0x0000013du,0x0u},
		value<36>{0x00000143u,0x0u}, value<36>{0x00000149u,0x0u}, value<36>{0x0000014fu,0x0u}, value<36>{0x00000154u,0x0u},
		value<36>{0x0000015au,0x0u}, value<36>{0x00000160u,0x0u}, value<36>{0x00000166u,0x0u}, value<36>{0x0000016cu,0x0u},
		value<36>{0x00000171u,0x0u}, value<36>{0x00000177u,0x0u}, value<36>{0x0000017du,0x0u}, value<36>{0x00000183u,0x0u},
		value<36>{0x00000188u,0x0u}, value<36>{0x0000018eu,0x0u}, value<36>{0x00000194u,0x0u}, value<36>{0x0000019au,0x0u},
		value<36>{0x0000019fu,0x0u}, value<36>{0x000001a5u,0x0u}, value<36>{0x000001abu,0x0u}, value<36>{0x000001b1u,0x0u},
		value<36>{0x000001b7u,0x0u}, value<36>{0x000001bcu,0x0u}, value<36>{0x000001c2u,0x0u}, value<36>{0x000001c8u,0x0u},
		value<36>{0x000001ceu,0x0u}, value<36>{0x000001d3u,0x0u}, value<36>{0x000001d9u,0x0u}, value<36>{0x000001dfu,0x0u},
		value<36>{0x000001e5u,0x0u}, value<36>{0x000001ebu,0x0u}, value<36>{0x000001f0u,0x0u}, value<36>{0x000001f6u,0x0u},
		value<36>{0x000001fcu,0x0u}, value<36>{0x00000202u,0x0u}, value<36>{0x00000207u,0x0u}, value<36>{0x0000020du,0x0u},
		value<36>{0x00000213u,0x0u}, value<36>{0x00000219u,0x0u}, value<36>{0x0000021eu,0x0u}, value<36>{0x00000224u,0x0u},
		value<36>{0x0000022au,0x0u}, value<36>{0x00000230u,0x0u}, value<36>{0x00000236u,0x0u}, value<36>{0x0000023bu,0x0u},
		value<36>{0x00000241u,0x0u}, value<36>{0x00000247u,0x0u}, value<36>{0x0000024du,0x0u}, value<36>{0x00000252u,0x0u},
		value<36>{0x00000258u,0x0u}, value<36>{0x0000025eu,0x0u}, value<36>{0x00000264u,0x0u}, value<36>{0x00000269u,0x0u},
		value<36>{0x0000026fu,0x0u}, value<36>{0x00000275u,0x0u}, value<36>{0x0000027bu,0x0u}, value<36>{0x00000281u,0x0u},
		value<36>{0x00000286u,0x0u}, value<36>{0x0000028cu,0x0u}, value<36>{0x00000292u,0x0u}, value<36>{0x00000298u,0x0u},
		value<36>{0x0000029du,0x0u}, value<36>{0x000002a3u,0x0u}, value<36>{0x000002a9u,0x0u}, value<36>{0x000002afu,0x0u},
		value<36>{0x000002b4u,0x0u}, value<36>{0x000002bau,0x0u}, value<36>{0x000002c0u,0x0u}, value<36>{0x000002c6u,0x0u},
		value<36>{0x000002ccu,0x0u}, value<36>{0x000002d1u,0x0u}, value<36>{0x000002d7u,0x0u}, value<36>{0x000002ddu,0x0u},
		value<36>{0x000002e3u,0x0u}, value<36>{0x000002e8u,0x0u}, value<36>{0x000002eeu,0x0u}, value<36>{0x000002f4u,0x0u},
		value<36>{0x000002fau,0x0u}, value<36>{0x00000300u,0x0u}, value<36>{0x00000305u,0x0u}, value<36>{0x0000030bu,0x0u},
		value<36>{0x00000311u,0x0u}, value<36>{0x00000317u,0x0u}, value<36>{0x0000031cu,0x0u}, value<36>{0x00000322u,0x0u},
		value<36>{0x00000328u,0x0u}, value<36>{0x0000032eu,0x0u}, value<36>{0x00000333u,0x0u}, value<36>{0x00000339u,0x0u},
		value<36>{0x0000033fu,0x0u}, value<36>{0x00000345u,0x0u}, value<36>{0x0000034bu,0x0u}, value<36>{0x00000350u,0x0u},
		value<36>{0x00000356u,0x0u}, value<36>{0x0000035cu,0x0u}, value<36>{0x00000362u,0x0u}, value<36>{0x00000367u,0x0u},
		value<36>{0x0000036du,0x0u}, value<36>{0x00000373u,0x0u}, value<36>{0x00000379u,0x0u}, value<36>{0x0000037eu,0x0u},
		value<36>{0x00000384u,0x0u}, value<36>{0x0000038au,0x0u}, value<36>{0x00000390u,0x0u}, value<36>{0x00000396u,0x0u},
		value<36>{0x0000039bu,0x0u}, value<36>{0x000003a1u,0x0u}, value<36>{0x000003a7u,0x0u}, value<36>{0x000003adu,0x0u},
		value<36>{0x000003b2u,0x0u}, value<36>{0x000003b8u,0x0u}, value<36>{0x000003beu,0x0u}, value<36>{0x000003c4u,0x0u},
		value<36>{0x000003c9u,0x0u}, value<36>{0x000003cfu,0x0u}, value<36>{0x000003d5u,0x0u}, value<36>{0x000003dbu,0x0u},
		value<36>{0x000003e1u,0x0u}, value<36>{0x000003e6u,0x0u}, value<36>{0x000003ecu,0x0u}, value<36>{0x000003f2u,0x0u},
		value<36>{0x000003f8u,0x0u}, value<36>{0x000003fdu,0x0u}, value<36>{0x00000403u,0x0u}, value<36>{0x00000409u,0x0u},
		value<36>{0x0000040fu,0x0u}, value<36>{0x00000415u,0x0u}, value<36>{0x0000041au,0x0u}, value<36>{0x00000420u,0x0u},
		value<36>{0x00000426u,0x0u}, value<36>{0x0000042cu,0x0u}, value<36>{0x00000431u,0x0u}, value<36>{0x00000437u,0x0u},
		value<36>{0x0000043du,0x0u}, value<36>{0x00000443u,0x0u}, value<36>{0x00000448u,0x0u}, value<36>{0x0000044eu,0x0u},
		value<36>{0x00000454u,0x0u}, value<36>{0x0000045au,0x0u}, value<36>{0x00000460u,0x0u}, value<36>{0x00000465u,0x0u},
		value<36>{0x0000046bu,0x0u}, value<36>{0x00000471u,0x0u}, value<36>{0x00000477u,0x0u}, value<36>{0x0000047cu,0x0u},
		value<36>{0x00000482u,0x0u}, value<36>{0x00000488u,0x0u}, value<36>{0x0000048eu,0x0u}, value<36>{0x00000493u,0x0u},
		value<36>{0x00000499u,0x0u}, value<36>{0x0000049fu,0x0u}, value<36>{0x000004a5u,0x0u}, value<36>{0x000004abu,0x0u},
		value<36>{0x000004b0u,0x0u}, value<36>{0x000004b6u,0x0u}, value<36>{0x000004bcu,0x0u}, value<36>{0x000004c2u,0x0u},
		value<36>{0x000004c7u,0x0u}, value<36>{0x000004cdu,0x0u}, value<36>{0x000004d3u,0x0u}, value<36>{0x000004d9u,0x0u},
		value<36>{0x000004deu,0x0u}, value<36>{0x000004e4u,0x0u}, value<36>{0x000004eau,0x0u}, value<36>{0x000004f0u,0x0u},
		value<36>{0x000004f6u,0x0u}, value<36>{0x000004fbu,0x0u}, value<36>{0x00000501u,0x0u}, value<36>{0x00000507u,0x0u},
		value<36>{0x0000050du,0x0u}, value<36>{0x00000512u,0x0u}, value<36>{0x00000518u,0x0u}, value<36>{0x0000051eu,0x0u},
		value<36>{0x00000524u,0x0u}, value<36>{0x0000052au,0x0u}, value<36>{0x0000052fu,0x0u}, value<36>{0x00000535u,0x0u},
		value<36>{0x0000053bu,0x0u}, value<36>{0x00000541u,0x0u}, value<36>{0x00000546u,0x0u}, value<36>{0x0000054cu,0x0u},
		value<36>{0x00000552u,0x0u}, value<36>{0x00000558u,0x0u}, value<36>{0x0000055du,0x0u}, value<36>{0x00000563u,0x0u},
		value<36>{0x00000569u,0x0u}, value<36>{0x0000056fu,0x0u}, value<36>{0x00000575u,0x0u}, value<36>{0x0000057au,0x0u},
		value<36>{0x00000580u,0x0u}, value<36>{0x00000586u,0x0u}, value<36>{0x0000058cu,0x0u}, value<36>{0x00000591u,0x0u},
		value<36>{0x00000597u,0x0u}, value<36>{0x0000059du,0x0u}, value<36>{0x000005a3u,0x0u}, value<36>{0x000005a8u,0x0u},
		value<36>{0x000005aeu,0x0u}, value<36>{0x000005b4u,0x0u}, value<36>{0x000005bau,0x0u}, value<36>{0x000005c0u,0x0u},
	};
	std::copy(std::begin(mem_init_9), std::end(mem_init_9), &memory_p_convert0.data[0]);
	cell_p_u__exp__interp.reset();
	cell_p_u__log__interp.reset();
}

bool p_champion__v2__eml__math::eval(performer *performer) {
	bool converged = false;
	bool posedge_p_clk = this->posedge_p_clk();
	value<64> i_procmux_24_4265__Y;
	value<64> i_procmux_24_4262__Y;
	value<64> i_procmux_24_4259__Y;
	value<64> i_procmux_24_4256__Y;
	value<64> i_procmux_24_4253__Y;
	value<64> i_procmux_24_4250__Y;
	value<64> i_procmux_24_4247__Y;
	value<64> i_procmux_24_4244__Y;
	value<64> i_procmux_24_4241__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.26-209.33
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_224__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289.24-289.31
	value<64> i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_222;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.26-208.33
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_221__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289.24-289.31
	value<64> i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_219;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.26-207.34
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_218__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289.24-289.31
	value<64> i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_216;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.26-206.35
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_215__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289.24-289.31
	value<64> i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_213;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.26-205.35
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_212__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.26-209.33
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_204__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218.28-218.35
	value<64> i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_202;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.26-208.33
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_201__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218.28-218.35
	value<64> i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_199;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.26-207.34
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_198__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218.28-218.35
	value<64> i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_196;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.26-206.35
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_195__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218.28-218.35
	value<64> i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_193;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.26-205.35
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_192__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:237.22-237.28
	value<53> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_237_24_memrd_24_116_24__5c_exptab__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:235.22-235.29
	value<9> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_235_24_memrd_24_115_24__5c_expbias__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:170.19-170.27
	value<36> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_170_24_memrd_24_106_24__5c_convert3__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:169.19-169.27
	value<36> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_169_24_memrd_24_105_24__5c_convert2__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:168.19-168.27
	value<36> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_168_24_memrd_24_104_24__5c_convert1__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:167.19-167.27
	value<36> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_167_24_memrd_24_103_24__5c_convert0__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:162.19-162.26
	value<9> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_162_24_memrd_24_102_24__5c_logbias__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:160.19-160.27
	value<39> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_160_24_memrd_24_99_24__5c_exponent__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:159.19-159.25
	value<53> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_159_24_memrd_24_97_24__5c_logtab__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:155.18-155.51
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_155_24_logic__or_24_93__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:309.23-309.27
	value<10> p_bias;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:306.23-306.31
	value<1> p_round__up;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289.17-289.20
	value<6> p_pos;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:270.17-270.21
	value<8> p_diff;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269.17-269.19
	value<1> p_rb;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:178.28-178.37
	value<32> p_exp__value;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:178.17-178.26
	value<32> p_log__value;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:155.10-155.15
	value<1> p_b__bad;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:112.17-112.21
	value<32> p_mant;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:111.17-111.19
	value<8> p_ae;
	// connection
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_212__Y = p_total.curr.slice<32>().val();
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.26-205.35
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205$reduce_or$192
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_192__Y = reduce_or<1>(value<25>{0u}.concat(p_absln.curr.slice<38,32>()).val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.41-205.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.37-205.65
	// cell $procmux$4250
	i_procmux_24_4250__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_212__Y ? value<63>{0u,0u}.concat(p_total.curr.slice<32>()).val() : value<31>{0u}.concat(p_total.curr).val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.41-205.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.37-205.65
	// cell $procmux$4265
	i_procmux_24_4265__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_192__Y ? value<57>{0u,0u}.concat(p_absln.curr.slice<38,32>()).val() : value<25>{0u}.concat(p_absln.curr).val());
	// connection
	i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_213 = i_procmux_24_4250__Y;
	// connection
	i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_193 = i_procmux_24_4265__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.26-206.35
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206$reduce_or$215
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_215__Y = reduce_or<1>(i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_213.slice<31,16>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.26-206.35
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206$reduce_or$195
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_195__Y = reduce_or<1>(i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_193.slice<31,16>().val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.41-206.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.37-206.65
	// cell $procmux$4247
	i_procmux_24_4247__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_215__Y ? value<16>{0u}.concat(i_procmux_24_4250__Y.slice<63,16>()).val() : i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_213);
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.41-206.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.37-206.65
	// cell $procmux$4262
	i_procmux_24_4262__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_195__Y ? value<16>{0u}.concat(i_procmux_24_4265__Y.slice<63,16>()).val() : i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_193);
	// connection
	i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_216 = i_procmux_24_4247__Y;
	// connection
	i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_196 = i_procmux_24_4262__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.26-207.34
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207$reduce_or$218
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_218__Y = reduce_or<1>(i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_216.slice<15,8>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.26-207.34
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207$reduce_or$198
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_198__Y = reduce_or<1>(i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_196.slice<15,8>().val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.41-207.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.37-207.64
	// cell $procmux$4244
	i_procmux_24_4244__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_218__Y ? value<8>{0u}.concat(i_procmux_24_4247__Y.slice<63,8>()).val() : i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_216);
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.41-207.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.37-207.64
	// cell $procmux$4259
	i_procmux_24_4259__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_198__Y ? value<8>{0u}.concat(i_procmux_24_4262__Y.slice<63,8>()).val() : i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_196);
	// connection
	i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_219 = i_procmux_24_4244__Y;
	// connection
	i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_199 = i_procmux_24_4259__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.26-208.33
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208$reduce_or$221
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_221__Y = reduce_or<1>(i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_219.slice<7,4>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.26-208.33
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208$reduce_or$201
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_201__Y = reduce_or<1>(i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_199.slice<7,4>().val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.41-208.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.37-208.64
	// cell $procmux$4241
	i_procmux_24_4241__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_221__Y ? value<4>{0u}.concat(i_procmux_24_4244__Y.slice<63,4>()).val() : i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_219);
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.41-208.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.37-208.64
	// cell $procmux$4256
	i_procmux_24_4256__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_201__Y ? value<4>{0u}.concat(i_procmux_24_4259__Y.slice<63,4>()).val() : i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_199);
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:306$logic_and$161 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:306$logic_or$160 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:306$reduce_or$159
	p_round__up = logic_and<1>(p_aligned.curr.slice<8>().val(), logic_or<1>(reduce_or<1>(p_aligned.curr.slice<7,0>().val()), p_aligned.curr.slice<9>().val()));
	// connection
	i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_222 = i_procmux_24_4241__Y;
	// connection
	i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_202 = i_procmux_24_4256__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.26-209.33
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209$reduce_or$224
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_224__Y = reduce_or<1>(i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_222.slice<3,2>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.26-209.33
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209$reduce_or$204
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_204__Y = reduce_or<1>(i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_202.slice<3,2>().val());
	// connection
	p_ae = p_a.slice<30,23>().val();
	// connection
	p_mant = value<9>{0x1u}.concat(p_a.slice<22,0>()).val();
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269$logic_or$137 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269$logic_and$136 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269$gt$135 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269$eq$134 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269$gt$133
	p_rb = logic_or<1>(gt_uu<1>(p_le1.curr, p_xe.curr), logic_and<1>(eq_uu<1>(p_le1.curr, p_xe.curr), gt_uu<1>(p_lm1.curr, p_xm.curr)));
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.41-209.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.37-209.64
	// cell $procmux$4253
	i_procmux_24_4253__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_204__Y ? value<2>{0u}.concat(i_procmux_24_4256__Y.slice<63,2>()).val() : i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_202);
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:309$add$165 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:308$logic_and$164 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:308$reduce_and$163
	p_bias = add_ss<10>(p_bias0.curr, value<9>{0u}.concat(logic_and<1>(reduce_and<1>(p_aligned.curr.slice<32,9>().val()), p_round__up)).val());
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:155$logic_or$93 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:155$eq$92
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_155_24_logic__or_24_93__Y = logic_or<1>(p_bdel.curr.slice<31>().val(), logic_not<1>(p_bdel.curr.slice<30,23>().val()));
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.41-209.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.37-209.64
	// cell $procmux$4238
	p_pos = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_212__Y.concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_215__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_218__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_221__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_224__Y).concat((i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_224__Y ? value<2>{0u}.concat(i_procmux_24_4241__Y.slice<63,2>()).val() : i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_222).slice<1>()).val();
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:270$ternary$140 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:270$sub$138 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:270$sub$139
	p_diff = (p_rb ? sub_uu<8>(p_le1.curr, p_xe.curr) : sub_uu<8>(p_xe.curr, p_le1.curr));
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:226.28-232.6
	// cell \u_exp_interp
	cell_p_u__exp__interp.p_correction = p_xb1.curr;
	cell_p_u__exp__interp.p_remn = p_er1.curr;
	cell_p_u__exp__interp.p_word__in = p_ex1.curr;
	cell_p_u__exp__interp.p_clk = p_clk;
	if (cell_p_u__exp__interp.eval(performer)) {
		p_exp__value = cell_p_u__exp__interp.p_value.curr;
	} else {
		converged = false;
		p_exp__value = cell_p_u__exp__interp.p_value.curr;
	}
	// connection
	p_b__bad = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_155_24_logic__or_24_93__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:170.19-170.27
	// memory \convert3 read port 0
	auto tmp_8 = memory_index(p_fixeda.curr.slice<31,24>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_8.valid && "out of bounds read");
	if(tmp_8.valid) {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_170_24_memrd_24_106_24__5c_convert3__DATA = memory_p_convert3[tmp_8.index];
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_170_24_memrd_24_106_24__5c_convert3__DATA = value<36> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:169.19-169.27
	// memory \convert2 read port 0
	auto tmp_9 = memory_index(p_fixeda.curr.slice<23,16>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_9.valid && "out of bounds read");
	if(tmp_9.valid) {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_169_24_memrd_24_105_24__5c_convert2__DATA = memory_p_convert2[tmp_9.index];
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_169_24_memrd_24_105_24__5c_convert2__DATA = value<36> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:168.19-168.27
	// memory \convert1 read port 0
	auto tmp_10 = memory_index(p_fixeda.curr.slice<15,8>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_10.valid && "out of bounds read");
	if(tmp_10.valid) {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_168_24_memrd_24_104_24__5c_convert1__DATA = memory_p_convert1[tmp_10.index];
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_168_24_memrd_24_104_24__5c_convert1__DATA = value<36> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:235.22-235.29
	// memory \expbias read port 0
	auto tmp_11 = memory_index(p_z.curr.slice<25,22>().concat(p_z.curr.slice<15,11>()).val(), 0, 512);
	CXXRTL_ASSERT(tmp_11.valid && "out of bounds read");
	if(tmp_11.valid) {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_235_24_memrd_24_115_24__5c_expbias__DATA = memory_p_expbias[tmp_11.index];
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_235_24_memrd_24_115_24__5c_expbias__DATA = value<9> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:237.22-237.28
	// memory \exptab read port 0
	auto tmp_12 = memory_index(p_z.curr.slice<25,16>().val(), 0, 1024);
	CXXRTL_ASSERT(tmp_12.valid && "out of bounds read");
	if(tmp_12.valid) {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_237_24_memrd_24_116_24__5c_exptab__DATA = memory_p_exptab[tmp_12.index];
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_237_24_memrd_24_116_24__5c_exptab__DATA = value<53> {};
	}
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:179.28-185.6
	// cell \u_log_interp
	cell_p_u__log__interp.p_correction = p_lb1.curr;
	cell_p_u__log__interp.p_remn = p_lr1.curr;
	cell_p_u__log__interp.p_word__in = p_lg1.curr;
	cell_p_u__log__interp.p_clk = p_clk;
	if (cell_p_u__log__interp.eval(performer)) {
		p_log__value = cell_p_u__log__interp.p_value.curr;
	} else {
		converged = false;
		p_log__value = cell_p_u__log__interp.p_value.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:162.19-162.26
	// memory \logbias read port 0
	auto tmp_13 = memory_index(p_bdel.curr.slice<22,19>().concat(p_bdel.curr.slice<12,8>()).val(), 0, 512);
	CXXRTL_ASSERT(tmp_13.valid && "out of bounds read");
	if(tmp_13.valid) {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_162_24_memrd_24_102_24__5c_logbias__DATA = memory_p_logbias[tmp_13.index];
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_162_24_memrd_24_102_24__5c_logbias__DATA = value<9> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:159.19-159.25
	// memory \logtab read port 0
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:159.26-159.53
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:159$ternary$98
	auto tmp_14 = memory_index((p_b__bad ? value<10>{0u} : p_bdel.curr.slice<22,13>().val()), 0, 1024);
	CXXRTL_ASSERT(tmp_14.valid && "out of bounds read");
	if(tmp_14.valid) {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_159_24_memrd_24_97_24__5c_logtab__DATA = memory_p_logtab[tmp_14.index];
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_159_24_memrd_24_97_24__5c_logtab__DATA = value<53> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:160.19-160.27
	// memory \exponent read port 0
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:160.28-160.56
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:160$ternary$100
	auto tmp_15 = memory_index((p_b__bad ? value<8>{0x69u} : p_bdel.curr.slice<30,23>().val()), 0, 256);
	CXXRTL_ASSERT(tmp_15.valid && "out of bounds read");
	if(tmp_15.valid) {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_160_24_memrd_24_99_24__5c_exponent__DATA = memory_p_exponent[tmp_15.index];
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_160_24_memrd_24_99_24__5c_exponent__DATA = value<39> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:167.19-167.27
	// memory \convert0 read port 0
	auto tmp_16 = memory_index(p_fixeda.curr.slice<7,0>().val(), 0, 256);
	CXXRTL_ASSERT(tmp_16.valid && "out of bounds read");
	if(tmp_16.valid) {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_167_24_memrd_24_103_24__5c_convert0__DATA = memory_p_convert0[tmp_16.index];
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_167_24_memrd_24_103_24__5c_convert0__DATA = value<36> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:119.5-123.8
	// cell $procdff$4717
	if (posedge_p_clk) {
		p_minus.next = p_a.slice<31>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:119.5-123.8
	// cell $procdff$4716
	if (posedge_p_clk) {
		p_bdel.next = p_b;
	}
	// cells $procdff$4715 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:113$ternary$90 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:113$gt$81 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:114$ternary$89 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:114$ge$82 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:114$shl$84 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:114$sub$83 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:115$ternary$88 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:115$lt$85 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:115$shr$87 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:115$sub$86
	if (posedge_p_clk) {
		p_magnitude.next = (gt_uu<1>(p_ae, value<8>{0x85u}) ? value<32>{0x60000000u} : (ge_uu<1>(p_ae, value<8>{0x7eu}) ? shl_uu<32>(p_mant, sub_uu<8>(p_ae, value<8>{0x7eu})) : (lt_uu<1>(p_ae, value<8>{0x68u}) ? value<32>{0u} : shr_uu<32>(p_mant, sub_uu<8>(value<8>{0x7eu}, p_ae)))));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4714
	if (posedge_p_clk) {
		p_flags.next = p_flags.curr.slice<9,0>().concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_155_24_logic__or_24_93__Y).val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4713
	if (posedge_p_clk) {
		p_d3.next = p_c3.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4712
	if (posedge_p_clk) {
		p_d2.next = p_c2.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4711
	if (posedge_p_clk) {
		p_d1.next = p_c1.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4710
	if (posedge_p_clk) {
		p_d0.next = p_c0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4709
	if (posedge_p_clk) {
		p_c3.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_170_24_memrd_24_106_24__5c_convert3__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4708
	if (posedge_p_clk) {
		p_c2.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_169_24_memrd_24_105_24__5c_convert2__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4707
	if (posedge_p_clk) {
		p_c1.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_168_24_memrd_24_104_24__5c_convert1__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:296.5-304.8
	// cell $procdff$4651
	if (posedge_p_clk) {
		p_domain.next = p_flags.curr.slice<10>().val();
	}
	// cells $procdff$4652 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:290$shl$154 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:290$sub$153
	if (posedge_p_clk) {
		p_aligned.next = shl_uu<33>(p_total.curr, sub_uu<6>(value<6>{0x20u}, p_pos));
	}
	// cells $procdff$4653 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:298$sub$157 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:298$add$156
	if (posedge_p_clk) {
		p_bias0.next = sub_ss<10>(add_ss<10>(value<2>{0u}.concat(p_base2.curr).val(), value<4>{0u}.concat(p_pos).val()), value<10>{0x1fu});
	}
	// cells $procdff$4654 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:299$eq$158
	if (posedge_p_clk) {
		p_zero.next = logic_not<1>(p_total.curr);
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:296.5-304.8
	// cell $procdff$4655
	if (posedge_p_clk) {
		p_negative.next = p_neg2.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:296.5-304.8
	// cell $procdff$4656
	if (posedge_p_clk) {
		p_expov.next = p_ov.curr.slice<2>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:296.5-304.8
	// cell $procdff$4657
	if (posedge_p_clk) {
		p_expun.next = p_un.curr.slice<2>().val();
	}
	// cells $procdff$4658 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:279$ternary$143
	if (posedge_p_clk) {
		p_major.next = (p_rb ? p_lm1.curr : p_xm.curr);
	}
	// cells $procdff$4659 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:280$ternary$146 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:280$gt$144 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:280$shr$145 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:271$ternary$141
	if (posedge_p_clk) {
		p_minor.next = (gt_uu<1>(p_diff, value<8>{0x1fu}) ? value<32>{0u} : shr_uu<32>((p_rb ? p_xm.curr : p_lm1.curr), p_diff.slice<4,0>().val()));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:278.5-287.8
	// cell $procdff$4660
	if (posedge_p_clk) {
		p_plus.next = p_adds.curr;
	}
	// cells $procdff$4661 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:282$logic_and$149 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:282$logic_not$148
	if (posedge_p_clk) {
		p_neg.next = logic_and<1>(p_rb, logic_not<1>(p_adds.curr));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:278.5-287.8
	// cell $procdff$4662
	if (posedge_p_clk) {
		p_neg2.next = p_neg.curr;
	}
	// cells $procdff$4663 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:281$ternary$147
	if (posedge_p_clk) {
		p_base.next = (p_rb ? p_le1.curr : p_xe.curr);
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:278.5-287.8
	// cell $procdff$4664
	if (posedge_p_clk) {
		p_base2.next = p_base.curr;
	}
	// cells $procdff$4665 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:284$ternary$152 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:284$add$150 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:284$sub$151
	if (posedge_p_clk) {
		p_total.next = (p_plus.curr ? add_uu<33>(value<1>{0u}.concat(p_major.curr).val(), value<1>{0u}.concat(p_minor.curr).val()) : sub_uu<33>(value<1>{0u}.concat(p_major.curr).val(), value<1>{0u}.concat(p_minor.curr).val()));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:255.5-267.8
	// cell $procdff$4666
	if (posedge_p_clk) {
		p_ze__delay.next = p_ze1.curr;
	}
	// cells $procdff$4667 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:221$shl$113 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:221$sub$112
	if (posedge_p_clk) {
		p_lm0.next = shl_uu<39>(p_ln__stage.curr, sub_uu<6>(value<6>{0x26u}, p_pos__stage.curr)).slice<38,7>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:255.5-267.8
	// cell $procdff$4668
	if (posedge_p_clk) {
		p_lm1.next = p_lm0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:255.5-267.8
	// cell $procdff$4669
	if (posedge_p_clk) {
		p_le__delay.next = p_le0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:255.5-267.8
	// cell $procdff$4670
	if (posedge_p_clk) {
		p_le1.next = p_le__delay.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:255.5-267.8
	// cell $procdff$4671
	if (posedge_p_clk) {
		p_adds0.next = p_sign1.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:255.5-267.8
	// cell $procdff$4672
	if (posedge_p_clk) {
		p_adds.next = p_adds0.curr;
	}
	// cells $procdff$4673 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:260$ternary$125 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:260$lt$123 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:260$add$124
	if (posedge_p_clk) {
		p_xm.next = (lt_ss<1>(p_ze__delay.curr, value<10>{0x382u}) ? value<32>{0u} : add_uu<32>(value<32>{0x80000000u}, p_exp__value));
	}
	// cells $procdff$4674 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:261$ternary$130 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:261$lt$126 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:261$ternary$129 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:261$gt$127 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:261$add$128
	if (posedge_p_clk) {
		p_xe.next = (lt_ss<1>(p_ze__delay.curr, value<10>{0x382u}) ? value<8>{0u} : (gt_ss<1>(p_ze__delay.curr, value<10>{0x7fu}) ? value<8>{0xfeu} : add_uu<8>(p_ze__delay.curr.slice<7,0>().val(), value<8>{0x7fu})));
	}
	// cells $procdff$4675 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:265$gt$131
	if (posedge_p_clk) {
		p_ov.next = p_ov.curr.slice<1,0>().concat(gt_ss<1>(p_ze__delay.curr, value<10>{0x7fu})).val();
	}
	// cells $procdff$4676 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:266$lt$132
	if (posedge_p_clk) {
		p_un.next = p_un.curr.slice<1,0>().concat(lt_ss<1>(p_ze__delay.curr, value<10>{0x382u})).val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4677
	if (posedge_p_clk) {
		p_xb0.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_235_24_memrd_24_115_24__5c_expbias__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4678
	if (posedge_p_clk) {
		p_xb1.next = p_xb0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4679
	if (posedge_p_clk) {
		p_ex0.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_237_24_memrd_24_116_24__5c_exptab__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4680
	if (posedge_p_clk) {
		p_ex1.next = p_ex0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4681
	if (posedge_p_clk) {
		p_er0.next = p_z.curr.slice<15,3>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4682
	if (posedge_p_clk) {
		p_er1.next = p_er0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4683
	if (posedge_p_clk) {
		p_ze0.next = p_z.curr.slice<35,26>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4684
	if (posedge_p_clk) {
		p_ze1.next = p_ze0.curr;
	}
	// cells $procdff$4685 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:240$ternary$118 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:240$neg$117
	if (posedge_p_clk) {
		p_absln.next = (p_ln0.curr.slice<38>().val() ? neg_s<39>(p_ln0.curr) : p_ln0.curr);
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4686
	if (posedge_p_clk) {
		p_sign0.next = p_ln0.curr.slice<38>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4687
	if (posedge_p_clk) {
		p_sign1.next = p_sign0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4688
	if (posedge_p_clk) {
		p_ln__stage.next = p_absln.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:234.5-249.8
	// cell $procdff$4689
	if (posedge_p_clk) {
		p_pos__stage.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_192__Y.concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_195__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_198__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_201__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_204__Y).concat(i_procmux_24_4253__Y.slice<1>()).val();
	}
	// cells $procdff$4690 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:247$ternary$121 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:247$eq$119 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:247$add$120
	if (posedge_p_clk) {
		p_le0.next = (logic_not<1>(p_absln.curr) ? value<8>{0u} : add_uu<8>(value<8>{0x60u}, value<2>{0u}.concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_192__Y.concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_195__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_198__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_201__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_204__Y).concat(i_procmux_24_4253__Y.slice<1>())).val()));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:191.5-198.8
	// cell $procdff$4691
	if (posedge_p_clk) {
		p_z.next = p_z__delay.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:191.5-198.8
	// cell $procdff$4692
	if (posedge_p_clk) {
		p_logmant.next = p_log__value;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:191.5-198.8
	// cell $procdff$4693
	if (posedge_p_clk) {
		p_lexp__delay.next = p_eb1.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:191.5-198.8
	// cell $procdff$4694
	if (posedge_p_clk) {
		p_lexp.next = p_lexp__delay.curr;
	}
	// cells $procdff$4695 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:195$add$108
	if (posedge_p_clk) {
		p_ln0.next = add_ss<39>(p_lexp.curr, value<7>{0u}.concat(p_logmant.curr).val());
	}
	// cells $procdff$4696 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:196$add$111 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:196$add$110 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:196$add$109
	if (posedge_p_clk) {
		p_z__delay.next = add_uu<36>(add_uu<36>(p_d0.curr, p_d1.curr), add_uu<36>(p_d2.curr, p_d3.curr));
	}
	// cells $procdff$4697 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:158$ternary$96 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:158$neg$95
	if (posedge_p_clk) {
		p_fixeda.next = (p_minus.curr ? neg_u<32>(p_magnitude.curr) : p_magnitude.curr);
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4698
	if (posedge_p_clk) {
		p_lb0.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_162_24_memrd_24_102_24__5c_logbias__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4699
	if (posedge_p_clk) {
		p_lb1.next = p_lb0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4700
	if (posedge_p_clk) {
		p_lg0.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_159_24_memrd_24_97_24__5c_logtab__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4701
	if (posedge_p_clk) {
		p_lg1.next = p_lg0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4702
	if (posedge_p_clk) {
		p_eb0.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_160_24_memrd_24_99_24__5c_exponent__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4703
	if (posedge_p_clk) {
		p_eb1.next = p_eb0.curr;
	}
	// cells $procdff$4704 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:161$ternary$101
	if (posedge_p_clk) {
		p_lr0.next = (p_b__bad ? value<13>{0u} : p_bdel.curr.slice<12,0>().val());
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4705
	if (posedge_p_clk) {
		p_lr1.next = p_lr0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:157.5-176.8
	// cell $procdff$4706
	if (posedge_p_clk) {
		p_c0.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_167_24_memrd_24_103_24__5c_convert0__DATA;
	}
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:316$logic_or$177 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:316$logic_and$176 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:316$le$175 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:316$logic_not$174
	p_underflow.next = logic_or<1>(p_expun.curr, logic_and<1>(logic_not<1>(p_zero.curr), le_ss<1>(p_bias, value<10>{0u})));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:315$logic_or$173 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:315$gt$172
	p_overflow.next = logic_or<1>(p_expov.curr, gt_ss<1>(p_bias, value<10>{0xfeu}));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:312$ternary$171 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:312$logic_or$167 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:312$le$166 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:313$ternary$170 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:313$logic_or$169 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:313$gt$168 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:307$add$162
	p_result.next = (logic_or<1>(p_zero.curr, le_ss<1>(p_bias, value<10>{0u})) ? value<32>{0u} : (logic_or<1>(gt_ss<1>(p_bias, value<10>{0xfeu}), p_expov.curr) ? p_negative.curr.concat(value<31>{0x7f7fffffu}).val() : p_negative.curr.concat(p_bias.slice<7,0>()).concat(add_uu<24>(p_aligned.curr.slice<32,9>().val(), value<23>{0u}.concat(p_round__up).val()).slice<22,0>()).val()));
	return converged;
}

void p_champion__v2__eml__math::debug_eval() {
	value<64> i_procmux_24_4265__Y;
	value<64> i_procmux_24_4262__Y;
	value<64> i_procmux_24_4259__Y;
	value<64> i_procmux_24_4256__Y;
	value<64> i_procmux_24_4250__Y;
	value<64> i_procmux_24_4247__Y;
	value<64> i_procmux_24_4244__Y;
	value<64> i_procmux_24_4241__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.26-209.33
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_224__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289.24-289.31
	value<64> i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_222;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.26-208.33
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_221__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289.24-289.31
	value<64> i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_219;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.26-207.34
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_218__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289.24-289.31
	value<64> i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_216;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.26-206.35
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_215__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289.24-289.31
	value<64> i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_213;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.26-205.35
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_212__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.26-209.33
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_204__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218.28-218.35
	value<64> i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_202;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.26-208.33
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_201__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218.28-218.35
	value<64> i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_199;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.26-207.34
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_198__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218.28-218.35
	value<64> i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_196;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.26-206.35
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_195__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218.28-218.35
	value<64> i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_193;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.26-205.35
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_192__Y;
	// connection
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_212__Y = p_total.curr.slice<32>().val();
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.26-205.35
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205$reduce_or$192
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_192__Y = reduce_or<1>(value<25>{0u}.concat(p_absln.curr.slice<38,32>()).val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.41-205.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.37-205.65
	// cell $procmux$4250
	i_procmux_24_4250__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_212__Y ? value<63>{0u,0u}.concat(p_total.curr.slice<32>()).val() : value<31>{0u}.concat(p_total.curr).val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.41-205.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:205.37-205.65
	// cell $procmux$4265
	i_procmux_24_4265__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_192__Y ? value<57>{0u,0u}.concat(p_absln.curr.slice<38,32>()).val() : value<25>{0u}.concat(p_absln.curr).val());
	// connection
	i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_213 = i_procmux_24_4250__Y;
	// connection
	i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_193 = i_procmux_24_4265__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.26-206.35
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206$reduce_or$215
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_215__Y = reduce_or<1>(i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_213.slice<31,16>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.26-206.35
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206$reduce_or$195
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_195__Y = reduce_or<1>(i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_193.slice<31,16>().val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.41-206.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.37-206.65
	// cell $procmux$4247
	i_procmux_24_4247__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_215__Y ? value<16>{0u}.concat(i_procmux_24_4250__Y.slice<63,16>()).val() : i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_213);
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.41-206.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:206.37-206.65
	// cell $procmux$4262
	i_procmux_24_4262__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_195__Y ? value<16>{0u}.concat(i_procmux_24_4265__Y.slice<63,16>()).val() : i_1_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_193);
	// connection
	i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_216 = i_procmux_24_4247__Y;
	// connection
	i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_196 = i_procmux_24_4262__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.26-207.34
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207$reduce_or$218
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_218__Y = reduce_or<1>(i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_216.slice<15,8>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.26-207.34
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207$reduce_or$198
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_198__Y = reduce_or<1>(i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_196.slice<15,8>().val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.41-207.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.37-207.64
	// cell $procmux$4244
	i_procmux_24_4244__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_218__Y ? value<8>{0u}.concat(i_procmux_24_4247__Y.slice<63,8>()).val() : i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_216);
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.41-207.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:207.37-207.64
	// cell $procmux$4259
	i_procmux_24_4259__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_198__Y ? value<8>{0u}.concat(i_procmux_24_4262__Y.slice<63,8>()).val() : i_2_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_196);
	// connection
	i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_219 = i_procmux_24_4244__Y;
	// connection
	i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_199 = i_procmux_24_4259__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.26-208.33
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208$reduce_or$221
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_221__Y = reduce_or<1>(i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_219.slice<7,4>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.26-208.33
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208$reduce_or$201
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_201__Y = reduce_or<1>(i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_199.slice<7,4>().val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.41-208.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.37-208.64
	// cell $procmux$4241
	i_procmux_24_4241__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_221__Y ? value<4>{0u}.concat(i_procmux_24_4244__Y.slice<63,4>()).val() : i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_219);
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.41-208.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:208.37-208.64
	// cell $procmux$4256
	i_procmux_24_4256__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_201__Y ? value<4>{0u}.concat(i_procmux_24_4259__Y.slice<63,4>()).val() : i_3_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_199);
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:306$logic_and$161 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:306$logic_or$160 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:306$reduce_or$159
	p_round__up = logic_and<1>(p_aligned.curr.slice<8>().val(), logic_or<1>(reduce_or<1>(p_aligned.curr.slice<7,0>().val()), p_aligned.curr.slice<9>().val()));
	// connection
	i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_222 = i_procmux_24_4241__Y;
	// connection
	i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_202 = i_procmux_24_4256__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.26-209.33
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209$reduce_or$224
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_224__Y = reduce_or<1>(i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_222.slice<3,2>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.26-209.33
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209$reduce_or$204
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_204__Y = reduce_or<1>(i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_202.slice<3,2>().val());
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:308$logic_and$164 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:308$reduce_and$163
	p_carry = logic_and<1>(reduce_and<1>(p_aligned.curr.slice<32,9>().val()), p_round__up);
	// connection
	p_ae = p_a.slice<30,23>().val();
	// connection
	p_mant = value<9>{0x1u}.concat(p_a.slice<22,0>()).val();
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269$logic_or$137 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269$logic_and$136 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269$gt$135 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269$eq$134 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269$gt$133
	p_rb = logic_or<1>(gt_uu<1>(p_le1.curr, p_xe.curr), logic_and<1>(eq_uu<1>(p_le1.curr, p_xe.curr), gt_uu<1>(p_lm1.curr, p_xm.curr)));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:309$add$165 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:308$logic_and$164 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:308$reduce_and$163
	p_bias = add_ss<10>(p_bias0.curr, value<9>{0u}.concat(p_carry).val());
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.41-209.51|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:209.37-209.64
	// cell $procmux$4238
	p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_78_2e__24_result = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_212__Y.concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_215__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_218__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_221__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_224__Y).concat((i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_224__Y ? value<2>{0u}.concat(i_procmux_24_4241__Y.slice<63,2>()).val() : i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u_5b_63_3a_0_5d__24_222).slice<1>()).val();
	// connection
	p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_77_2e__24_result = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_205_24_reduce__or_24_192__Y.concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_206_24_reduce__or_24_195__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_207_24_reduce__or_24_198__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_208_24_reduce__or_24_201__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_204__Y).concat((i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_209_24_reduce__or_24_204__Y ? value<2>{0u}.concat(i_procmux_24_4256__Y.slice<63,2>()).val() : i_4_5c_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u_5b_63_3a_0_5d__24_202).slice<1>()).val();
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:270$ternary$140 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:270$sub$138 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:270$sub$139
	p_diff = (p_rb ? sub_uu<8>(p_le1.curr, p_xe.curr) : sub_uu<8>(p_xe.curr, p_le1.curr));
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:271.27-271.40
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:271$ternary$141
	p_smaller = (p_rb ? p_xm.curr : p_lm1.curr);
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:226.28-232.6
	// cell \u_exp_interp
	// connection
	p_b__bad = logic_or<1>(p_bdel.curr.slice<31>().val(), logic_not<1>(p_bdel.curr.slice<30,23>().val()));
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:307.34-307.67
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:307$add$162
	p_frac = add_uu<24>(p_aligned.curr.slice<32,9>().val(), value<23>{0u}.concat(p_round__up).val());
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:179.28-185.6
	// cell \u_log_interp
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:290$shl$154 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:290$sub$153
	p_norm = shl_uu<33>(p_total.curr, sub_uu<6>(value<6>{0x20u}, p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_78_2e__24_result));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:221$shl$113 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:221$sub$112
	p_normalized = shl_uu<39>(p_ln__stage.curr, sub_uu<6>(value<6>{0x26u}, p_pos__stage.curr));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:113$ternary$90 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:113$gt$81 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:114$ternary$89 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:114$ge$82 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:114$shl$84 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:114$sub$83 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:115$ternary$88 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:115$lt$85 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:115$shr$87 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:115$sub$86
	p_mag = (gt_uu<1>(p_ae, value<8>{0x85u}) ? value<32>{0x60000000u} : (ge_uu<1>(p_ae, value<8>{0x7eu}) ? shl_uu<32>(p_mant, sub_uu<8>(p_ae, value<8>{0x7eu})) : (lt_uu<1>(p_ae, value<8>{0x68u}) ? value<32>{0u} : shr_uu<32>(p_mant, sub_uu<8>(value<8>{0x7eu}, p_ae)))));
}

CXXRTL_EXTREMELY_COLD
void p_champion__v2__eml__math::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "champion_v2_eml_math", metadata_map({
			{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:101.1-317.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		static const value<64> const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u = value<64>{0u,0u};
		items->add(path, "leading$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289$80.u", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:202.22-202.23\000", const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_u);
		static const value<39> const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_v = value<39>{0u,0u};
		items->add(path, "leading$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289$80.v", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:201.22-201.23\000", const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e_v);
		static const value<6> const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e__24_result = value<6>{0u};
		items->add(path, "leading$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289$80.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:200.27-200.27\000", const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_80_2e__24_result);
		static const value<64> const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u = value<64>{0u,0u};
		items->add(path, "leading$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218$79.u", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:202.22-202.23\000", const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_u);
		static const value<39> const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_v = value<39>{0u,0u};
		items->add(path, "leading$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218$79.v", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:201.22-201.23\000", const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e_v);
		static const value<6> const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e__24_result = value<6>{0u};
		items->add(path, "leading$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218$79.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:200.27-200.27\000", const_p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_79_2e__24_result);
		items->add(path, "leading$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289$78.$result", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:200.27-200.27\000", debug_eval_outline, p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_78_2e__24_result);
		items->add(path, "leading$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218$77.$result", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:200.27-200.27\000", debug_eval_outline, p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_77_2e__24_result);
		items->add(path, "bias", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:309.23-309.27\000", debug_eval_outline, p_bias);
		items->add(path, "carry", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:308.23-308.28\000", debug_eval_outline, p_carry);
		items->add(path, "frac", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:307.23-307.27\000", debug_eval_outline, p_frac);
		items->add(path, "round_up", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:306.23-306.31\000", debug_eval_outline, p_round__up);
		items->add(path, "expun", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:294.45-294.50\000", p_expun, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "expov", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:294.38-294.43\000", p_expov, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "negative", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:294.28-294.36\000", p_negative, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "zero", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:294.22-294.26\000", p_zero, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "bias0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:293.22-293.27\000", p_bias0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "aligned", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:292.22-292.29\000", p_aligned, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "norm", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:290.17-290.21\000", debug_eval_outline, p_norm);
		items->add(path, "pos", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:289.17-289.20\000", debug_eval_outline, p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_289_24_78_2e__24_result);
		items->add(path, "total", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:276.16-276.21\000", p_total, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "base2", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:275.22-275.27\000", p_base2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "base", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:275.16-275.20\000", p_base, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "neg2", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:274.27-274.31\000", p_neg2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "neg", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:274.22-274.25\000", p_neg, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "plus", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:274.16-274.20\000", p_plus, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "minor", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:273.23-273.28\000", p_minor, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "major", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:273.16-273.21\000", p_major, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "smaller", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:271.17-271.24\000", debug_eval_outline, p_smaller);
		items->add(path, "diff", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:270.17-270.21\000", debug_eval_outline, p_diff);
		items->add(path, "rb", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:269.17-269.19\000", debug_eval_outline, p_rb);
		items->add(path, "un", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:253.20-253.22\000", p_un, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ov", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:253.16-253.18\000", p_ov, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "xe", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:252.16-252.18\000", p_xe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "xm", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:251.16-251.18\000", p_xm, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "adds", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:224.30-224.34\000", p_adds, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "adds0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:224.23-224.28\000", p_adds0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "le1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:223.38-223.41\000", p_le1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "le_delay", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:223.28-223.36\000", p_le__delay, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "le0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:223.23-223.26\000", p_le0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lm1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:222.28-222.31\000", p_lm1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lm0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:222.23-222.26\000", p_lm0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "normalized", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:221.23-221.33\000", debug_eval_outline, p_normalized);
		items->add(path, "pos_stage", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:220.23-220.32\000", p_pos__stage, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln_stage", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:219.23-219.31\000", p_ln__stage, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lp", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:218.23-218.25\000", debug_eval_outline, p_leading_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_218_24_77_2e__24_result);
		items->add(path, "sign1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:217.30-217.35\000", p_sign1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "sign0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:217.23-217.28\000", p_sign0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "absln", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:216.23-216.28\000", p_absln, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ze_delay", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:215.33-215.41\000", p_ze__delay, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ze1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:215.28-215.31\000", p_ze1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ze0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:215.23-215.26\000", p_ze0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "er1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:214.28-214.31\000", p_er1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "er0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:214.23-214.26\000", p_er0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "z", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:189.32-189.33\000", p_z, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "z_delay", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:189.23-189.30\000", p_z__delay, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ln0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:188.41-188.44\000", p_ln0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lexp", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:188.35-188.39\000", p_lexp, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lexp_delay", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:188.23-188.33\000", p_lexp__delay, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "logmant", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:187.23-187.30\000", p_logmant, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "exp_value", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:178.28-178.37\000", debug_eval_outline, p_exp__value);
		items->add(path, "log_value", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:178.17-178.26\000", debug_eval_outline, p_log__value);
		items->add(path, "b_bad", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:155.10-155.15\000", debug_eval_outline, p_b__bad);
		items->add(path, "flags", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:153.23-153.28\000", p_flags, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "d3", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.51-152.53\000", p_d3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "d2", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.47-152.49\000", p_d2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "d1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.43-152.45\000", p_d1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "d0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.39-152.41\000", p_d0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c3", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.35-152.37\000", p_c3, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c2", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.31-152.33\000", p_c2, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.27-152.29\000", p_c1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "c0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:152.23-152.25\000", p_c0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lr1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:151.28-151.31\000", p_lr1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lr0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:151.23-151.26\000", p_lr0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "eb1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:150.28-150.31\000", p_eb1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "eb0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:150.23-150.26\000", p_eb0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ex1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:149.38-149.41\000", p_ex1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ex0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:149.33-149.36\000", p_ex0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lg1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:149.28-149.31\000", p_lg1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lg0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:149.23-149.26\000", p_lg0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "xb1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:135.38-135.41\000", p_xb1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "xb0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:135.33-135.36\000", p_xb0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lb1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:135.28-135.31\000", p_lb1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lb0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:135.23-135.26\000", p_lb0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "fixeda", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:125.23-125.29\000", p_fixeda, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "minus", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:118.16-118.21\000", p_minus, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "bdel", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:117.27-117.31\000", p_bdel, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "magnitude", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:117.16-117.25\000", p_magnitude, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "mag", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:113.17-113.20\000", debug_eval_outline, p_mag);
		items->add(path, "mant", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:112.17-112.21\000", debug_eval_outline, p_mant);
		items->add(path, "ae", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:111.17-111.19\000", debug_eval_outline, p_ae);
		items->add(path, "underflow", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:108.24-108.33\000", p_underflow, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "overflow", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:107.24-107.32\000", p_overflow, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "domain", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:106.24-106.30\000", p_domain, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "result", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:105.24-105.30\000", p_result, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "b", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:104.24-104.25\000", p_b, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "a", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:103.24-103.25\000", p_a, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:102.24-102.27\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "expbias", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:134.23-134.30\000", memory_p_expbias, 0);
		items->add(path, "logbias", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:133.23-133.30\000", memory_p_logbias, 0);
		items->add(path, "exptab", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:132.23-132.29\000", memory_p_exptab, 0);
		items->add(path, "logtab", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:131.23-131.29\000", memory_p_logtab, 0);
		items->add(path, "exponent", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:130.23-130.31\000", memory_p_exponent, 0);
		items->add(path, "convert3", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:129.23-129.31\000", memory_p_convert3, 0);
		items->add(path, "convert2", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:128.23-128.31\000", memory_p_convert2, 0);
		items->add(path, "convert1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:127.23-127.31\000", memory_p_convert1, 0);
		items->add(path, "convert0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:126.23-126.31\000", memory_p_convert0, 0);
	}
	cell_p_u__exp__interp.debug_info(items, scopes, path + "u_exp_interp ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:226.28-232.6" },
	}));
	cell_p_u__log__interp.debug_info(items, scopes, path + "u_log_interp ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:179.28-185.6" },
	}));
}

// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:66.1-82.10
struct p_replay__fifo__bram__512x64 : public module {
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:78.13-78.32
	wire<64> i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:78.13-78.32
	wire<64> i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:78.13-78.32
	wire<9> i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:72.24-72.29
	/*output*/ wire<64> p_rdata;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:71.24-71.29
	/*input*/ value<9> p_raddr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:70.24-70.29
	/*input*/ value<64> p_wdata;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:69.24-69.29
	/*input*/ value<9> p_waddr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:68.24-68.26
	/*input*/ value<1> p_we;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:67.24-67.27
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \ram_style: block
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:75.42-75.45
	memory<64> memory_p_mem { 512u };

	p_replay__fifo__bram__512x64(interior) {}
	p_replay__fifo__bram__512x64() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__DATA.commit(observer)) changed = true;
		if (i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__ADDR.commit(observer)) changed = true;
		if (p_rdata.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		if (memory_p_mem.commit(observer)) changed = true;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_replay__fifo__bram__512x64

void p_replay__fifo__bram__512x64::reset() {
}

bool p_replay__fifo__bram__512x64::eval(performer *performer) {
	bool converged = true;
	bool posedge_p_clk = this->posedge_p_clk();
	value<9> i_procmux_24_3433__Y;
	value<64> i_procmux_24_3430__Y;
	value<64> i_procmux_24_3427__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:80.18-80.21
	value<64> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_80_24_memrd_24_1432_24__5c_mem__DATA;
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:77.13-77.15|hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:77.9-79.12
	// cell $procmux$3433
	i_procmux_24_3433__Y = (p_we ? p_waddr : value<9>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:77.13-77.15|hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:77.9-79.12
	// cell $procmux$3430
	i_procmux_24_3430__Y = (p_we ? p_wdata : value<64>{0u,0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:77.13-77.15|hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:77.9-79.12
	// cell $procmux$3427
	i_procmux_24_3427__Y = (p_we ? value<64>{0xffffffffu,0xffffffffu} : value<64>{0u,0u});
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:80.18-80.21
	// memory \mem read port 0
	auto tmp_17 = memory_index(p_raddr, 0, 512);
	CXXRTL_ASSERT(tmp_17.valid && "out of bounds read");
	if(tmp_17.valid) {
		value<64> tmp_18 = memory_p_mem[tmp_17.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_80_24_memrd_24_1432_24__5c_mem__DATA = tmp_18;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_80_24_memrd_24_1432_24__5c_mem__DATA = value<64> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:78.13-78.32
	// memory \mem write port 0
	if (posedge_p_clk) {
		auto tmp_19 = memory_index(i_procmux_24_3433__Y, 0, 512);
		CXXRTL_ASSERT(tmp_19.valid && "out of bounds write");
		if (tmp_19.valid) {
			memory_p_mem.update(tmp_19.index, i_procmux_24_3430__Y, i_procmux_24_3427__Y, 0);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:76.5-81.8
	// cell $procdff$4448
	if (posedge_p_clk) {
		p_rdata.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_80_24_memrd_24_1432_24__5c_mem__DATA;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:76.5-81.8
	// cell $procdff$4449
	if (posedge_p_clk) {
		i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__ADDR.next = i_procmux_24_3433__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:76.5-81.8
	// cell $procdff$4450
	if (posedge_p_clk) {
		i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__DATA.next = i_procmux_24_3430__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:76.5-81.8
	// cell $procdff$4451
	if (posedge_p_clk) {
		i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__EN.next = i_procmux_24_3427__Y;
	}
	return converged;
}

void p_replay__fifo__bram__512x64::debug_eval() {
}

CXXRTL_EXTREMELY_COLD
void p_replay__fifo__bram__512x64::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "replay_fifo_bram_512x64", metadata_map({
			{ "src", "hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:66.1-82.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		items->add(path, "memwr$\\mem$hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:78$1424_EN", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:78.13-78.32\000", i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\mem$hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:78$1424_DATA", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:78.13-78.32\000", i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\mem$hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:78$1424_ADDR", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:78.13-78.32\000", i_memwr_24__5c_mem_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_78_24_1424__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "rdata", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:72.24-72.29\000", p_rdata, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "raddr", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:71.24-71.29\000", p_raddr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "wdata", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:70.24-70.29\000", p_wdata, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "waddr", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:69.24-69.29\000", p_waddr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "we", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:68.24-68.26\000", p_we, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:67.24-67.27\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "mem", "ram_style\000sblock\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:75.42-75.45\000", memory_p_mem, 0);
	}
}

// \dynports: 1
// \hdlname: champion_cluster_slr
// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:319.1-660.10
struct i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr : public module {
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580.25-580.31
	wire<16> i_lookahead_5c_lanes_5b_1_5d__2e_f__seen_24_2258;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580.25-580.31
	wire<16> i_lookahead_5c_lanes_5b_0_5d__2e_f__seen_24_2114;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82
	wire<4> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57
	wire<4> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63
	wire<4> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1975__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1974__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1973__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1972__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1971__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1970__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1969__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1968__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1967__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1966__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1965__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1964__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1963__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1962__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1961__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1960__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1959__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1958__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1957__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1956__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1955__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1954__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1953__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1952__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1951__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1950__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1949__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1948__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1947__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1946__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1945__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1944__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82
	wire<4> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57
	wire<4> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63
	wire<4> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1940__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1939__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1938__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1937__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1936__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1935__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1934__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1933__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1932__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1931__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1930__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1929__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1928__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1927__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1926__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1925__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1924__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1923__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1922__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1921__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1920__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1919__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1918__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1917__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1916__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1915__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1914__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1913__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1912__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1911__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	wire<15> i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1910__EN;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	wire<3> i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1909__EN;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:602.26-602.33
	wire<32> i_mem2reg__rd_24__5c_readout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_602_24_1905__DATA;
	// \single_bit_vector: 1
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:602.26-602.33
	wire<1> i_mem2reg__rd_24__5c_readout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_602_24_1905__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_16_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_15_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_14_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_13_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_12_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_11_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_10_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_9_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_8_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_7_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_6_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_5_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_4_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_3_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_2_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23
	wire<15> p_pc__pipe_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_16_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_15_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_14_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_13_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_12_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_11_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_10_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_9_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_8_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_7_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_6_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_5_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_4_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_3_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_2_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23
	wire<5> p_dst__ctx_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_16_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_15_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_14_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_13_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_12_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_11_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_10_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_9_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_8_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_7_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_6_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_5_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_4_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_3_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_2_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24
	wire<12> p_dst__addr_5b_0_5d_;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580.25-580.55
	wire<4> i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_580_24_1900;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:569.21-569.26
	wire<32> p_lanes_5b_1_5d__2e_c__idx;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:566.24-566.30
	wire<16> p_lanes_5b_1_5d__2e_f__seen;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:542.27-542.28
	wire<32> p_lanes_5b_1_5d__2e_b;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:542.24-542.25
	wire<32> p_lanes_5b_1_5d__2e_a;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.36-529.38
	wire<32> p_lanes_5b_1_5d__2e_b1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.32-529.34
	wire<32> p_lanes_5b_1_5d__2e_b0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.28-529.30
	wire<32> p_lanes_5b_1_5d__2e_a1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.24-529.26
	wire<32> p_lanes_5b_1_5d__2e_a0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:528.32-528.39
	wire<1> p_lanes_5b_1_5d__2e_parity1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:528.24-528.30
	wire<1> p_lanes_5b_1_5d__2e_parity;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:509.25-509.31
	wire<3> p_lanes_5b_1_5d__2e_status;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:507.25-507.27
	wire<32> p_lanes_5b_1_5d__2e_wb;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580.25-580.55
	wire<4> i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_580_24_1893;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:569.21-569.26
	wire<32> p_lanes_5b_0_5d__2e_c__idx;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:566.24-566.30
	wire<16> p_lanes_5b_0_5d__2e_f__seen;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:542.27-542.28
	wire<32> p_lanes_5b_0_5d__2e_b;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:542.24-542.25
	wire<32> p_lanes_5b_0_5d__2e_a;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.36-529.38
	wire<32> p_lanes_5b_0_5d__2e_b1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.32-529.34
	wire<32> p_lanes_5b_0_5d__2e_b0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.28-529.30
	wire<32> p_lanes_5b_0_5d__2e_a1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.24-529.26
	wire<32> p_lanes_5b_0_5d__2e_a0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:528.32-528.39
	wire<1> p_lanes_5b_0_5d__2e_parity1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:528.24-528.30
	wire<1> p_lanes_5b_0_5d__2e_parity;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:509.25-509.31
	wire<3> p_lanes_5b_0_5d__2e_status;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:507.25-507.27
	wire<32> p_lanes_5b_0_5d__2e_wb;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:379.21-379.26
	wire<12> p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_s__ext;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:378.21-378.28
	wire<5> p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_ctx__idx;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:377.21-377.29
	wire<9> p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_slot__idx;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35
	wire<12> p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e__24_result;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:612.15-612.24
	wire<8> p_scan__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:611.15-611.23
	wire<4> p_scan__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:599.16-599.25
	wire<32> p_hostout__r;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:417.13-417.14
	wire<32> p_i;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:402.9-402.20
	wire<1> p_core__busy__d;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:394.24-394.36
	wire<17> p_dest__ok__pipe;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:393.24-393.35
	wire<17> p_active__pipe;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:392.24-392.29
	wire<17> p_valid;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:391.35-391.37
	wire<1> p_en;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:391.30-391.33
	wire<1> p_en0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:391.25-391.28
	wire<1> p_enf;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:391.16-391.23
	wire<1> p_running;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:390.16-390.18
	wire<27> p_op;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:389.27-389.36
	wire<3> p_bank__sel0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:389.16-389.25
	wire<3> p_bank__self;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:388.26-388.29
	wire<15> p_pc1;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:388.21-388.24
	wire<15> p_pc0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:388.16-388.19
	wire<15> p_pcf;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:387.35-387.38
	wire<5> p_ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:387.29-387.33
	wire<5> p_ctx0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:387.23-387.27
	wire<5> p_ctxf;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:387.16-387.21
	wire<5> p_phase;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:386.20-386.30
	wire<15> p_run__length;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:386.16-386.18
	wire<15> p_pc;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:351.24-351.36
	/*output*/ wire<15> p_rep__first__pc;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:350.24-350.33
	/*output*/ wire<3> p_rep__flags;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:349.24-349.32
	/*output*/ wire<8> p_rep__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:348.24-348.31
	/*output*/ wire<4> p_rep__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:347.24-347.33
	/*output*/ wire<1> p_rep__valid;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:346.24-346.34
	/*output*/ wire<1> p_drain__done;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:345.24-345.34
	/*output*/ wire<1> p_drain__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:344.24-344.35
	/*input*/ value<1> p_drain__start;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:342.24-342.30
	/*output*/ wire<3> p_sticky;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:341.24-341.36
	/*output*/ wire<1> p_compute__done;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:340.24-340.28
	/*output*/ wire<1> p_busy;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:338.24-338.31
	/*output*/ wire<32> p_hostout;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:337.24-337.32
	/*input*/ value<32> p_hostdata;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:336.24-336.32
	/*input*/ value<13> p_hostaddr;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:335.24-335.28
	/*input*/ value<8> p_lane;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:334.24-334.28
	/*input*/ value<1> p_load;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:332.24-332.27
	/*input*/ value<27> p_ins;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:331.24-331.26
	/*input*/ value<15> p_ia;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:330.24-330.26
	/*input*/ value<1> p_iw;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:328.24-328.30
	/*input*/ value<15> p_length;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:327.24-327.29
	/*input*/ value<1> p_start;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:325.24-325.29
	/*input*/ value<1> p_reset;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:324.24-324.27
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:505.25-505.27
	/*outline*/ value<32> p_lanes_5b_1_5d__2e_qb_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:505.25-505.27
	/*outline*/ value<32> p_lanes_5b_1_5d__2e_qb_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:504.25-504.27
	/*outline*/ value<32> p_lanes_5b_1_5d__2e_qa_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:504.25-504.27
	/*outline*/ value<32> p_lanes_5b_1_5d__2e_qa_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:505.25-505.27
	/*outline*/ value<32> p_lanes_5b_0_5d__2e_qb_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:505.25-505.27
	/*outline*/ value<32> p_lanes_5b_0_5d__2e_qb_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:504.25-504.27
	/*outline*/ value<32> p_lanes_5b_0_5d__2e_qa_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:504.25-504.27
	/*outline*/ value<32> p_lanes_5b_0_5d__2e_qa_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:499.22-499.35
	/*outline*/ value<240> p_lane__fault__pc_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:499.22-499.35
	/*outline*/ value<240> p_lane__fault__pc_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:498.22-498.38
	/*outline*/ value<48> p_lane__fault__flags_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:498.22-498.38
	/*outline*/ value<48> p_lane__fault__flags_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:491.17-491.24
	/*outline*/ value<32> p_readout_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:491.17-491.24
	/*outline*/ value<32> p_readout_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:361.17-361.23
	/*outline*/ value<27> p_prog__q_5b_4_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:361.17-361.23
	/*outline*/ value<27> p_prog__q_5b_3_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:361.17-361.23
	/*outline*/ value<27> p_prog__q_5b_2_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:361.17-361.23
	/*outline*/ value<27> p_prog__q_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:361.17-361.23
	/*outline*/ value<27> p_prog__q_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513.25-513.27
	/*outline*/ value<32> p_lanes_5b_1_5d__2e_wd;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:512.25-512.34
	/*outline*/ value<1> p_lanes_5b_1_5d__2e_writegate;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511.25-511.37
	/*outline*/ value<1> p_lanes_5b_1_5d__2e_host__load__ok;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:508.25-508.33
	/*outline*/ value<3> p_lanes_5b_1_5d__2e_rawflags;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:506.25-506.26
	/*outline*/ value<32> p_lanes_5b_1_5d__2e_y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513.25-513.27
	/*outline*/ value<32> p_lanes_5b_0_5d__2e_wd;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:512.25-512.34
	/*outline*/ value<1> p_lanes_5b_0_5d__2e_writegate;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511.25-511.37
	/*outline*/ value<1> p_lanes_5b_0_5d__2e_host__load__ok;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:508.25-508.33
	/*outline*/ value<3> p_lanes_5b_0_5d__2e_rawflags;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:506.25-506.26
	/*outline*/ value<32> p_lanes_5b_0_5d__2e_y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35
	/*outline*/ value<12> p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1886_2e__24_result;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35
	/*outline*/ value<12> p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1885_2e__24_result;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35
	/*outline*/ value<12> p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1884_2e__24_result;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:616.17-616.23
	/*outline*/ value<15> p_cur__pc;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:615.17-615.26
	/*outline*/ value<3> p_cur__flags;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:614.17-614.25
	/*outline*/ value<1> p_cur__seen;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:489.17-489.29
	/*outline*/ value<1> p_write__parity;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:488.17-488.32
	/*outline*/ value<12> p_write__bank__addr;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:485.17-485.28
	/*outline*/ value<1> p_left__parity;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:484.17-484.31
	/*outline*/ value<12> p_left__bank__addr;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:415.17-415.27
	/*outline*/ value<27> p_fetched__op;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:413.24-413.38
	/*outline*/ value<2> p_any__fault__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:412.41-412.50
	/*outline*/ value<2> p_underflow;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:412.31-412.39
	/*outline*/ value<2> p_overflow;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:412.24-412.29
	/*outline*/ value<2> p_gate0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:409.17-409.30
	/*outline*/ value<4> p_completed__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:406.17-406.26
	/*outline*/ value<1> p_commit__we;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:405.17-405.23
	/*outline*/ value<1> p_commit;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:399.10-399.19
	/*outline*/ value<1> p_core__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:568.24-568.28
	memory<15> memory_p_lanes_5b_1_5d__2e_f__pc { 16u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:567.24-567.31
	memory<3> memory_p_lanes_5b_1_5d__2e_f__flags { 16u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:568.24-568.28
	memory<15> memory_p_lanes_5b_0_5d__2e_f__pc { 16u };
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:567.24-567.31
	memory<3> memory_p_lanes_5b_0_5d__2e_f__flags { 16u };

	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:548.34-556.14
	p_champion__v2__eml__math cell_p_lanes_5b_1_5d__2e_math {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	p_champion__v2__slotbank__ultra cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	p_champion__v2__slotbank__ultra cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:548.34-556.14
	p_champion__v2__eml__math cell_p_lanes_5b_0_5d__2e_math {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	p_champion__v2__slotbank__ultra cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	p_champion__v2__slotbank__ultra cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	p_champion__v2__progbank__ultra cell_p_prog__banks_5b_4_5d__2e_u__pbank {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	p_champion__v2__progbank__ultra cell_p_prog__banks_5b_3_5d__2e_u__pbank {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	p_champion__v2__progbank__ultra cell_p_prog__banks_5b_2_5d__2e_u__pbank {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	p_champion__v2__progbank__ultra cell_p_prog__banks_5b_1_5d__2e_u__pbank {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	p_champion__v2__progbank__ultra cell_p_prog__banks_5b_0_5d__2e_u__pbank {interior()};

	i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr(interior) {}
	i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (i_lookahead_5c_lanes_5b_1_5d__2e_f__seen_24_2258.commit(observer)) changed = true;
		if (i_lookahead_5c_lanes_5b_0_5d__2e_f__seen_24_2114.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__DATA.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__ADDR.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__DATA.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__ADDR.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__DATA.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__ADDR.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1975__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1974__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1973__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1972__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1971__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1970__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1969__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1968__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1967__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1966__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1965__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1964__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1963__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1962__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1961__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1960__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1959__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1958__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1957__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1956__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1955__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1954__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1953__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1952__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1951__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1950__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1949__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1948__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1947__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1946__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1945__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1944__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__DATA.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__ADDR.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__DATA.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__ADDR.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__DATA.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__ADDR.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1940__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1939__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1938__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1937__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1936__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1935__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1934__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1933__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1932__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1931__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1930__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1929__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1928__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1927__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1926__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1925__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1924__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1923__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1922__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1921__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1920__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1919__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1918__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1917__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1916__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1915__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1914__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1913__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1912__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1911__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1910__EN.commit(observer)) changed = true;
		if (i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1909__EN.commit(observer)) changed = true;
		if (i_mem2reg__rd_24__5c_readout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_602_24_1905__DATA.commit(observer)) changed = true;
		if (i_mem2reg__rd_24__5c_readout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_602_24_1905__ADDR.commit(observer)) changed = true;
		if (p_pc__pipe_5b_16_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_15_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_14_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_13_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_12_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_11_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_10_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_9_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_8_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_7_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_6_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_5_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_4_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_3_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_2_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_1_5d_.commit(observer)) changed = true;
		if (p_pc__pipe_5b_0_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_16_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_15_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_14_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_13_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_12_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_11_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_10_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_9_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_8_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_7_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_6_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_5_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_4_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_3_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_2_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_1_5d_.commit(observer)) changed = true;
		if (p_dst__ctx_5b_0_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_16_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_15_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_14_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_13_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_12_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_11_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_10_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_9_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_8_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_7_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_6_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_5_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_4_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_3_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_2_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_1_5d_.commit(observer)) changed = true;
		if (p_dst__addr_5b_0_5d_.commit(observer)) changed = true;
		if (i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_580_24_1900.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_c__idx.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_f__seen.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_b.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_a.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_b1.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_b0.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_a1.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_a0.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_parity1.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_parity.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_status.commit(observer)) changed = true;
		if (p_lanes_5b_1_5d__2e_wb.commit(observer)) changed = true;
		if (i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_580_24_1893.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_c__idx.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_f__seen.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_b.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_a.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_b1.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_b0.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_a1.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_a0.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_parity1.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_parity.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_status.commit(observer)) changed = true;
		if (p_lanes_5b_0_5d__2e_wb.commit(observer)) changed = true;
		if (p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_s__ext.commit(observer)) changed = true;
		if (p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_ctx__idx.commit(observer)) changed = true;
		if (p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_slot__idx.commit(observer)) changed = true;
		if (p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e__24_result.commit(observer)) changed = true;
		if (p_scan__lane.commit(observer)) changed = true;
		if (p_scan__ctx.commit(observer)) changed = true;
		if (p_hostout__r.commit(observer)) changed = true;
		if (p_i.commit(observer)) changed = true;
		if (p_core__busy__d.commit(observer)) changed = true;
		if (p_dest__ok__pipe.commit(observer)) changed = true;
		if (p_active__pipe.commit(observer)) changed = true;
		if (p_valid.commit(observer)) changed = true;
		if (p_en.commit(observer)) changed = true;
		if (p_en0.commit(observer)) changed = true;
		if (p_enf.commit(observer)) changed = true;
		if (p_running.commit(observer)) changed = true;
		if (p_op.commit(observer)) changed = true;
		if (p_bank__sel0.commit(observer)) changed = true;
		if (p_bank__self.commit(observer)) changed = true;
		if (p_pc1.commit(observer)) changed = true;
		if (p_pc0.commit(observer)) changed = true;
		if (p_pcf.commit(observer)) changed = true;
		if (p_ctx.commit(observer)) changed = true;
		if (p_ctx0.commit(observer)) changed = true;
		if (p_ctxf.commit(observer)) changed = true;
		if (p_phase.commit(observer)) changed = true;
		if (p_run__length.commit(observer)) changed = true;
		if (p_pc.commit(observer)) changed = true;
		if (p_rep__first__pc.commit(observer)) changed = true;
		if (p_rep__flags.commit(observer)) changed = true;
		if (p_rep__lane.commit(observer)) changed = true;
		if (p_rep__ctx.commit(observer)) changed = true;
		if (p_rep__valid.commit(observer)) changed = true;
		if (p_drain__done.commit(observer)) changed = true;
		if (p_drain__busy.commit(observer)) changed = true;
		if (p_sticky.commit(observer)) changed = true;
		if (p_compute__done.commit(observer)) changed = true;
		if (p_busy.commit(observer)) changed = true;
		if (p_hostout.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		if (memory_p_lanes_5b_1_5d__2e_f__pc.commit(observer)) changed = true;
		if (memory_p_lanes_5b_1_5d__2e_f__flags.commit(observer)) changed = true;
		if (memory_p_lanes_5b_0_5d__2e_f__pc.commit(observer)) changed = true;
		if (memory_p_lanes_5b_0_5d__2e_f__flags.commit(observer)) changed = true;
		if (cell_p_lanes_5b_1_5d__2e_math.commit(observer)) changed = true;
		if (cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.commit(observer)) changed = true;
		if (cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.commit(observer)) changed = true;
		if (cell_p_lanes_5b_0_5d__2e_math.commit(observer)) changed = true;
		if (cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.commit(observer)) changed = true;
		if (cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.commit(observer)) changed = true;
		if (cell_p_prog__banks_5b_4_5d__2e_u__pbank.commit(observer)) changed = true;
		if (cell_p_prog__banks_5b_3_5d__2e_u__pbank.commit(observer)) changed = true;
		if (cell_p_prog__banks_5b_2_5d__2e_u__pbank.commit(observer)) changed = true;
		if (cell_p_prog__banks_5b_1_5d__2e_u__pbank.commit(observer)) changed = true;
		if (cell_p_prog__banks_5b_0_5d__2e_u__pbank.commit(observer)) changed = true;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr

void i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr::reset() {
	cell_p_lanes_5b_1_5d__2e_math.reset();
	cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.reset();
	cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.reset();
	cell_p_lanes_5b_0_5d__2e_math.reset();
	cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.reset();
	cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.reset();
	cell_p_prog__banks_5b_4_5d__2e_u__pbank.reset();
	cell_p_prog__banks_5b_3_5d__2e_u__pbank.reset();
	cell_p_prog__banks_5b_2_5d__2e_u__pbank.reset();
	cell_p_prog__banks_5b_1_5d__2e_u__pbank.reset();
	cell_p_prog__banks_5b_0_5d__2e_u__pbank.reset();
}

bool i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr::eval(performer *performer) {
	bool converged = false;
	bool posedge_p_clk = this->posedge_p_clk();
	value<4> i_procmux_24_4040__Y;
	value<15> i_procmux_24_4037__Y;
	value<15> i_procmux_24_4034__Y;
	value<4> i_procmux_24_4031__Y;
	value<3> i_procmux_24_4028__Y;
	value<3> i_procmux_24_4025__Y;
	value<4> i_procmux_24_4022__Y;
	value<3> i_procmux_24_4019__Y;
	value<3> i_procmux_24_4016__Y;
	value<3> i_procmux_24_4010__Y;
	value<15> i_procmux_24_4007__Y;
	value<3> i_procmux_24_4004__Y;
	value<15> i_procmux_24_4001__Y;
	value<3> i_procmux_24_3998__Y;
	value<15> i_procmux_24_3995__Y;
	value<3> i_procmux_24_3992__Y;
	value<15> i_procmux_24_3989__Y;
	value<3> i_procmux_24_3986__Y;
	value<15> i_procmux_24_3983__Y;
	value<3> i_procmux_24_3980__Y;
	value<15> i_procmux_24_3977__Y;
	value<3> i_procmux_24_3974__Y;
	value<15> i_procmux_24_3971__Y;
	value<3> i_procmux_24_3968__Y;
	value<15> i_procmux_24_3965__Y;
	value<3> i_procmux_24_3962__Y;
	value<15> i_procmux_24_3959__Y;
	value<3> i_procmux_24_3956__Y;
	value<15> i_procmux_24_3953__Y;
	value<3> i_procmux_24_3950__Y;
	value<15> i_procmux_24_3947__Y;
	value<3> i_procmux_24_3944__Y;
	value<15> i_procmux_24_3941__Y;
	value<3> i_procmux_24_3938__Y;
	value<15> i_procmux_24_3935__Y;
	value<3> i_procmux_24_3932__Y;
	value<15> i_procmux_24_3929__Y;
	value<3> i_procmux_24_3926__Y;
	value<15> i_procmux_24_3923__Y;
	value<3> i_procmux_24_3920__Y;
	value<15> i_procmux_24_3917__Y;
	value<4> i_procmux_24_3743__Y;
	value<15> i_procmux_24_3740__Y;
	value<15> i_procmux_24_3737__Y;
	value<4> i_procmux_24_3734__Y;
	value<3> i_procmux_24_3731__Y;
	value<3> i_procmux_24_3728__Y;
	value<4> i_procmux_24_3725__Y;
	value<3> i_procmux_24_3722__Y;
	value<3> i_procmux_24_3719__Y;
	value<3> i_procmux_24_3713__Y;
	value<15> i_procmux_24_3710__Y;
	value<3> i_procmux_24_3707__Y;
	value<15> i_procmux_24_3704__Y;
	value<3> i_procmux_24_3701__Y;
	value<15> i_procmux_24_3698__Y;
	value<3> i_procmux_24_3695__Y;
	value<15> i_procmux_24_3692__Y;
	value<3> i_procmux_24_3689__Y;
	value<15> i_procmux_24_3686__Y;
	value<3> i_procmux_24_3683__Y;
	value<15> i_procmux_24_3680__Y;
	value<3> i_procmux_24_3677__Y;
	value<15> i_procmux_24_3674__Y;
	value<3> i_procmux_24_3671__Y;
	value<15> i_procmux_24_3668__Y;
	value<3> i_procmux_24_3665__Y;
	value<15> i_procmux_24_3662__Y;
	value<3> i_procmux_24_3659__Y;
	value<15> i_procmux_24_3656__Y;
	value<3> i_procmux_24_3653__Y;
	value<15> i_procmux_24_3650__Y;
	value<3> i_procmux_24_3647__Y;
	value<15> i_procmux_24_3644__Y;
	value<3> i_procmux_24_3641__Y;
	value<15> i_procmux_24_3638__Y;
	value<3> i_procmux_24_3635__Y;
	value<15> i_procmux_24_3632__Y;
	value<3> i_procmux_24_3629__Y;
	value<15> i_procmux_24_3626__Y;
	value<3> i_procmux_24_3623__Y;
	value<15> i_procmux_24_3620__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2543_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2541_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2539_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2537_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2535_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2533_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2531_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2529_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2527_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2525_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2523_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2521_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2519_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2517_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2515_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2513_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2511_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2509_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2507_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2505_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2503_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2501_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2499_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2497_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2495_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2493_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2491_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2489_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2487_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2485_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2483_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2481_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2472_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2470_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2468_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2466_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2464_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2462_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2460_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2458_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2456_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2454_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2452_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2450_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2448_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2446_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2444_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2442_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2440_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2438_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2436_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2434_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2432_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2430_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2428_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2426_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2424_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2422_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2420_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2418_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2416_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2414_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2412_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2410_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.51-584.58
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_memrd_24_2383_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:579.32-579.47
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:578.30-578.57
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.51-584.58
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_memrd_24_2239_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:579.32-579.47
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:578.30-578.57
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:648.25-648.42
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_648_24_eq_24_2044__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:646.21-646.53
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_646_24_eq_24_2043__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:633.17-633.57
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:601.13-601.32
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_601_24_lt_24_2026__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:485.34-485.59
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_485_24_ternary_24_2020__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:468.25-468.49
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_468_24_eq_24_2012__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:466.21-466.47
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_466_24_eq_24_2010__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:459.17-459.72
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_459_24_logic__and_24_2009__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:399.22-399.61
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_399_24_logic__or_24_1983__Y;
	// \single_bit_vector: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:616.29-616.42
	value<1> i_mem2reg__rd_24__5c_lane__fault__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_616_24_1908__ADDR;
	// \single_bit_vector: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:615.29-615.45
	value<1> i_mem2reg__rd_24__5c_lane__fault__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_615_24_1907__ADDR;
	// \single_bit_vector: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:614.29-614.44
	value<1> i_mem2reg__rd_24__5c_lane__fault__seen_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_614_24_1906__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:415.51-415.57
	value<3> i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:499.22-499.35
	value<240> p_lane__fault__pc_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:499.22-499.35
	value<240> p_lane__fault__pc_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:498.22-498.38
	value<48> p_lane__fault__flags_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:498.22-498.38
	value<48> p_lane__fault__flags_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1899;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1898;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1896;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1895;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513.25-513.27
	value<32> p_lanes_5b_1_5d__2e_wd;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:512.25-512.34
	value<1> p_lanes_5b_1_5d__2e_writegate;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:508.25-508.33
	value<3> p_lanes_5b_1_5d__2e_rawflags;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:506.25-506.26
	value<32> p_lanes_5b_1_5d__2e_y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1892;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1891;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1889;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1888;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513.25-513.27
	value<32> p_lanes_5b_0_5d__2e_wd;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:512.25-512.34
	value<1> p_lanes_5b_0_5d__2e_writegate;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:508.25-508.33
	value<3> p_lanes_5b_0_5d__2e_rawflags;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:506.25-506.26
	value<32> p_lanes_5b_0_5d__2e_y;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	value<27> i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1882;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	value<27> i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1878;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	value<27> i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1874;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	value<27> i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1870;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	value<27> i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1866;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:614.17-614.25
	value<1> p_cur__seen;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:489.17-489.29
	value<1> p_write__parity;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:488.17-488.32
	value<12> p_write__bank__addr;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:486.17-486.32
	value<12> p_right__bank__addr;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:484.17-484.31
	value<12> p_left__bank__addr;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:483.17-483.31
	value<12> p_host__bank__addr;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:413.24-413.38
	value<2> p_any__fault__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:412.41-412.50
	value<2> p_underflow;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:412.31-412.39
	value<2> p_overflow;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:412.24-412.29
	value<2> p_gate0;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:409.17-409.30
	value<4> p_completed__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:408.17-408.31
	value<5> p_completed__ctx5;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:406.17-406.26
	value<1> p_commit__we;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:405.17-405.23
	value<1> p_commit;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:399.10-399.19
	value<1> p_core__busy;
	// connection
	p_completed__ctx5 = p_dst__ctx_5b_16_5d_.curr;
	// connection
	p_completed__ctx = p_completed__ctx5.slice<3,0>().val();
	// connection
	p_underflow.slice<1>().concat(p_overflow.slice<1>()).concat(p_gate0.slice<1>()) = p_lanes_5b_1_5d__2e_status.curr;
	// connection
	p_underflow.slice<0>().concat(p_overflow.slice<0>()).concat(p_gate0.slice<0>()) = p_lanes_5b_0_5d__2e_status.curr;
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:399$logic_or$1983 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:399$reduce_or$1982 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:399$logic_or$1981 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:399$logic_or$1980 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:399$logic_or$1979
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_399_24_logic__or_24_1983__Y = logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(p_running.curr, p_enf.curr), p_en0.curr), p_en.curr), reduce_or<1>(p_valid.curr));
	// connection
	p_core__busy = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_399_24_logic__or_24_1983__Y;
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:413$or$1990 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:413$or$1989
	p_any__fault__lane = or_uu<2>(or_uu<2>(p_gate0, p_overflow), p_underflow);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:405.34-405.78
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:405$logic_and$1987
	p_commit = logic_and<1>(p_valid.curr.slice<16>().val(), p_active__pipe.curr.slice<16>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.51-584.58
	// memory \lanes[0].f_flags read port 0
	auto tmp_20 = memory_index(p_completed__ctx, 0, 16);
	CXXRTL_ASSERT(tmp_20.valid && "out of bounds read");
	if(tmp_20.valid) {
		value<3> tmp_21 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_20.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_memrd_24_2239_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_21;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_memrd_24_2239_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.51-584.58
	// memory \lanes[1].f_flags read port 0
	auto tmp_22 = memory_index(p_completed__ctx, 0, 16);
	CXXRTL_ASSERT(tmp_22.valid && "out of bounds read");
	if(tmp_22.valid) {
		value<3> tmp_23 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_22.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_memrd_24_2383_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_23;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_memrd_24_2383_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// connection
	i_mem2reg__rd_24__5c_lane__fault__seen_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_614_24_1906__ADDR = p_scan__lane.curr.slice<0>().val();
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:579.32-579.47
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:579$shiftx$2219
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y = shiftx_uu<1>(p_lanes_5b_0_5d__2e_f__seen.curr, p_completed__ctx);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:578.30-578.57
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:578$logic_and$2207
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y = logic_and<1>(p_commit, p_any__fault__lane.slice<0>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:579.32-579.47
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:579$shiftx$2363
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y = shiftx_uu<1>(p_lanes_5b_1_5d__2e_f__seen.curr, p_completed__ctx);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:578.30-578.57
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:578$logic_and$2351
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y = logic_and<1>(p_commit, p_any__fault__lane.slice<1>().val());
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572$logic_or$2163 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572$logic_and$2162 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572$logic_not$2161 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572$logic_and$2160 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572$logic_not$2159
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y = logic_or<1>(p_reset, logic_and<1>(logic_and<1>(p_start, logic_not<1>(p_core__busy)), logic_not<1>(p_drain__busy.curr)));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572$logic_or$2307 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572$logic_and$2306 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572$logic_not$2305 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572$logic_and$2304 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572$logic_not$2303
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y = logic_or<1>(p_reset, logic_and<1>(logic_and<1>(p_start, logic_not<1>(p_core__busy)), logic_not<1>(p_drain__busy.curr)));
	// connection
	i_mem2reg__rd_24__5c_lane__fault__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_615_24_1907__ADDR = p_scan__lane.curr.slice<0>().val();
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 1
	auto tmp_24 = memory_index(value<32>{0u}, 0, 16);
	CXXRTL_ASSERT(tmp_24.valid && "out of bounds read");
	if(tmp_24.valid) {
		value<3> tmp_25 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_24.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2410_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_25;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2410_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 2
	auto tmp_26 = memory_index(value<32>{0x1u}, 0, 16);
	CXXRTL_ASSERT(tmp_26.valid && "out of bounds read");
	if(tmp_26.valid) {
		value<3> tmp_27 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_26.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2414_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_27;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2414_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 3
	auto tmp_28 = memory_index(value<32>{0x2u}, 0, 16);
	CXXRTL_ASSERT(tmp_28.valid && "out of bounds read");
	if(tmp_28.valid) {
		value<3> tmp_29 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_28.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2418_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_29;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2418_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 4
	auto tmp_30 = memory_index(value<32>{0x3u}, 0, 16);
	CXXRTL_ASSERT(tmp_30.valid && "out of bounds read");
	if(tmp_30.valid) {
		value<3> tmp_31 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_30.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2422_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_31;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2422_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 5
	auto tmp_32 = memory_index(value<32>{0x4u}, 0, 16);
	CXXRTL_ASSERT(tmp_32.valid && "out of bounds read");
	if(tmp_32.valid) {
		value<3> tmp_33 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_32.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2426_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_33;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2426_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 6
	auto tmp_34 = memory_index(value<32>{0x5u}, 0, 16);
	CXXRTL_ASSERT(tmp_34.valid && "out of bounds read");
	if(tmp_34.valid) {
		value<3> tmp_35 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_34.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2430_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_35;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2430_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 7
	auto tmp_36 = memory_index(value<32>{0x6u}, 0, 16);
	CXXRTL_ASSERT(tmp_36.valid && "out of bounds read");
	if(tmp_36.valid) {
		value<3> tmp_37 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_36.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2434_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_37;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2434_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 8
	auto tmp_38 = memory_index(value<32>{0x7u}, 0, 16);
	CXXRTL_ASSERT(tmp_38.valid && "out of bounds read");
	if(tmp_38.valid) {
		value<3> tmp_39 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_38.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2438_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_39;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2438_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 9
	auto tmp_40 = memory_index(value<32>{0x8u}, 0, 16);
	CXXRTL_ASSERT(tmp_40.valid && "out of bounds read");
	if(tmp_40.valid) {
		value<3> tmp_41 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_40.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2442_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_41;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2442_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 10
	auto tmp_42 = memory_index(value<32>{0x9u}, 0, 16);
	CXXRTL_ASSERT(tmp_42.valid && "out of bounds read");
	if(tmp_42.valid) {
		value<3> tmp_43 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_42.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2446_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_43;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2446_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 11
	auto tmp_44 = memory_index(value<32>{0xau}, 0, 16);
	CXXRTL_ASSERT(tmp_44.valid && "out of bounds read");
	if(tmp_44.valid) {
		value<3> tmp_45 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_44.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2450_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_45;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2450_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 12
	auto tmp_46 = memory_index(value<32>{0xbu}, 0, 16);
	CXXRTL_ASSERT(tmp_46.valid && "out of bounds read");
	if(tmp_46.valid) {
		value<3> tmp_47 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_46.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2454_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_47;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2454_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 13
	auto tmp_48 = memory_index(value<32>{0xcu}, 0, 16);
	CXXRTL_ASSERT(tmp_48.valid && "out of bounds read");
	if(tmp_48.valid) {
		value<3> tmp_49 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_48.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2458_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_49;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2458_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 14
	auto tmp_50 = memory_index(value<32>{0xdu}, 0, 16);
	CXXRTL_ASSERT(tmp_50.valid && "out of bounds read");
	if(tmp_50.valid) {
		value<3> tmp_51 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_50.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2462_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_51;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2462_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 15
	auto tmp_52 = memory_index(value<32>{0xeu}, 0, 16);
	CXXRTL_ASSERT(tmp_52.valid && "out of bounds read");
	if(tmp_52.valid) {
		value<3> tmp_53 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_52.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2466_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_53;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2466_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 16
	auto tmp_54 = memory_index(value<32>{0xfu}, 0, 16);
	CXXRTL_ASSERT(tmp_54.valid && "out of bounds read");
	if(tmp_54.valid) {
		value<3> tmp_55 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_54.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2470_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_55;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2470_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 1
	auto tmp_56 = memory_index(value<32>{0u}, 0, 16);
	CXXRTL_ASSERT(tmp_56.valid && "out of bounds read");
	if(tmp_56.valid) {
		value<3> tmp_57 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_56.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2481_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_57;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2481_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 2
	auto tmp_58 = memory_index(value<32>{0x1u}, 0, 16);
	CXXRTL_ASSERT(tmp_58.valid && "out of bounds read");
	if(tmp_58.valid) {
		value<3> tmp_59 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_58.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2485_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_59;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2485_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 3
	auto tmp_60 = memory_index(value<32>{0x2u}, 0, 16);
	CXXRTL_ASSERT(tmp_60.valid && "out of bounds read");
	if(tmp_60.valid) {
		value<3> tmp_61 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_60.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2489_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_61;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2489_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 4
	auto tmp_62 = memory_index(value<32>{0x3u}, 0, 16);
	CXXRTL_ASSERT(tmp_62.valid && "out of bounds read");
	if(tmp_62.valid) {
		value<3> tmp_63 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_62.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2493_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_63;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2493_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 5
	auto tmp_64 = memory_index(value<32>{0x4u}, 0, 16);
	CXXRTL_ASSERT(tmp_64.valid && "out of bounds read");
	if(tmp_64.valid) {
		value<3> tmp_65 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_64.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2497_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_65;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2497_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 6
	auto tmp_66 = memory_index(value<32>{0x5u}, 0, 16);
	CXXRTL_ASSERT(tmp_66.valid && "out of bounds read");
	if(tmp_66.valid) {
		value<3> tmp_67 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_66.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2501_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_67;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2501_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 7
	auto tmp_68 = memory_index(value<32>{0x6u}, 0, 16);
	CXXRTL_ASSERT(tmp_68.valid && "out of bounds read");
	if(tmp_68.valid) {
		value<3> tmp_69 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_68.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2505_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_69;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2505_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 8
	auto tmp_70 = memory_index(value<32>{0x7u}, 0, 16);
	CXXRTL_ASSERT(tmp_70.valid && "out of bounds read");
	if(tmp_70.valid) {
		value<3> tmp_71 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_70.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2509_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_71;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2509_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 9
	auto tmp_72 = memory_index(value<32>{0x8u}, 0, 16);
	CXXRTL_ASSERT(tmp_72.valid && "out of bounds read");
	if(tmp_72.valid) {
		value<3> tmp_73 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_72.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2513_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_73;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2513_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 10
	auto tmp_74 = memory_index(value<32>{0x9u}, 0, 16);
	CXXRTL_ASSERT(tmp_74.valid && "out of bounds read");
	if(tmp_74.valid) {
		value<3> tmp_75 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_74.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2517_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_75;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2517_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 11
	auto tmp_76 = memory_index(value<32>{0xau}, 0, 16);
	CXXRTL_ASSERT(tmp_76.valid && "out of bounds read");
	if(tmp_76.valid) {
		value<3> tmp_77 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_76.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2521_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_77;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2521_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 12
	auto tmp_78 = memory_index(value<32>{0xbu}, 0, 16);
	CXXRTL_ASSERT(tmp_78.valid && "out of bounds read");
	if(tmp_78.valid) {
		value<3> tmp_79 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_78.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2525_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_79;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2525_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 13
	auto tmp_80 = memory_index(value<32>{0xcu}, 0, 16);
	CXXRTL_ASSERT(tmp_80.valid && "out of bounds read");
	if(tmp_80.valid) {
		value<3> tmp_81 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_80.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2529_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_81;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2529_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 14
	auto tmp_82 = memory_index(value<32>{0xdu}, 0, 16);
	CXXRTL_ASSERT(tmp_82.valid && "out of bounds read");
	if(tmp_82.valid) {
		value<3> tmp_83 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_82.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2533_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_83;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2533_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 15
	auto tmp_84 = memory_index(value<32>{0xeu}, 0, 16);
	CXXRTL_ASSERT(tmp_84.valid && "out of bounds read");
	if(tmp_84.valid) {
		value<3> tmp_85 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_84.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2537_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_85;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2537_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 16
	auto tmp_86 = memory_index(value<32>{0xfu}, 0, 16);
	CXXRTL_ASSERT(tmp_86.valid && "out of bounds read");
	if(tmp_86.valid) {
		value<3> tmp_87 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_86.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2541_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_87;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2541_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// connection
	i_mem2reg__rd_24__5c_lane__fault__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_616_24_1908__ADDR = p_scan__lane.curr.slice<0>().val();
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 0
	auto tmp_88 = memory_index(value<32>{0u}, 0, 16);
	CXXRTL_ASSERT(tmp_88.valid && "out of bounds read");
	if(tmp_88.valid) {
		value<15> tmp_89 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_88.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2412_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_89;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2412_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 1
	auto tmp_90 = memory_index(value<32>{0x1u}, 0, 16);
	CXXRTL_ASSERT(tmp_90.valid && "out of bounds read");
	if(tmp_90.valid) {
		value<15> tmp_91 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_90.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2416_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_91;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2416_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 2
	auto tmp_92 = memory_index(value<32>{0x2u}, 0, 16);
	CXXRTL_ASSERT(tmp_92.valid && "out of bounds read");
	if(tmp_92.valid) {
		value<15> tmp_93 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_92.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2420_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_93;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2420_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 3
	auto tmp_94 = memory_index(value<32>{0x3u}, 0, 16);
	CXXRTL_ASSERT(tmp_94.valid && "out of bounds read");
	if(tmp_94.valid) {
		value<15> tmp_95 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_94.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2424_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_95;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2424_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 4
	auto tmp_96 = memory_index(value<32>{0x4u}, 0, 16);
	CXXRTL_ASSERT(tmp_96.valid && "out of bounds read");
	if(tmp_96.valid) {
		value<15> tmp_97 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_96.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2428_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_97;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2428_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 5
	auto tmp_98 = memory_index(value<32>{0x5u}, 0, 16);
	CXXRTL_ASSERT(tmp_98.valid && "out of bounds read");
	if(tmp_98.valid) {
		value<15> tmp_99 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_98.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2432_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_99;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2432_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 6
	auto tmp_100 = memory_index(value<32>{0x6u}, 0, 16);
	CXXRTL_ASSERT(tmp_100.valid && "out of bounds read");
	if(tmp_100.valid) {
		value<15> tmp_101 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_100.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2436_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_101;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2436_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 7
	auto tmp_102 = memory_index(value<32>{0x7u}, 0, 16);
	CXXRTL_ASSERT(tmp_102.valid && "out of bounds read");
	if(tmp_102.valid) {
		value<15> tmp_103 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_102.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2440_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_103;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2440_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 8
	auto tmp_104 = memory_index(value<32>{0x8u}, 0, 16);
	CXXRTL_ASSERT(tmp_104.valid && "out of bounds read");
	if(tmp_104.valid) {
		value<15> tmp_105 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_104.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2444_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_105;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2444_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 9
	auto tmp_106 = memory_index(value<32>{0x9u}, 0, 16);
	CXXRTL_ASSERT(tmp_106.valid && "out of bounds read");
	if(tmp_106.valid) {
		value<15> tmp_107 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_106.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2448_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_107;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2448_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 10
	auto tmp_108 = memory_index(value<32>{0xau}, 0, 16);
	CXXRTL_ASSERT(tmp_108.valid && "out of bounds read");
	if(tmp_108.valid) {
		value<15> tmp_109 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_108.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2452_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_109;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2452_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 11
	auto tmp_110 = memory_index(value<32>{0xbu}, 0, 16);
	CXXRTL_ASSERT(tmp_110.valid && "out of bounds read");
	if(tmp_110.valid) {
		value<15> tmp_111 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_110.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2456_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_111;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2456_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 12
	auto tmp_112 = memory_index(value<32>{0xcu}, 0, 16);
	CXXRTL_ASSERT(tmp_112.valid && "out of bounds read");
	if(tmp_112.valid) {
		value<15> tmp_113 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_112.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2460_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_113;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2460_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 13
	auto tmp_114 = memory_index(value<32>{0xdu}, 0, 16);
	CXXRTL_ASSERT(tmp_114.valid && "out of bounds read");
	if(tmp_114.valid) {
		value<15> tmp_115 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_114.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2464_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_115;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2464_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 14
	auto tmp_116 = memory_index(value<32>{0xeu}, 0, 16);
	CXXRTL_ASSERT(tmp_116.valid && "out of bounds read");
	if(tmp_116.valid) {
		value<15> tmp_117 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_116.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2468_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_117;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2468_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 15
	auto tmp_118 = memory_index(value<32>{0xfu}, 0, 16);
	CXXRTL_ASSERT(tmp_118.valid && "out of bounds read");
	if(tmp_118.valid) {
		value<15> tmp_119 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_118.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2472_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_119;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2472_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 0
	auto tmp_120 = memory_index(value<32>{0u}, 0, 16);
	CXXRTL_ASSERT(tmp_120.valid && "out of bounds read");
	if(tmp_120.valid) {
		value<15> tmp_121 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_120.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2483_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_121;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2483_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 1
	auto tmp_122 = memory_index(value<32>{0x1u}, 0, 16);
	CXXRTL_ASSERT(tmp_122.valid && "out of bounds read");
	if(tmp_122.valid) {
		value<15> tmp_123 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_122.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2487_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_123;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2487_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 2
	auto tmp_124 = memory_index(value<32>{0x2u}, 0, 16);
	CXXRTL_ASSERT(tmp_124.valid && "out of bounds read");
	if(tmp_124.valid) {
		value<15> tmp_125 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_124.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2491_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_125;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2491_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 3
	auto tmp_126 = memory_index(value<32>{0x3u}, 0, 16);
	CXXRTL_ASSERT(tmp_126.valid && "out of bounds read");
	if(tmp_126.valid) {
		value<15> tmp_127 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_126.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2495_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_127;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2495_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 4
	auto tmp_128 = memory_index(value<32>{0x4u}, 0, 16);
	CXXRTL_ASSERT(tmp_128.valid && "out of bounds read");
	if(tmp_128.valid) {
		value<15> tmp_129 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_128.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2499_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_129;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2499_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 5
	auto tmp_130 = memory_index(value<32>{0x5u}, 0, 16);
	CXXRTL_ASSERT(tmp_130.valid && "out of bounds read");
	if(tmp_130.valid) {
		value<15> tmp_131 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_130.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2503_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_131;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2503_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 6
	auto tmp_132 = memory_index(value<32>{0x6u}, 0, 16);
	CXXRTL_ASSERT(tmp_132.valid && "out of bounds read");
	if(tmp_132.valid) {
		value<15> tmp_133 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_132.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2507_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_133;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2507_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 7
	auto tmp_134 = memory_index(value<32>{0x7u}, 0, 16);
	CXXRTL_ASSERT(tmp_134.valid && "out of bounds read");
	if(tmp_134.valid) {
		value<15> tmp_135 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_134.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2511_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_135;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2511_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 8
	auto tmp_136 = memory_index(value<32>{0x8u}, 0, 16);
	CXXRTL_ASSERT(tmp_136.valid && "out of bounds read");
	if(tmp_136.valid) {
		value<15> tmp_137 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_136.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2515_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_137;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2515_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 9
	auto tmp_138 = memory_index(value<32>{0x9u}, 0, 16);
	CXXRTL_ASSERT(tmp_138.valid && "out of bounds read");
	if(tmp_138.valid) {
		value<15> tmp_139 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_138.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2519_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_139;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2519_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 10
	auto tmp_140 = memory_index(value<32>{0xau}, 0, 16);
	CXXRTL_ASSERT(tmp_140.valid && "out of bounds read");
	if(tmp_140.valid) {
		value<15> tmp_141 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_140.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2523_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_141;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2523_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 11
	auto tmp_142 = memory_index(value<32>{0xbu}, 0, 16);
	CXXRTL_ASSERT(tmp_142.valid && "out of bounds read");
	if(tmp_142.valid) {
		value<15> tmp_143 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_142.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2527_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_143;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2527_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 12
	auto tmp_144 = memory_index(value<32>{0xcu}, 0, 16);
	CXXRTL_ASSERT(tmp_144.valid && "out of bounds read");
	if(tmp_144.valid) {
		value<15> tmp_145 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_144.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2531_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_145;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2531_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 13
	auto tmp_146 = memory_index(value<32>{0xdu}, 0, 16);
	CXXRTL_ASSERT(tmp_146.valid && "out of bounds read");
	if(tmp_146.valid) {
		value<15> tmp_147 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_146.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2535_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_147;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2535_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 14
	auto tmp_148 = memory_index(value<32>{0xeu}, 0, 16);
	CXXRTL_ASSERT(tmp_148.valid && "out of bounds read");
	if(tmp_148.valid) {
		value<15> tmp_149 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_148.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2539_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_149;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2539_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 15
	auto tmp_150 = memory_index(value<32>{0xfu}, 0, 16);
	CXXRTL_ASSERT(tmp_150.valid && "out of bounds read");
	if(tmp_150.valid) {
		value<15> tmp_151 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_150.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2543_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_151;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2543_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<2,0>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2410_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<5,3>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2414_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<8,6>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2418_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<11,9>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2422_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<14,12>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2426_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<17,15>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2430_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<20,18>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2434_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<23,21>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2438_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<26,24>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2442_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<29,27>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2446_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<32,30>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2450_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<35,33>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2454_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<38,36>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2458_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<41,39>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2462_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<44,42>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2466_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<47,45>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2470_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<2,0>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2481_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<5,3>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2485_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<8,6>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2489_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<11,9>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2493_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<14,12>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2497_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<17,15>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2501_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<20,18>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2505_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<23,21>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2509_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<26,24>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2513_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<29,27>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2517_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<32,30>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2521_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<35,33>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2525_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<38,36>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2529_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<41,39>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2533_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<44,42>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2537_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<47,45>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2541_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<14,0>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2412_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<29,15>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2416_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<44,30>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2420_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<59,45>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2424_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<74,60>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2428_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<89,75>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2432_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<104,90>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2436_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<119,105>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2440_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<134,120>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2444_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<149,135>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2448_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<164,150>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2452_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<179,165>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2456_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<194,180>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2460_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<209,195>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2464_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<224,210>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2468_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<239,225>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2472_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<14,0>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2483_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<29,15>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2487_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<44,30>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2491_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<59,45>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2495_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<74,60>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2499_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<89,75>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2503_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<104,90>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2507_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<119,105>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2511_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<134,120>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2515_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<149,135>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2519_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<164,150>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2523_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<179,165>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2527_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<194,180>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2531_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<209,195>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2535_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<224,210>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2539_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<239,225>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2543_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:406.34-406.68
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:406$logic_and$1988
	p_commit__we = logic_and<1>(p_commit, p_dest__ok__pipe.curr.slice<16>().val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:648.25-648.42
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:648$eq$2044
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_648_24_eq_24_2044__Y = eq_uu<1>(p_scan__ctx.curr, value<4>{0xfu});
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:468$eq$2012 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:468$add$2011
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_468_24_eq_24_2012__Y = eq_uu<1>(add_uu<15>(p_pc.curr, value<15>{0x1u}), p_run__length.curr);
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:646$eq$2043 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:646$add$2042
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_646_24_eq_24_2043__Y = eq_uu<1>(add_uu<8>(p_scan__lane.curr, value<8>{0x1u}), value<8>{0x2u});
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:614$shiftx$2030 $procmux$3441 $procmux$3443_CMP0
	p_cur__seen = shiftx_uu<1>((i_mem2reg__rd_24__5c_lane__fault__seen_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_614_24_1906__ADDR ? p_lanes_5b_1_5d__2e_f__seen.curr : (not_u<1>(i_mem2reg__rd_24__5c_lane__fault__seen_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_614_24_1906__ADDR) ? p_lanes_5b_0_5d__2e_f__seen.curr : value<16>{0u})), p_scan__ctx.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:466.21-466.47
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:466$eq$2010
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_466_24_eq_24_2010__Y = eq_uu<1>(p_phase.curr, value<5>{0x17u});
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:601.13-601.32
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:601$lt$2026
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_601_24_lt_24_2026__Y = lt_uu<1>(p_lane, value<8>{0x2u});
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:489.35-489.78
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:489$ternary$2022
	p_write__parity = (p_commit__we ? p_completed__ctx5.slice<0>().val() : p_hostaddr.slice<0>().val());
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:459$logic_and$2009 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:459$ne$2008 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:459$logic_and$2007 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:459$logic_not$2006 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:459$logic_and$2005 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:459$logic_not$2004
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_459_24_logic__and_24_2009__Y = logic_and<1>(logic_and<1>(logic_and<1>(p_start, logic_not<1>(p_core__busy)), logic_not<1>(p_drain__busy.curr)), reduce_bool<1>(p_length));
	// connection
	i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR = p_bank__sel0.curr;
	// cells \prog_banks[0].u_pbank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2050 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$eq$2049 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2048 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_not$2047
	cell_p_prog__banks_5b_0_5d__2e_u__pbank.p_wd = p_ins;
	cell_p_prog__banks_5b_0_5d__2e_u__pbank.p_ra = p_pc.curr.slice<11,0>().val();
	cell_p_prog__banks_5b_0_5d__2e_u__pbank.p_wa = p_ia.slice<11,0>().val();
	cell_p_prog__banks_5b_0_5d__2e_u__pbank.p_we = logic_and<1>(logic_and<1>(p_iw, logic_not<1>(p_core__busy)), logic_not<1>(p_ia.slice<14,12>().val()));
	cell_p_prog__banks_5b_0_5d__2e_u__pbank.p_clk = p_clk;
	if (cell_p_prog__banks_5b_0_5d__2e_u__pbank.eval(performer)) {
		i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1866 = cell_p_prog__banks_5b_0_5d__2e_u__pbank.p_q.curr;
	} else {
		converged = false;
		i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1866 = cell_p_prog__banks_5b_0_5d__2e_u__pbank.p_q.curr;
	}
	// cells \prog_banks[1].u_pbank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2054 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$eq$2053 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2052 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_not$2051
	cell_p_prog__banks_5b_1_5d__2e_u__pbank.p_wd = p_ins;
	cell_p_prog__banks_5b_1_5d__2e_u__pbank.p_ra = p_pc.curr.slice<11,0>().val();
	cell_p_prog__banks_5b_1_5d__2e_u__pbank.p_wa = p_ia.slice<11,0>().val();
	cell_p_prog__banks_5b_1_5d__2e_u__pbank.p_we = logic_and<1>(logic_and<1>(p_iw, logic_not<1>(p_core__busy)), eq_uu<1>(p_ia.slice<14,12>().val(), value<3>{0x1u}));
	cell_p_prog__banks_5b_1_5d__2e_u__pbank.p_clk = p_clk;
	if (cell_p_prog__banks_5b_1_5d__2e_u__pbank.eval(performer)) {
		i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1870 = cell_p_prog__banks_5b_1_5d__2e_u__pbank.p_q.curr;
	} else {
		converged = false;
		i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1870 = cell_p_prog__banks_5b_1_5d__2e_u__pbank.p_q.curr;
	}
	// cells \prog_banks[2].u_pbank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2058 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$eq$2057 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2056 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_not$2055
	cell_p_prog__banks_5b_2_5d__2e_u__pbank.p_wd = p_ins;
	cell_p_prog__banks_5b_2_5d__2e_u__pbank.p_ra = p_pc.curr.slice<11,0>().val();
	cell_p_prog__banks_5b_2_5d__2e_u__pbank.p_wa = p_ia.slice<11,0>().val();
	cell_p_prog__banks_5b_2_5d__2e_u__pbank.p_we = logic_and<1>(logic_and<1>(p_iw, logic_not<1>(p_core__busy)), eq_uu<1>(p_ia.slice<14,12>().val(), value<3>{0x2u}));
	cell_p_prog__banks_5b_2_5d__2e_u__pbank.p_clk = p_clk;
	if (cell_p_prog__banks_5b_2_5d__2e_u__pbank.eval(performer)) {
		i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1874 = cell_p_prog__banks_5b_2_5d__2e_u__pbank.p_q.curr;
	} else {
		converged = false;
		i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1874 = cell_p_prog__banks_5b_2_5d__2e_u__pbank.p_q.curr;
	}
	// cells \prog_banks[3].u_pbank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2062 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$eq$2061 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2060 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_not$2059
	cell_p_prog__banks_5b_3_5d__2e_u__pbank.p_wd = p_ins;
	cell_p_prog__banks_5b_3_5d__2e_u__pbank.p_ra = p_pc.curr.slice<11,0>().val();
	cell_p_prog__banks_5b_3_5d__2e_u__pbank.p_wa = p_ia.slice<11,0>().val();
	cell_p_prog__banks_5b_3_5d__2e_u__pbank.p_we = logic_and<1>(logic_and<1>(p_iw, logic_not<1>(p_core__busy)), eq_uu<1>(p_ia.slice<14,12>().val(), value<3>{0x3u}));
	cell_p_prog__banks_5b_3_5d__2e_u__pbank.p_clk = p_clk;
	if (cell_p_prog__banks_5b_3_5d__2e_u__pbank.eval(performer)) {
		i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1878 = cell_p_prog__banks_5b_3_5d__2e_u__pbank.p_q.curr;
	} else {
		converged = false;
		i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1878 = cell_p_prog__banks_5b_3_5d__2e_u__pbank.p_q.curr;
	}
	// cells \prog_banks[4].u_pbank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2066 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$eq$2065 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2064 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_not$2063
	cell_p_prog__banks_5b_4_5d__2e_u__pbank.p_wd = p_ins;
	cell_p_prog__banks_5b_4_5d__2e_u__pbank.p_ra = p_pc.curr.slice<11,0>().val();
	cell_p_prog__banks_5b_4_5d__2e_u__pbank.p_wa = p_ia.slice<11,0>().val();
	cell_p_prog__banks_5b_4_5d__2e_u__pbank.p_we = logic_and<1>(logic_and<1>(p_iw, logic_not<1>(p_core__busy)), eq_uu<1>(p_ia.slice<14,12>().val(), value<3>{0x4u}));
	cell_p_prog__banks_5b_4_5d__2e_u__pbank.p_clk = p_clk;
	if (cell_p_prog__banks_5b_4_5d__2e_u__pbank.eval(performer)) {
		i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1882 = cell_p_prog__banks_5b_4_5d__2e_u__pbank.p_q.curr;
	} else {
		converged = false;
		i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1882 = cell_p_prog__banks_5b_4_5d__2e_u__pbank.p_q.curr;
	}
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:512$logic_or$2103 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2102 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$lt$2101 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2100 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$eq$2099 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2098 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_not$2097
	p_lanes_5b_0_5d__2e_writegate = logic_or<1>(p_commit__we, logic_and<1>(logic_and<1>(logic_and<1>(logic_not<1>(p_core__busy), p_load), logic_not<1>(p_lane)), lt_uu<1>(p_hostaddr.slice<12,4>().val(), value<9>{0x150u})));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2076 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2075
	p_host__bank__addr = add_uu<12>(add_uu<12>(p_hostaddr.slice<12,4>().concat(value<3>{0u}).val(), value<1>{0u}.concat(p_hostaddr.slice<12,4>()).concat(value<2>{0u}).val()), value<9>{0u}.concat(p_hostaddr.slice<3,1>()).val());
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:512$logic_or$2247 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2246 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$lt$2245 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2244 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$eq$2243 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2242 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_not$2241
	p_lanes_5b_1_5d__2e_writegate = logic_or<1>(p_commit__we, logic_and<1>(logic_and<1>(logic_and<1>(logic_not<1>(p_core__busy), p_load), eq_uu<1>(p_lane, value<8>{0x1u})), lt_uu<1>(p_hostaddr.slice<12,4>().val(), value<9>{0x150u})));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:633$logic_and$2041 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:633$logic_not$2040 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:633$logic_and$2039 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:633$logic_not$2038
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y = logic_and<1>(logic_and<1>(p_drain__start, logic_not<1>(p_drain__busy.curr)), logic_not<1>(p_core__busy));
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513.40-513.65
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513$ternary$2104
	p_lanes_5b_0_5d__2e_wd = (p_commit__we ? p_lanes_5b_0_5d__2e_wb.curr : p_hostdata);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:488.35-488.78
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:488$ternary$2021
	p_write__bank__addr = (p_commit__we ? p_dst__addr_5b_16_5d_.curr : p_host__bank__addr);
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2096 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2095
	p_right__bank__addr = add_uu<12>(add_uu<12>(p_op.curr.slice<8,0>().concat(value<3>{0u}).val(), value<1>{0u}.concat(p_op.curr.slice<8,0>()).concat(value<2>{0u}).val()), value<8>{0u}.concat(p_ctx.curr.slice<4,1>()).val());
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:484$ternary$2019 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2086 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2085
	p_left__bank__addr = (p_en.curr ? add_uu<12>(add_uu<12>(p_op.curr.slice<17,9>().concat(value<3>{0u}).val(), value<1>{0u}.concat(p_op.curr.slice<17,9>()).concat(value<2>{0u}).val()), value<8>{0u}.concat(p_ctx.curr.slice<4,1>()).val()) : p_host__bank__addr);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513.40-513.65
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513$ternary$2248
	p_lanes_5b_1_5d__2e_wd = (p_commit__we ? p_lanes_5b_1_5d__2e_wb.curr : p_hostdata);
	// cells $procmux$4031 $procmux$3887 $procmux$3884 $procmux$3773 $procmux$3770 $procmux$3768
	i_procmux_24_4031__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y ? value<4>{0u} : p_dst__ctx_5b_16_5d_.curr.slice<3,0>().val()) : value<4>{0u})) : value<4>{0u})));
	// cells $procmux$4028 $procmux$3881 $procmux$3878 $procmux$3764 $procmux$3761 $procmux$3759
	i_procmux_24_4028__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y ? value<3>{0u} : p_lanes_5b_0_5d__2e_status.curr) : value<3>{0u})) : value<3>{0u})));
	// cells $procmux$4025 $procmux$3875 $procmux$3872 $procmux$3755 $procmux$3752 $procmux$3750
	i_procmux_24_4025__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y ? value<3>{0u} : value<3>{0x7u}) : value<3>{0u})) : value<3>{0u})));
	// cells $procmux$4022 $procmux$3869 $procmux$3866 $procmux$3845 $procmux$3842 $procmux$3840
	i_procmux_24_4022__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y ? p_dst__ctx_5b_16_5d_.curr.slice<3,0>().val() : value<4>{0u}) : value<4>{0u})) : value<4>{0u})));
	// cells $procmux$4019 $procmux$3863 $procmux$3860 $procmux$3836 $procmux$3833 $procmux$3831 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584$or$2240
	i_procmux_24_4019__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y ? or_uu<3>(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_memrd_24_2239_24__5c_lanes_5b_0_5d__2e_f__flags__DATA, p_lanes_5b_0_5d__2e_status.curr) : value<3>{0u}) : value<3>{0u})) : value<3>{0u})));
	// cells $procmux$4016 $procmux$3857 $procmux$3854 $procmux$3827 $procmux$3824 $procmux$3822
	i_procmux_24_4016__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y ? value<3>{0x7u} : value<3>{0u}) : value<3>{0u})) : value<3>{0u})));
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$4010
	i_procmux_24_4010__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$4004
	i_procmux_24_4004__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3998
	i_procmux_24_3998__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3992
	i_procmux_24_3992__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3986
	i_procmux_24_3986__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3980
	i_procmux_24_3980__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3974
	i_procmux_24_3974__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3968
	i_procmux_24_3968__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3962
	i_procmux_24_3962__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3956
	i_procmux_24_3956__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3950
	i_procmux_24_3950__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3944
	i_procmux_24_3944__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3938
	i_procmux_24_3938__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3932
	i_procmux_24_3932__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3926
	i_procmux_24_3926__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3920
	i_procmux_24_3920__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<3>{0x7u} : value<3>{0u});
	// cells $procmux$4040 $procmux$3905 $procmux$3902 $procmux$3800 $procmux$3797 $procmux$3795
	i_procmux_24_4040__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y ? value<4>{0u} : p_dst__ctx_5b_16_5d_.curr.slice<3,0>().val()) : value<4>{0u})) : value<4>{0u})));
	// cells $procmux$4037 $procmux$3899 $procmux$3896 $procmux$3791 $procmux$3788 $procmux$3786
	i_procmux_24_4037__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y ? value<15>{0u} : p_pc__pipe_5b_16_5d_.curr) : value<15>{0u})) : value<15>{0u})));
	// cells $procmux$4034 $procmux$3893 $procmux$3890 $procmux$3782 $procmux$3779 $procmux$3777
	i_procmux_24_4034__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y ? value<15>{0u} : value<15>{0x7fffu}) : value<15>{0u})) : value<15>{0u})));
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$4007
	i_procmux_24_4007__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$4001
	i_procmux_24_4001__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3995
	i_procmux_24_3995__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3989
	i_procmux_24_3989__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3983
	i_procmux_24_3983__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3977
	i_procmux_24_3977__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3971
	i_procmux_24_3971__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3965
	i_procmux_24_3965__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3959
	i_procmux_24_3959__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3953
	i_procmux_24_3953__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3947
	i_procmux_24_3947__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3941
	i_procmux_24_3941__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3935
	i_procmux_24_3935__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3929
	i_procmux_24_3929__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3923
	i_procmux_24_3923__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3917
	i_procmux_24_3917__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<15>{0x7fffu} : value<15>{0u});
	// cells $procmux$3734 $procmux$3590 $procmux$3587 $procmux$3476 $procmux$3473 $procmux$3471
	i_procmux_24_3734__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y ? value<4>{0u} : p_dst__ctx_5b_16_5d_.curr.slice<3,0>().val()) : value<4>{0u})) : value<4>{0u})));
	// cells $procmux$3731 $procmux$3584 $procmux$3581 $procmux$3467 $procmux$3464 $procmux$3462
	i_procmux_24_3731__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y ? value<3>{0u} : p_lanes_5b_1_5d__2e_status.curr) : value<3>{0u})) : value<3>{0u})));
	// cells $procmux$3728 $procmux$3578 $procmux$3575 $procmux$3458 $procmux$3455 $procmux$3453
	i_procmux_24_3728__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y ? value<3>{0u} : value<3>{0x7u}) : value<3>{0u})) : value<3>{0u})));
	// cells $procmux$3725 $procmux$3572 $procmux$3569 $procmux$3548 $procmux$3545 $procmux$3543
	i_procmux_24_3725__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y ? p_dst__ctx_5b_16_5d_.curr.slice<3,0>().val() : value<4>{0u}) : value<4>{0u})) : value<4>{0u})));
	// cells $procmux$3722 $procmux$3566 $procmux$3563 $procmux$3539 $procmux$3536 $procmux$3534 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584$or$2384
	i_procmux_24_3722__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y ? or_uu<3>(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_memrd_24_2383_24__5c_lanes_5b_1_5d__2e_f__flags__DATA, p_lanes_5b_1_5d__2e_status.curr) : value<3>{0u}) : value<3>{0u})) : value<3>{0u})));
	// cells $procmux$3719 $procmux$3560 $procmux$3557 $procmux$3530 $procmux$3527 $procmux$3525
	i_procmux_24_3719__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y ? value<3>{0x7u} : value<3>{0u}) : value<3>{0u})) : value<3>{0u})));
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3713
	i_procmux_24_3713__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3707
	i_procmux_24_3707__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3701
	i_procmux_24_3701__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3695
	i_procmux_24_3695__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3689
	i_procmux_24_3689__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3683
	i_procmux_24_3683__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3677
	i_procmux_24_3677__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3671
	i_procmux_24_3671__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3665
	i_procmux_24_3665__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3659
	i_procmux_24_3659__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3653
	i_procmux_24_3653__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3647
	i_procmux_24_3647__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3641
	i_procmux_24_3641__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3635
	i_procmux_24_3635__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3629
	i_procmux_24_3629__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3623
	i_procmux_24_3623__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<3>{0x7u} : value<3>{0u});
	// cells $procmux$3743 $procmux$3608 $procmux$3605 $procmux$3503 $procmux$3500 $procmux$3498
	i_procmux_24_3743__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y ? value<4>{0u} : p_dst__ctx_5b_16_5d_.curr.slice<3,0>().val()) : value<4>{0u})) : value<4>{0u})));
	// cells $procmux$3740 $procmux$3602 $procmux$3599 $procmux$3494 $procmux$3491 $procmux$3489
	i_procmux_24_3740__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y ? value<15>{0u} : p_pc__pipe_5b_16_5d_.curr) : value<15>{0u})) : value<15>{0u})));
	// cells $procmux$3737 $procmux$3596 $procmux$3593 $procmux$3485 $procmux$3482 $procmux$3480
	i_procmux_24_3737__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y ? value<15>{0u} : value<15>{0x7fffu}) : value<15>{0u})) : value<15>{0u})));
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3710
	i_procmux_24_3710__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3704
	i_procmux_24_3704__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3698
	i_procmux_24_3698__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3692
	i_procmux_24_3692__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3686
	i_procmux_24_3686__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3680
	i_procmux_24_3680__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3674
	i_procmux_24_3674__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3668
	i_procmux_24_3668__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3662
	i_procmux_24_3662__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3656
	i_procmux_24_3656__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3650
	i_procmux_24_3650__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3644
	i_procmux_24_3644__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3638
	i_procmux_24_3638__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3632
	i_procmux_24_3632__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3626
	i_procmux_24_3626__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// \full_case: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.21-572.66|hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:572.17-586.20
	// cell $procmux$3620
	i_procmux_24_3620__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<15>{0x7fffu} : value<15>{0u});
	// cells \lanes[0].banks[0].bank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$logic_and$2106 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$eq$2105
	cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.p_wd = p_lanes_5b_0_5d__2e_wd;
	cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.p_rb = p_right__bank__addr;
	cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.p_ra = p_left__bank__addr;
	cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.p_wa = p_write__bank__addr;
	cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.p_we = logic_and<1>(p_lanes_5b_0_5d__2e_writegate, not_u<1>(p_write__parity));
	cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.p_clk = p_clk;
	if (cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.eval(performer)) {
		i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1889 = cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.p_qb.curr;
		i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1888 = cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.p_qa.curr;
	} else {
		converged = false;
		i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1889 = cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.p_qb.curr;
		i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1888 = cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.p_qa.curr;
	}
	// cells \lanes[0].banks[1].bank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$logic_and$2108
	cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.p_wd = p_lanes_5b_0_5d__2e_wd;
	cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.p_rb = p_right__bank__addr;
	cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.p_ra = p_left__bank__addr;
	cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.p_wa = p_write__bank__addr;
	cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.p_we = logic_and<1>(p_lanes_5b_0_5d__2e_writegate, p_write__parity);
	cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.p_clk = p_clk;
	if (cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.eval(performer)) {
		i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1892 = cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.p_qb.curr;
		i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1891 = cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.p_qa.curr;
	} else {
		converged = false;
		i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1892 = cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.p_qb.curr;
		i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1891 = cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.p_qa.curr;
	}
	// cells \lanes[1].banks[0].bank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$logic_and$2250 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$eq$2249
	cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.p_wd = p_lanes_5b_1_5d__2e_wd;
	cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.p_rb = p_right__bank__addr;
	cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.p_ra = p_left__bank__addr;
	cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.p_wa = p_write__bank__addr;
	cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.p_we = logic_and<1>(p_lanes_5b_1_5d__2e_writegate, not_u<1>(p_write__parity));
	cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.p_clk = p_clk;
	if (cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.eval(performer)) {
		i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1896 = cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.p_qb.curr;
		i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1895 = cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.p_qa.curr;
	} else {
		converged = false;
		i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1896 = cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.p_qb.curr;
		i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1895 = cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.p_qa.curr;
	}
	// cells \lanes[1].banks[1].bank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$logic_and$2252
	cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.p_wd = p_lanes_5b_1_5d__2e_wd;
	cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.p_rb = p_right__bank__addr;
	cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.p_ra = p_left__bank__addr;
	cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.p_wa = p_write__bank__addr;
	cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.p_we = logic_and<1>(p_lanes_5b_1_5d__2e_writegate, p_write__parity);
	cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.p_clk = p_clk;
	if (cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.eval(performer)) {
		i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1899 = cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.p_qb.curr;
		i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1898 = cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.p_qa.curr;
	} else {
		converged = false;
		i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1899 = cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.p_qb.curr;
		i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1898 = cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.p_qa.curr;
	}
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:548.34-556.14
	// cell \lanes[1].math
	cell_p_lanes_5b_1_5d__2e_math.p_b = p_lanes_5b_1_5d__2e_b.curr;
	cell_p_lanes_5b_1_5d__2e_math.p_a = p_lanes_5b_1_5d__2e_a.curr;
	cell_p_lanes_5b_1_5d__2e_math.p_clk = p_clk;
	if (cell_p_lanes_5b_1_5d__2e_math.eval(performer)) {
		p_lanes_5b_1_5d__2e_rawflags.slice<2>() = cell_p_lanes_5b_1_5d__2e_math.p_underflow.curr;
		p_lanes_5b_1_5d__2e_rawflags.slice<1>() = cell_p_lanes_5b_1_5d__2e_math.p_overflow.curr;
		p_lanes_5b_1_5d__2e_rawflags.slice<0>() = cell_p_lanes_5b_1_5d__2e_math.p_domain.curr;
		p_lanes_5b_1_5d__2e_y = cell_p_lanes_5b_1_5d__2e_math.p_result.curr;
	} else {
		converged = false;
		p_lanes_5b_1_5d__2e_rawflags.slice<2>() = cell_p_lanes_5b_1_5d__2e_math.p_underflow.curr;
		p_lanes_5b_1_5d__2e_rawflags.slice<1>() = cell_p_lanes_5b_1_5d__2e_math.p_overflow.curr;
		p_lanes_5b_1_5d__2e_rawflags.slice<0>() = cell_p_lanes_5b_1_5d__2e_math.p_domain.curr;
		p_lanes_5b_1_5d__2e_y = cell_p_lanes_5b_1_5d__2e_math.p_result.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:485.34-485.59
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:485$ternary$2020
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_485_24_ternary_24_2020__Y = (p_en.curr ? p_ctx.curr.slice<0>().val() : p_hostaddr.slice<0>().val());
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:548.34-556.14
	// cell \lanes[0].math
	cell_p_lanes_5b_0_5d__2e_math.p_b = p_lanes_5b_0_5d__2e_b.curr;
	cell_p_lanes_5b_0_5d__2e_math.p_a = p_lanes_5b_0_5d__2e_a.curr;
	cell_p_lanes_5b_0_5d__2e_math.p_clk = p_clk;
	if (cell_p_lanes_5b_0_5d__2e_math.eval(performer)) {
		p_lanes_5b_0_5d__2e_rawflags.slice<2>() = cell_p_lanes_5b_0_5d__2e_math.p_underflow.curr;
		p_lanes_5b_0_5d__2e_rawflags.slice<1>() = cell_p_lanes_5b_0_5d__2e_math.p_overflow.curr;
		p_lanes_5b_0_5d__2e_rawflags.slice<0>() = cell_p_lanes_5b_0_5d__2e_math.p_domain.curr;
		p_lanes_5b_0_5d__2e_y = cell_p_lanes_5b_0_5d__2e_math.p_result.curr;
	} else {
		converged = false;
		p_lanes_5b_0_5d__2e_rawflags.slice<2>() = cell_p_lanes_5b_0_5d__2e_math.p_underflow.curr;
		p_lanes_5b_0_5d__2e_rawflags.slice<1>() = cell_p_lanes_5b_0_5d__2e_math.p_overflow.curr;
		p_lanes_5b_0_5d__2e_rawflags.slice<0>() = cell_p_lanes_5b_0_5d__2e_math.p_domain.curr;
		p_lanes_5b_0_5d__2e_y = cell_p_lanes_5b_0_5d__2e_math.p_result.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 0
	if (posedge_p_clk) {
		auto tmp_152 = memory_index(value<32>{0u}, 0, 16);
		CXXRTL_ASSERT(tmp_152.valid && "out of bounds write");
		if (tmp_152.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_152.index, value<3>{0u}, i_procmux_24_4010__Y, 0);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 1
	if (posedge_p_clk) {
		auto tmp_153 = memory_index(value<32>{0x1u}, 0, 16);
		CXXRTL_ASSERT(tmp_153.valid && "out of bounds write");
		if (tmp_153.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_153.index, value<3>{0u}, i_procmux_24_4004__Y, 1);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 2
	if (posedge_p_clk) {
		auto tmp_154 = memory_index(value<32>{0x2u}, 0, 16);
		CXXRTL_ASSERT(tmp_154.valid && "out of bounds write");
		if (tmp_154.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_154.index, value<3>{0u}, i_procmux_24_3998__Y, 2);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 3
	if (posedge_p_clk) {
		auto tmp_155 = memory_index(value<32>{0x3u}, 0, 16);
		CXXRTL_ASSERT(tmp_155.valid && "out of bounds write");
		if (tmp_155.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_155.index, value<3>{0u}, i_procmux_24_3992__Y, 3);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 4
	if (posedge_p_clk) {
		auto tmp_156 = memory_index(value<32>{0x4u}, 0, 16);
		CXXRTL_ASSERT(tmp_156.valid && "out of bounds write");
		if (tmp_156.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_156.index, value<3>{0u}, i_procmux_24_3986__Y, 4);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 5
	if (posedge_p_clk) {
		auto tmp_157 = memory_index(value<32>{0x5u}, 0, 16);
		CXXRTL_ASSERT(tmp_157.valid && "out of bounds write");
		if (tmp_157.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_157.index, value<3>{0u}, i_procmux_24_3980__Y, 5);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 6
	if (posedge_p_clk) {
		auto tmp_158 = memory_index(value<32>{0x6u}, 0, 16);
		CXXRTL_ASSERT(tmp_158.valid && "out of bounds write");
		if (tmp_158.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_158.index, value<3>{0u}, i_procmux_24_3974__Y, 6);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 7
	if (posedge_p_clk) {
		auto tmp_159 = memory_index(value<32>{0x7u}, 0, 16);
		CXXRTL_ASSERT(tmp_159.valid && "out of bounds write");
		if (tmp_159.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_159.index, value<3>{0u}, i_procmux_24_3968__Y, 7);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 8
	if (posedge_p_clk) {
		auto tmp_160 = memory_index(value<32>{0x8u}, 0, 16);
		CXXRTL_ASSERT(tmp_160.valid && "out of bounds write");
		if (tmp_160.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_160.index, value<3>{0u}, i_procmux_24_3962__Y, 8);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 9
	if (posedge_p_clk) {
		auto tmp_161 = memory_index(value<32>{0x9u}, 0, 16);
		CXXRTL_ASSERT(tmp_161.valid && "out of bounds write");
		if (tmp_161.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_161.index, value<3>{0u}, i_procmux_24_3956__Y, 9);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 10
	if (posedge_p_clk) {
		auto tmp_162 = memory_index(value<32>{0xau}, 0, 16);
		CXXRTL_ASSERT(tmp_162.valid && "out of bounds write");
		if (tmp_162.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_162.index, value<3>{0u}, i_procmux_24_3950__Y, 10);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 11
	if (posedge_p_clk) {
		auto tmp_163 = memory_index(value<32>{0xbu}, 0, 16);
		CXXRTL_ASSERT(tmp_163.valid && "out of bounds write");
		if (tmp_163.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_163.index, value<3>{0u}, i_procmux_24_3944__Y, 11);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 12
	if (posedge_p_clk) {
		auto tmp_164 = memory_index(value<32>{0xcu}, 0, 16);
		CXXRTL_ASSERT(tmp_164.valid && "out of bounds write");
		if (tmp_164.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_164.index, value<3>{0u}, i_procmux_24_3938__Y, 12);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 13
	if (posedge_p_clk) {
		auto tmp_165 = memory_index(value<32>{0xdu}, 0, 16);
		CXXRTL_ASSERT(tmp_165.valid && "out of bounds write");
		if (tmp_165.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_165.index, value<3>{0u}, i_procmux_24_3932__Y, 13);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 14
	if (posedge_p_clk) {
		auto tmp_166 = memory_index(value<32>{0xeu}, 0, 16);
		CXXRTL_ASSERT(tmp_166.valid && "out of bounds write");
		if (tmp_166.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_166.index, value<3>{0u}, i_procmux_24_3926__Y, 14);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[0].f_flags write port 15
	if (posedge_p_clk) {
		auto tmp_167 = memory_index(value<32>{0xfu}, 0, 16);
		CXXRTL_ASSERT(tmp_167.valid && "out of bounds write");
		if (tmp_167.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_167.index, value<3>{0u}, i_procmux_24_3920__Y, 15);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57
	// memory \lanes[0].f_flags write port 16
	if (posedge_p_clk) {
		auto tmp_168 = memory_index(i_procmux_24_4031__Y, 0, 16);
		CXXRTL_ASSERT(tmp_168.valid && "out of bounds write");
		if (tmp_168.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_168.index, i_procmux_24_4028__Y, i_procmux_24_4025__Y, 16);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82
	// memory \lanes[0].f_flags write port 17
	if (posedge_p_clk) {
		auto tmp_169 = memory_index(i_procmux_24_4022__Y, 0, 16);
		CXXRTL_ASSERT(tmp_169.valid && "out of bounds write");
		if (tmp_169.valid) {
			memory_p_lanes_5b_0_5d__2e_f__flags.update(tmp_169.index, i_procmux_24_4019__Y, i_procmux_24_4016__Y, 17);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 0
	if (posedge_p_clk) {
		auto tmp_170 = memory_index(value<32>{0u}, 0, 16);
		CXXRTL_ASSERT(tmp_170.valid && "out of bounds write");
		if (tmp_170.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_170.index, value<15>{0u}, i_procmux_24_4007__Y, 0);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 1
	if (posedge_p_clk) {
		auto tmp_171 = memory_index(value<32>{0x1u}, 0, 16);
		CXXRTL_ASSERT(tmp_171.valid && "out of bounds write");
		if (tmp_171.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_171.index, value<15>{0u}, i_procmux_24_4001__Y, 1);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 2
	if (posedge_p_clk) {
		auto tmp_172 = memory_index(value<32>{0x2u}, 0, 16);
		CXXRTL_ASSERT(tmp_172.valid && "out of bounds write");
		if (tmp_172.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_172.index, value<15>{0u}, i_procmux_24_3995__Y, 2);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 3
	if (posedge_p_clk) {
		auto tmp_173 = memory_index(value<32>{0x3u}, 0, 16);
		CXXRTL_ASSERT(tmp_173.valid && "out of bounds write");
		if (tmp_173.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_173.index, value<15>{0u}, i_procmux_24_3989__Y, 3);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 4
	if (posedge_p_clk) {
		auto tmp_174 = memory_index(value<32>{0x4u}, 0, 16);
		CXXRTL_ASSERT(tmp_174.valid && "out of bounds write");
		if (tmp_174.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_174.index, value<15>{0u}, i_procmux_24_3983__Y, 4);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 5
	if (posedge_p_clk) {
		auto tmp_175 = memory_index(value<32>{0x5u}, 0, 16);
		CXXRTL_ASSERT(tmp_175.valid && "out of bounds write");
		if (tmp_175.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_175.index, value<15>{0u}, i_procmux_24_3977__Y, 5);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 6
	if (posedge_p_clk) {
		auto tmp_176 = memory_index(value<32>{0x6u}, 0, 16);
		CXXRTL_ASSERT(tmp_176.valid && "out of bounds write");
		if (tmp_176.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_176.index, value<15>{0u}, i_procmux_24_3971__Y, 6);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 7
	if (posedge_p_clk) {
		auto tmp_177 = memory_index(value<32>{0x7u}, 0, 16);
		CXXRTL_ASSERT(tmp_177.valid && "out of bounds write");
		if (tmp_177.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_177.index, value<15>{0u}, i_procmux_24_3965__Y, 7);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 8
	if (posedge_p_clk) {
		auto tmp_178 = memory_index(value<32>{0x8u}, 0, 16);
		CXXRTL_ASSERT(tmp_178.valid && "out of bounds write");
		if (tmp_178.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_178.index, value<15>{0u}, i_procmux_24_3959__Y, 8);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 9
	if (posedge_p_clk) {
		auto tmp_179 = memory_index(value<32>{0x9u}, 0, 16);
		CXXRTL_ASSERT(tmp_179.valid && "out of bounds write");
		if (tmp_179.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_179.index, value<15>{0u}, i_procmux_24_3953__Y, 9);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 10
	if (posedge_p_clk) {
		auto tmp_180 = memory_index(value<32>{0xau}, 0, 16);
		CXXRTL_ASSERT(tmp_180.valid && "out of bounds write");
		if (tmp_180.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_180.index, value<15>{0u}, i_procmux_24_3947__Y, 10);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 11
	if (posedge_p_clk) {
		auto tmp_181 = memory_index(value<32>{0xbu}, 0, 16);
		CXXRTL_ASSERT(tmp_181.valid && "out of bounds write");
		if (tmp_181.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_181.index, value<15>{0u}, i_procmux_24_3941__Y, 11);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 12
	if (posedge_p_clk) {
		auto tmp_182 = memory_index(value<32>{0xcu}, 0, 16);
		CXXRTL_ASSERT(tmp_182.valid && "out of bounds write");
		if (tmp_182.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_182.index, value<15>{0u}, i_procmux_24_3935__Y, 12);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 13
	if (posedge_p_clk) {
		auto tmp_183 = memory_index(value<32>{0xdu}, 0, 16);
		CXXRTL_ASSERT(tmp_183.valid && "out of bounds write");
		if (tmp_183.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_183.index, value<15>{0u}, i_procmux_24_3929__Y, 13);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 14
	if (posedge_p_clk) {
		auto tmp_184 = memory_index(value<32>{0xeu}, 0, 16);
		CXXRTL_ASSERT(tmp_184.valid && "out of bounds write");
		if (tmp_184.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_184.index, value<15>{0u}, i_procmux_24_3923__Y, 14);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[0].f_pc write port 15
	if (posedge_p_clk) {
		auto tmp_185 = memory_index(value<32>{0xfu}, 0, 16);
		CXXRTL_ASSERT(tmp_185.valid && "out of bounds write");
		if (tmp_185.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_185.index, value<15>{0u}, i_procmux_24_3917__Y, 15);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63
	// memory \lanes[0].f_pc write port 16
	if (posedge_p_clk) {
		auto tmp_186 = memory_index(i_procmux_24_4040__Y, 0, 16);
		CXXRTL_ASSERT(tmp_186.valid && "out of bounds write");
		if (tmp_186.valid) {
			memory_p_lanes_5b_0_5d__2e_f__pc.update(tmp_186.index, i_procmux_24_4037__Y, i_procmux_24_4034__Y, 16);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 0
	if (posedge_p_clk) {
		auto tmp_187 = memory_index(value<32>{0u}, 0, 16);
		CXXRTL_ASSERT(tmp_187.valid && "out of bounds write");
		if (tmp_187.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_187.index, value<3>{0u}, i_procmux_24_3713__Y, 0);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 1
	if (posedge_p_clk) {
		auto tmp_188 = memory_index(value<32>{0x1u}, 0, 16);
		CXXRTL_ASSERT(tmp_188.valid && "out of bounds write");
		if (tmp_188.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_188.index, value<3>{0u}, i_procmux_24_3707__Y, 1);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 2
	if (posedge_p_clk) {
		auto tmp_189 = memory_index(value<32>{0x2u}, 0, 16);
		CXXRTL_ASSERT(tmp_189.valid && "out of bounds write");
		if (tmp_189.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_189.index, value<3>{0u}, i_procmux_24_3701__Y, 2);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 3
	if (posedge_p_clk) {
		auto tmp_190 = memory_index(value<32>{0x3u}, 0, 16);
		CXXRTL_ASSERT(tmp_190.valid && "out of bounds write");
		if (tmp_190.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_190.index, value<3>{0u}, i_procmux_24_3695__Y, 3);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 4
	if (posedge_p_clk) {
		auto tmp_191 = memory_index(value<32>{0x4u}, 0, 16);
		CXXRTL_ASSERT(tmp_191.valid && "out of bounds write");
		if (tmp_191.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_191.index, value<3>{0u}, i_procmux_24_3689__Y, 4);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 5
	if (posedge_p_clk) {
		auto tmp_192 = memory_index(value<32>{0x5u}, 0, 16);
		CXXRTL_ASSERT(tmp_192.valid && "out of bounds write");
		if (tmp_192.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_192.index, value<3>{0u}, i_procmux_24_3683__Y, 5);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 6
	if (posedge_p_clk) {
		auto tmp_193 = memory_index(value<32>{0x6u}, 0, 16);
		CXXRTL_ASSERT(tmp_193.valid && "out of bounds write");
		if (tmp_193.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_193.index, value<3>{0u}, i_procmux_24_3677__Y, 6);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 7
	if (posedge_p_clk) {
		auto tmp_194 = memory_index(value<32>{0x7u}, 0, 16);
		CXXRTL_ASSERT(tmp_194.valid && "out of bounds write");
		if (tmp_194.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_194.index, value<3>{0u}, i_procmux_24_3671__Y, 7);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 8
	if (posedge_p_clk) {
		auto tmp_195 = memory_index(value<32>{0x8u}, 0, 16);
		CXXRTL_ASSERT(tmp_195.valid && "out of bounds write");
		if (tmp_195.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_195.index, value<3>{0u}, i_procmux_24_3665__Y, 8);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 9
	if (posedge_p_clk) {
		auto tmp_196 = memory_index(value<32>{0x9u}, 0, 16);
		CXXRTL_ASSERT(tmp_196.valid && "out of bounds write");
		if (tmp_196.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_196.index, value<3>{0u}, i_procmux_24_3659__Y, 9);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 10
	if (posedge_p_clk) {
		auto tmp_197 = memory_index(value<32>{0xau}, 0, 16);
		CXXRTL_ASSERT(tmp_197.valid && "out of bounds write");
		if (tmp_197.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_197.index, value<3>{0u}, i_procmux_24_3653__Y, 10);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 11
	if (posedge_p_clk) {
		auto tmp_198 = memory_index(value<32>{0xbu}, 0, 16);
		CXXRTL_ASSERT(tmp_198.valid && "out of bounds write");
		if (tmp_198.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_198.index, value<3>{0u}, i_procmux_24_3647__Y, 11);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 12
	if (posedge_p_clk) {
		auto tmp_199 = memory_index(value<32>{0xcu}, 0, 16);
		CXXRTL_ASSERT(tmp_199.valid && "out of bounds write");
		if (tmp_199.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_199.index, value<3>{0u}, i_procmux_24_3641__Y, 12);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 13
	if (posedge_p_clk) {
		auto tmp_200 = memory_index(value<32>{0xdu}, 0, 16);
		CXXRTL_ASSERT(tmp_200.valid && "out of bounds write");
		if (tmp_200.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_200.index, value<3>{0u}, i_procmux_24_3635__Y, 13);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 14
	if (posedge_p_clk) {
		auto tmp_201 = memory_index(value<32>{0xeu}, 0, 16);
		CXXRTL_ASSERT(tmp_201.valid && "out of bounds write");
		if (tmp_201.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_201.index, value<3>{0u}, i_procmux_24_3629__Y, 14);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47
	// memory \lanes[1].f_flags write port 15
	if (posedge_p_clk) {
		auto tmp_202 = memory_index(value<32>{0xfu}, 0, 16);
		CXXRTL_ASSERT(tmp_202.valid && "out of bounds write");
		if (tmp_202.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_202.index, value<3>{0u}, i_procmux_24_3623__Y, 15);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57
	// memory \lanes[1].f_flags write port 16
	if (posedge_p_clk) {
		auto tmp_203 = memory_index(i_procmux_24_3734__Y, 0, 16);
		CXXRTL_ASSERT(tmp_203.valid && "out of bounds write");
		if (tmp_203.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_203.index, i_procmux_24_3731__Y, i_procmux_24_3728__Y, 16);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82
	// memory \lanes[1].f_flags write port 17
	if (posedge_p_clk) {
		auto tmp_204 = memory_index(i_procmux_24_3725__Y, 0, 16);
		CXXRTL_ASSERT(tmp_204.valid && "out of bounds write");
		if (tmp_204.valid) {
			memory_p_lanes_5b_1_5d__2e_f__flags.update(tmp_204.index, i_procmux_24_3722__Y, i_procmux_24_3719__Y, 17);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 0
	if (posedge_p_clk) {
		auto tmp_205 = memory_index(value<32>{0u}, 0, 16);
		CXXRTL_ASSERT(tmp_205.valid && "out of bounds write");
		if (tmp_205.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_205.index, value<15>{0u}, i_procmux_24_3710__Y, 0);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 1
	if (posedge_p_clk) {
		auto tmp_206 = memory_index(value<32>{0x1u}, 0, 16);
		CXXRTL_ASSERT(tmp_206.valid && "out of bounds write");
		if (tmp_206.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_206.index, value<15>{0u}, i_procmux_24_3704__Y, 1);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 2
	if (posedge_p_clk) {
		auto tmp_207 = memory_index(value<32>{0x2u}, 0, 16);
		CXXRTL_ASSERT(tmp_207.valid && "out of bounds write");
		if (tmp_207.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_207.index, value<15>{0u}, i_procmux_24_3698__Y, 2);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 3
	if (posedge_p_clk) {
		auto tmp_208 = memory_index(value<32>{0x3u}, 0, 16);
		CXXRTL_ASSERT(tmp_208.valid && "out of bounds write");
		if (tmp_208.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_208.index, value<15>{0u}, i_procmux_24_3692__Y, 3);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 4
	if (posedge_p_clk) {
		auto tmp_209 = memory_index(value<32>{0x4u}, 0, 16);
		CXXRTL_ASSERT(tmp_209.valid && "out of bounds write");
		if (tmp_209.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_209.index, value<15>{0u}, i_procmux_24_3686__Y, 4);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 5
	if (posedge_p_clk) {
		auto tmp_210 = memory_index(value<32>{0x5u}, 0, 16);
		CXXRTL_ASSERT(tmp_210.valid && "out of bounds write");
		if (tmp_210.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_210.index, value<15>{0u}, i_procmux_24_3680__Y, 5);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 6
	if (posedge_p_clk) {
		auto tmp_211 = memory_index(value<32>{0x6u}, 0, 16);
		CXXRTL_ASSERT(tmp_211.valid && "out of bounds write");
		if (tmp_211.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_211.index, value<15>{0u}, i_procmux_24_3674__Y, 6);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 7
	if (posedge_p_clk) {
		auto tmp_212 = memory_index(value<32>{0x7u}, 0, 16);
		CXXRTL_ASSERT(tmp_212.valid && "out of bounds write");
		if (tmp_212.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_212.index, value<15>{0u}, i_procmux_24_3668__Y, 7);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 8
	if (posedge_p_clk) {
		auto tmp_213 = memory_index(value<32>{0x8u}, 0, 16);
		CXXRTL_ASSERT(tmp_213.valid && "out of bounds write");
		if (tmp_213.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_213.index, value<15>{0u}, i_procmux_24_3662__Y, 8);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 9
	if (posedge_p_clk) {
		auto tmp_214 = memory_index(value<32>{0x9u}, 0, 16);
		CXXRTL_ASSERT(tmp_214.valid && "out of bounds write");
		if (tmp_214.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_214.index, value<15>{0u}, i_procmux_24_3656__Y, 9);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 10
	if (posedge_p_clk) {
		auto tmp_215 = memory_index(value<32>{0xau}, 0, 16);
		CXXRTL_ASSERT(tmp_215.valid && "out of bounds write");
		if (tmp_215.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_215.index, value<15>{0u}, i_procmux_24_3650__Y, 10);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 11
	if (posedge_p_clk) {
		auto tmp_216 = memory_index(value<32>{0xbu}, 0, 16);
		CXXRTL_ASSERT(tmp_216.valid && "out of bounds write");
		if (tmp_216.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_216.index, value<15>{0u}, i_procmux_24_3644__Y, 11);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 12
	if (posedge_p_clk) {
		auto tmp_217 = memory_index(value<32>{0xcu}, 0, 16);
		CXXRTL_ASSERT(tmp_217.valid && "out of bounds write");
		if (tmp_217.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_217.index, value<15>{0u}, i_procmux_24_3638__Y, 12);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 13
	if (posedge_p_clk) {
		auto tmp_218 = memory_index(value<32>{0xdu}, 0, 16);
		CXXRTL_ASSERT(tmp_218.valid && "out of bounds write");
		if (tmp_218.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_218.index, value<15>{0u}, i_procmux_24_3632__Y, 13);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 14
	if (posedge_p_clk) {
		auto tmp_219 = memory_index(value<32>{0xeu}, 0, 16);
		CXXRTL_ASSERT(tmp_219.valid && "out of bounds write");
		if (tmp_219.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_219.index, value<15>{0u}, i_procmux_24_3626__Y, 14);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48
	// memory \lanes[1].f_pc write port 15
	if (posedge_p_clk) {
		auto tmp_220 = memory_index(value<32>{0xfu}, 0, 16);
		CXXRTL_ASSERT(tmp_220.valid && "out of bounds write");
		if (tmp_220.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_220.index, value<15>{0u}, i_procmux_24_3620__Y, 15);
		}
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63
	// memory \lanes[1].f_pc write port 16
	if (posedge_p_clk) {
		auto tmp_221 = memory_index(i_procmux_24_3743__Y, 0, 16);
		CXXRTL_ASSERT(tmp_221.valid && "out of bounds write");
		if (tmp_221.valid) {
			memory_p_lanes_5b_1_5d__2e_f__pc.update(tmp_221.index, i_procmux_24_3740__Y, i_procmux_24_3737__Y, 16);
		}
	}
	// cells $procdff$4452 $procmux$3716 $procmux$3554 $procmux$3551 $procmux$3512 $procmux$3509 $procmux$3507 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$or$2382 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$shift$2381 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$neg$2380 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$and$2379 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$not$2378 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$shift$2377 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$neg$2376
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_f__seen.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<16>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<16>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<16>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2351__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2363__Y ? p_lanes_5b_1_5d__2e_f__seen.curr : or_uu<16>(and_uu<16>(p_lanes_5b_1_5d__2e_f__seen.curr, not_u<16>(shift_us<16>(value<1>{0x1u}, neg_s<5>(value<1>{0u}.concat(p_completed__ctx).val())))), shift_us<16>(value<1>{0x1u}, neg_s<5>(value<1>{0u}.concat(p_completed__ctx).val())))) : value<16>{0u})) : p_lanes_5b_1_5d__2e_f__seen.curr)));
	}
	// cells $procdff$4453 $procmux$3617
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_c__idx.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2307__Y ? value<32>{0x10u} : p_lanes_5b_1_5d__2e_c__idx.curr);
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4454
	if (posedge_p_clk) {
		i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_580_24_1900.next = value<4>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4455
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1944__EN.next = i_procmux_24_3713__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4456
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1945__EN.next = i_procmux_24_3710__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4457
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1946__EN.next = i_procmux_24_3707__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4458
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1947__EN.next = i_procmux_24_3704__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4459
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1948__EN.next = i_procmux_24_3701__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4460
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1949__EN.next = i_procmux_24_3698__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4461
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1950__EN.next = i_procmux_24_3695__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4462
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1951__EN.next = i_procmux_24_3692__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4463
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1952__EN.next = i_procmux_24_3689__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4464
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1953__EN.next = i_procmux_24_3686__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4465
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1954__EN.next = i_procmux_24_3683__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4466
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1955__EN.next = i_procmux_24_3680__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4467
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1956__EN.next = i_procmux_24_3677__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4468
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1957__EN.next = i_procmux_24_3674__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4469
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1958__EN.next = i_procmux_24_3671__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4470
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1959__EN.next = i_procmux_24_3668__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4471
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1960__EN.next = i_procmux_24_3665__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4472
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1961__EN.next = i_procmux_24_3662__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4473
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1962__EN.next = i_procmux_24_3659__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4474
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1963__EN.next = i_procmux_24_3656__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4475
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1964__EN.next = i_procmux_24_3653__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4476
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1965__EN.next = i_procmux_24_3650__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4477
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1966__EN.next = i_procmux_24_3647__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4478
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1967__EN.next = i_procmux_24_3644__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4479
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1968__EN.next = i_procmux_24_3641__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4480
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1969__EN.next = i_procmux_24_3638__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4481
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1970__EN.next = i_procmux_24_3635__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4482
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1971__EN.next = i_procmux_24_3632__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4483
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1972__EN.next = i_procmux_24_3629__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4484
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1973__EN.next = i_procmux_24_3626__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4485
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1974__EN.next = i_procmux_24_3623__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4486
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1975__EN.next = i_procmux_24_3620__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4487
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__ADDR.next = i_procmux_24_3743__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4488
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__DATA.next = i_procmux_24_3740__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4489
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__EN.next = i_procmux_24_3737__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4490
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__ADDR.next = i_procmux_24_3734__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4491
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__DATA.next = i_procmux_24_3731__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4492
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__EN.next = i_procmux_24_3728__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4493
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__ADDR.next = i_procmux_24_3725__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4494
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__DATA.next = i_procmux_24_3722__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4495
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__EN.next = i_procmux_24_3719__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4496
	if (posedge_p_clk) {
		i_lookahead_5c_lanes_5b_1_5d__2e_f__seen_24_2258.next = value<16>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:558.13-561.16
	// cell $procdff$4497
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_wb.next = p_lanes_5b_1_5d__2e_y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:558.13-561.16
	// cell $procdff$4498
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_status.next = p_lanes_5b_1_5d__2e_rawflags;
	}
	// cells $procdff$4499 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:544$ternary$2255
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_a.next = (p_lanes_5b_1_5d__2e_parity1.curr ? p_lanes_5b_1_5d__2e_a1.curr : p_lanes_5b_1_5d__2e_a0.curr);
	}
	// cells $procdff$4500 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:545$ternary$2256
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_b.next = (p_lanes_5b_1_5d__2e_parity1.curr ? p_lanes_5b_1_5d__2e_b1.curr : p_lanes_5b_1_5d__2e_b0.curr);
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4501
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_parity.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_485_24_ternary_24_2020__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4502
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_parity1.next = p_lanes_5b_1_5d__2e_parity.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4503
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_a0.next = i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1895;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4504
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_a1.next = i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1898;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4505
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_b0.next = i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1896;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4506
	if (posedge_p_clk) {
		p_lanes_5b_1_5d__2e_b1.next = i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1899;
	}
	// cells $procdff$4507 $procmux$4013 $procmux$3851 $procmux$3848 $procmux$3809 $procmux$3806 $procmux$3804 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$or$2238 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$shift$2237 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$neg$2236 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$and$2235 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$not$2234 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$shift$2233 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$neg$2232
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_f__seen.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<16>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<16>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<16>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_578_24_logic__and_24_2207__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_579_24_shiftx_24_2219__Y ? p_lanes_5b_0_5d__2e_f__seen.curr : or_uu<16>(and_uu<16>(p_lanes_5b_0_5d__2e_f__seen.curr, not_u<16>(shift_us<16>(value<1>{0x1u}, neg_s<5>(value<1>{0u}.concat(p_completed__ctx).val())))), shift_us<16>(value<1>{0x1u}, neg_s<5>(value<1>{0u}.concat(p_completed__ctx).val())))) : value<16>{0u})) : p_lanes_5b_0_5d__2e_f__seen.curr)));
	}
	// cells $procdff$4508 $procmux$3914
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_c__idx.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_572_24_logic__or_24_2163__Y ? value<32>{0x10u} : p_lanes_5b_0_5d__2e_c__idx.curr);
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4509
	if (posedge_p_clk) {
		i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_580_24_1893.next = value<4>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4510
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1909__EN.next = i_procmux_24_4010__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4511
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1910__EN.next = i_procmux_24_4007__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4512
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1911__EN.next = i_procmux_24_4004__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4513
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1912__EN.next = i_procmux_24_4001__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4514
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1913__EN.next = i_procmux_24_3998__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4515
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1914__EN.next = i_procmux_24_3995__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4516
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1915__EN.next = i_procmux_24_3992__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4517
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1916__EN.next = i_procmux_24_3989__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4518
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1917__EN.next = i_procmux_24_3986__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4519
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1918__EN.next = i_procmux_24_3983__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4520
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1919__EN.next = i_procmux_24_3980__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4521
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1920__EN.next = i_procmux_24_3977__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4522
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1921__EN.next = i_procmux_24_3974__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4523
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1922__EN.next = i_procmux_24_3971__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4524
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1923__EN.next = i_procmux_24_3968__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4525
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1924__EN.next = i_procmux_24_3965__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4526
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1925__EN.next = i_procmux_24_3962__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4527
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1926__EN.next = i_procmux_24_3959__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4528
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1927__EN.next = i_procmux_24_3956__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4529
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1928__EN.next = i_procmux_24_3953__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4530
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1929__EN.next = i_procmux_24_3950__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4531
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1930__EN.next = i_procmux_24_3947__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4532
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1931__EN.next = i_procmux_24_3944__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4533
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1932__EN.next = i_procmux_24_3941__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4534
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1933__EN.next = i_procmux_24_3938__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4535
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1934__EN.next = i_procmux_24_3935__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4536
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1935__EN.next = i_procmux_24_3932__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4537
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1936__EN.next = i_procmux_24_3929__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4538
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1937__EN.next = i_procmux_24_3926__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4539
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1938__EN.next = i_procmux_24_3923__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4540
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1939__EN.next = i_procmux_24_3920__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4541
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1940__EN.next = i_procmux_24_3917__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4542
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__ADDR.next = i_procmux_24_4040__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4543
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__DATA.next = i_procmux_24_4037__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4544
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__EN.next = i_procmux_24_4034__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4545
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__ADDR.next = i_procmux_24_4031__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4546
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__DATA.next = i_procmux_24_4028__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4547
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__EN.next = i_procmux_24_4025__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4548
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__ADDR.next = i_procmux_24_4022__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4549
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__DATA.next = i_procmux_24_4019__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4550
	if (posedge_p_clk) {
		i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__EN.next = i_procmux_24_4016__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:571.13-587.16
	// cell $procdff$4551
	if (posedge_p_clk) {
		i_lookahead_5c_lanes_5b_0_5d__2e_f__seen_24_2114.next = value<16>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:558.13-561.16
	// cell $procdff$4552
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_wb.next = p_lanes_5b_0_5d__2e_y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:558.13-561.16
	// cell $procdff$4553
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_status.next = p_lanes_5b_0_5d__2e_rawflags;
	}
	// cells $procdff$4554 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:544$ternary$2111
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_a.next = (p_lanes_5b_0_5d__2e_parity1.curr ? p_lanes_5b_0_5d__2e_a1.curr : p_lanes_5b_0_5d__2e_a0.curr);
	}
	// cells $procdff$4555 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:545$ternary$2112
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_b.next = (p_lanes_5b_0_5d__2e_parity1.curr ? p_lanes_5b_0_5d__2e_b1.curr : p_lanes_5b_0_5d__2e_b0.curr);
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4556
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_parity.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_485_24_ternary_24_2020__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4557
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_parity1.next = p_lanes_5b_0_5d__2e_parity.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4558
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_a0.next = i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1888;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4559
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_a1.next = i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1891;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4560
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_b0.next = i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1889;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:530.13-537.16
	// cell $procdff$4561
	if (posedge_p_clk) {
		p_lanes_5b_0_5d__2e_b1.next = i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1892;
	}
	// cells $procdff$4562 $procmux$4146 $procmux$4143 $procmux$4140 $procmux$4138 $procmux$4136
	if (posedge_p_clk) {
		p_drain__busy.next = (p_reset ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y ? value<1>{0x1u} : (p_drain__busy.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_646_24_eq_24_2043__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_648_24_eq_24_2044__Y ? value<1>{0u} : p_drain__busy.curr) : p_drain__busy.curr) : p_drain__busy.curr)));
	}
	// cells $procdff$4563 $procmux$4067 $procmux$4064 $procmux$4061 $procmux$4059 $procmux$4057
	if (posedge_p_clk) {
		p_drain__done.next = (p_reset ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y ? value<1>{0u} : (p_drain__busy.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_646_24_eq_24_2043__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_648_24_eq_24_2044__Y ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u}) : value<1>{0u})));
	}
	// cells $procdff$4564 $procmux$4053 $procmux$4050 $procmux$4047 $procmux$4045
	if (posedge_p_clk) {
		p_rep__valid.next = (p_reset ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y ? value<1>{0u} : (p_drain__busy.curr ? (p_cur__seen ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u})));
	}
	// cells $procdff$4565 $procmux$4132 $procmux$4129 $procmux$4126 $procmux$4124
	if (posedge_p_clk) {
		p_rep__ctx.next = (p_reset ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y ? p_rep__ctx.curr : (p_drain__busy.curr ? (p_cur__seen ? p_scan__ctx.curr : p_rep__ctx.curr) : p_rep__ctx.curr)));
	}
	// cells $procdff$4566 $procmux$4122 $procmux$4119 $procmux$4116 $procmux$4114
	if (posedge_p_clk) {
		p_rep__lane.next = (p_reset ? value<8>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y ? p_rep__lane.curr : (p_drain__busy.curr ? (p_cur__seen ? p_scan__lane.curr : p_rep__lane.curr) : p_rep__lane.curr)));
	}
	// cells $procdff$4567 $procmux$4112 $procmux$4109 $procmux$4106 $procmux$4104 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:615$shiftx$2033 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:615$add$2032 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:615$mul$2031 $procmux$3438 $procmux$3440_CMP0
	if (posedge_p_clk) {
		p_rep__flags.next = (p_reset ? value<3>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y ? p_rep__flags.curr : (p_drain__busy.curr ? (p_cur__seen ? shiftx_us<3>((i_mem2reg__rd_24__5c_lane__fault__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_615_24_1907__ADDR ? p_lane__fault__flags_5b_1_5d_ : (not_u<1>(i_mem2reg__rd_24__5c_lane__fault__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_615_24_1907__ADDR) ? p_lane__fault__flags_5b_0_5d_ : value<48>{0u,0u})), add_uu<32>(mul_uu<32>(p_scan__ctx.curr, value<32>{0x3u}), value<32>{0u})) : p_rep__flags.curr) : p_rep__flags.curr)));
	}
	// cells $procdff$4568 $procmux$4102 $procmux$4099 $procmux$4096 $procmux$4094 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:616$shiftx$2036 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:616$add$2035 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:616$mul$2034 $procmux$3435 $procmux$3437_CMP0
	if (posedge_p_clk) {
		p_rep__first__pc.next = (p_reset ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y ? p_rep__first__pc.curr : (p_drain__busy.curr ? (p_cur__seen ? shiftx_us<15>((i_mem2reg__rd_24__5c_lane__fault__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_616_24_1908__ADDR ? p_lane__fault__pc_5b_1_5d_ : (not_u<1>(i_mem2reg__rd_24__5c_lane__fault__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_616_24_1908__ADDR) ? p_lane__fault__pc_5b_0_5d_ : value<240>{0u,0u,0u,0u,0u,0u,0u,0u})), add_uu<32>(mul_uu<32>(p_scan__ctx.curr, value<32>{0xfu}), value<32>{0u})) : p_rep__first__pc.curr) : p_rep__first__pc.curr)));
	}
	// cells $procdff$4569 $procmux$4092 $procmux$4089 $procmux$4086 $procmux$4084 $procmux$4082 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:652$add$2045
	if (posedge_p_clk) {
		p_scan__ctx.next = (p_reset ? value<4>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y ? value<4>{0u} : (p_drain__busy.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_646_24_eq_24_2043__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_648_24_eq_24_2044__Y ? p_scan__ctx.curr : add_uu<4>(p_scan__ctx.curr, value<4>{0x1u})) : p_scan__ctx.curr) : p_scan__ctx.curr)));
	}
	// cells $procdff$4570 $procmux$4078 $procmux$4075 $procmux$4072 $procmux$4070 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:655$add$2046
	if (posedge_p_clk) {
		p_scan__lane.next = (p_reset ? value<8>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_633_24_logic__and_24_2041__Y ? value<8>{0u} : (p_drain__busy.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_646_24_eq_24_2043__Y ? value<8>{0u} : add_uu<8>(p_scan__lane.curr, value<8>{0x1u})) : p_scan__lane.curr)));
	}
	// cells $procdff$4571 $procmux$4155 $procmux$4152 $procmux$4149 $procmux$4151_CMP0 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:540$ternary$2478 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:540$ternary$2407
	if (posedge_p_clk) {
		p_hostout__r.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_601_24_lt_24_2026__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_601_24_lt_24_2026__Y ? (p_lane.slice<0>().val() ? (p_lanes_5b_1_5d__2e_parity1.curr ? p_lanes_5b_1_5d__2e_a1.curr : p_lanes_5b_1_5d__2e_a0.curr) : (not_u<1>(p_lane.slice<0>().val()) ? (p_lanes_5b_0_5d__2e_parity1.curr ? p_lanes_5b_0_5d__2e_a1.curr : p_lanes_5b_0_5d__2e_a0.curr) : value<32>{0u})) : value<32>{0u}) : value<32>{0u});
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:600.5-606.8
	// cell $procdff$4572
	if (posedge_p_clk) {
		i_mem2reg__rd_24__5c_readout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_602_24_1905__ADDR.next = value<1>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:600.5-606.8
	// cell $procdff$4573
	if (posedge_p_clk) {
		i_mem2reg__rd_24__5c_readout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_602_24_1905__DATA.next = value<32>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4574
	if (posedge_p_clk) {
		p_i.next = value<32>{0x11u};
	}
	// cells $procdff$4575 $procmux$4235 $procmux$4232 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:478$or$2018 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:478$reduce_or$2015 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:478$reduce_or$2016 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:478$reduce_or$2017 $procmux$4230
	if (posedge_p_clk) {
		p_sticky.next = (p_reset ? value<3>{0u} : (p_commit ? or_uu<3>(p_sticky.curr, reduce_or<1>(p_underflow).concat(reduce_or<1>(p_overflow)).concat(reduce_or<1>(p_gate0)).val()) : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_459_24_logic__and_24_2009__Y ? value<3>{0u} : p_sticky.curr)));
	}
	// cells $procdff$4576 $procmux$4227 $procmux$4224 $procmux$4221 $procmux$4219 $procmux$4217 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:471$add$2013
	if (posedge_p_clk) {
		p_pc.next = (p_reset ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_459_24_logic__and_24_2009__Y ? value<15>{0u} : (p_running.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_466_24_eq_24_2010__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_468_24_eq_24_2012__Y ? p_pc.curr : add_uu<15>(p_pc.curr, value<15>{0x1u})) : p_pc.curr) : p_pc.curr)));
	}
	// cells $procdff$4577 $procmux$4213 $procmux$4210
	if (posedge_p_clk) {
		p_run__length.next = (p_reset ? value<15>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_459_24_logic__and_24_2009__Y ? p_length : p_run__length.curr));
	}
	// cells $procdff$4578 $procmux$4207 $procmux$4204 $procmux$4201 $procmux$4199 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:474$add$2014
	if (posedge_p_clk) {
		p_phase.next = (p_reset ? value<5>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_459_24_logic__and_24_2009__Y ? value<5>{0u} : (p_running.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_466_24_eq_24_2010__Y ? value<5>{0u} : add_uu<5>(p_phase.curr, value<5>{0x1u})) : p_phase.curr)));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4579
	if (posedge_p_clk) {
		p_ctxf.next = p_phase.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4580
	if (posedge_p_clk) {
		p_ctx0.next = p_ctxf.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4581
	if (posedge_p_clk) {
		p_ctx.next = p_ctx0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4582
	if (posedge_p_clk) {
		p_pcf.next = p_pc.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4583
	if (posedge_p_clk) {
		p_pc0.next = p_pcf.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4584
	if (posedge_p_clk) {
		p_pc1.next = p_pc0.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4585
	if (posedge_p_clk) {
		p_bank__self.next = p_pc.curr.slice<14,12>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4586
	if (posedge_p_clk) {
		p_bank__sel0.next = p_bank__self.curr;
	}
	// cells $procdff$4587 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:415$ternary$1992 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:415$lt$1991 $procmux$3445 $procmux$3446_CMP0 $procmux$3447_CMP0 $procmux$3448_CMP0 $procmux$3449_CMP0 $procmux$3450_CMP0
	if (posedge_p_clk) {
		p_op.next = (lt_uu<1>(p_bank__sel0.curr, value<3>{0x5u}) ? (eq_uu<1>(i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR, value<3>{0x4u}) ? i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1882 : (eq_uu<1>(i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR, value<3>{0x3u}) ? i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1878 : (eq_uu<1>(i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR, value<3>{0x2u}) ? i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1874 : (eq_uu<1>(i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR, value<3>{0x1u}) ? i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1870 : (logic_not<1>(i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR) ? i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1866 : value<27>{0u}))))) : value<27>{0u});
	}
	// cells $procdff$4588 $procmux$4196 $procmux$4193 $procmux$4190 $procmux$4188 $procmux$4186
	if (posedge_p_clk) {
		p_running.next = (p_reset ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_459_24_logic__and_24_2009__Y ? value<1>{0x1u} : (p_running.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_466_24_eq_24_2010__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_468_24_eq_24_2012__Y ? value<1>{0u} : p_running.curr) : p_running.curr) : p_running.curr)));
	}
	// cells $procdff$4589 $procmux$4182
	if (posedge_p_clk) {
		p_enf.next = (p_reset ? value<1>{0u} : p_running.curr);
	}
	// cells $procdff$4590 $procmux$4179
	if (posedge_p_clk) {
		p_en0.next = (p_reset ? value<1>{0u} : p_enf.curr);
	}
	// cells $procdff$4591 $procmux$4176
	if (posedge_p_clk) {
		p_en.next = (p_reset ? value<1>{0u} : p_en0.curr);
	}
	// cells $procdff$4592 $procmux$4173
	if (posedge_p_clk) {
		p_valid.next = (p_reset ? value<17>{0u} : p_valid.curr.slice<15,0>().concat(p_en.curr).val());
	}
	// cells $procdff$4593 $procmux$4170 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:441$lt$2002
	if (posedge_p_clk) {
		p_active__pipe.next = (p_reset ? value<17>{0u} : p_active__pipe.curr.slice<15,0>().concat(lt_uu<1>(p_ctx.curr, value<5>{0x10u})).val());
	}
	// cells $procdff$4594 $procmux$4167 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:442$lt$2003
	if (posedge_p_clk) {
		p_dest__ok__pipe.next = (p_reset ? value<17>{0u} : p_dest__ok__pipe.curr.slice<15,0>().concat(lt_uu<1>(p_op.curr.slice<26,18>().val(), value<9>{0x150u})).val());
	}
	// cells $procdff$4595 $procmux$4164
	if (posedge_p_clk) {
		p_core__busy__d.next = (p_reset ? value<1>{0u} : i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_399_24_logic__or_24_1983__Y);
	}
	// cells $procdff$4596 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2001 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2000
	if (posedge_p_clk) {
		p_dst__addr_5b_0_5d_.next = add_uu<12>(add_uu<12>(p_op.curr.slice<26,18>().concat(value<3>{0u}).val(), value<1>{0u}.concat(p_op.curr.slice<26,18>()).concat(value<2>{0u}).val()), value<8>{0u}.concat(p_ctx.curr.slice<4,1>()).val());
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4597
	if (posedge_p_clk) {
		p_dst__addr_5b_1_5d_.next = p_dst__addr_5b_0_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4598
	if (posedge_p_clk) {
		p_dst__addr_5b_2_5d_.next = p_dst__addr_5b_1_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4599
	if (posedge_p_clk) {
		p_dst__addr_5b_3_5d_.next = p_dst__addr_5b_2_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4600
	if (posedge_p_clk) {
		p_dst__addr_5b_4_5d_.next = p_dst__addr_5b_3_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4601
	if (posedge_p_clk) {
		p_dst__addr_5b_5_5d_.next = p_dst__addr_5b_4_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4602
	if (posedge_p_clk) {
		p_dst__addr_5b_6_5d_.next = p_dst__addr_5b_5_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4603
	if (posedge_p_clk) {
		p_dst__addr_5b_7_5d_.next = p_dst__addr_5b_6_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4604
	if (posedge_p_clk) {
		p_dst__addr_5b_8_5d_.next = p_dst__addr_5b_7_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4605
	if (posedge_p_clk) {
		p_dst__addr_5b_9_5d_.next = p_dst__addr_5b_8_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4606
	if (posedge_p_clk) {
		p_dst__addr_5b_10_5d_.next = p_dst__addr_5b_9_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4607
	if (posedge_p_clk) {
		p_dst__addr_5b_11_5d_.next = p_dst__addr_5b_10_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4608
	if (posedge_p_clk) {
		p_dst__addr_5b_12_5d_.next = p_dst__addr_5b_11_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4609
	if (posedge_p_clk) {
		p_dst__addr_5b_13_5d_.next = p_dst__addr_5b_12_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4610
	if (posedge_p_clk) {
		p_dst__addr_5b_14_5d_.next = p_dst__addr_5b_13_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4611
	if (posedge_p_clk) {
		p_dst__addr_5b_15_5d_.next = p_dst__addr_5b_14_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4612
	if (posedge_p_clk) {
		p_dst__addr_5b_16_5d_.next = p_dst__addr_5b_15_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4613
	if (posedge_p_clk) {
		p_dst__ctx_5b_0_5d_.next = p_ctx.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4614
	if (posedge_p_clk) {
		p_dst__ctx_5b_1_5d_.next = p_dst__ctx_5b_0_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4615
	if (posedge_p_clk) {
		p_dst__ctx_5b_2_5d_.next = p_dst__ctx_5b_1_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4616
	if (posedge_p_clk) {
		p_dst__ctx_5b_3_5d_.next = p_dst__ctx_5b_2_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4617
	if (posedge_p_clk) {
		p_dst__ctx_5b_4_5d_.next = p_dst__ctx_5b_3_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4618
	if (posedge_p_clk) {
		p_dst__ctx_5b_5_5d_.next = p_dst__ctx_5b_4_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4619
	if (posedge_p_clk) {
		p_dst__ctx_5b_6_5d_.next = p_dst__ctx_5b_5_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4620
	if (posedge_p_clk) {
		p_dst__ctx_5b_7_5d_.next = p_dst__ctx_5b_6_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4621
	if (posedge_p_clk) {
		p_dst__ctx_5b_8_5d_.next = p_dst__ctx_5b_7_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4622
	if (posedge_p_clk) {
		p_dst__ctx_5b_9_5d_.next = p_dst__ctx_5b_8_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4623
	if (posedge_p_clk) {
		p_dst__ctx_5b_10_5d_.next = p_dst__ctx_5b_9_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4624
	if (posedge_p_clk) {
		p_dst__ctx_5b_11_5d_.next = p_dst__ctx_5b_10_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4625
	if (posedge_p_clk) {
		p_dst__ctx_5b_12_5d_.next = p_dst__ctx_5b_11_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4626
	if (posedge_p_clk) {
		p_dst__ctx_5b_13_5d_.next = p_dst__ctx_5b_12_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4627
	if (posedge_p_clk) {
		p_dst__ctx_5b_14_5d_.next = p_dst__ctx_5b_13_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4628
	if (posedge_p_clk) {
		p_dst__ctx_5b_15_5d_.next = p_dst__ctx_5b_14_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4629
	if (posedge_p_clk) {
		p_dst__ctx_5b_16_5d_.next = p_dst__ctx_5b_15_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4630
	if (posedge_p_clk) {
		p_pc__pipe_5b_0_5d_.next = p_pc1.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4631
	if (posedge_p_clk) {
		p_pc__pipe_5b_1_5d_.next = p_pc__pipe_5b_0_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4632
	if (posedge_p_clk) {
		p_pc__pipe_5b_2_5d_.next = p_pc__pipe_5b_1_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4633
	if (posedge_p_clk) {
		p_pc__pipe_5b_3_5d_.next = p_pc__pipe_5b_2_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4634
	if (posedge_p_clk) {
		p_pc__pipe_5b_4_5d_.next = p_pc__pipe_5b_3_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4635
	if (posedge_p_clk) {
		p_pc__pipe_5b_5_5d_.next = p_pc__pipe_5b_4_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4636
	if (posedge_p_clk) {
		p_pc__pipe_5b_6_5d_.next = p_pc__pipe_5b_5_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4637
	if (posedge_p_clk) {
		p_pc__pipe_5b_7_5d_.next = p_pc__pipe_5b_6_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4638
	if (posedge_p_clk) {
		p_pc__pipe_5b_8_5d_.next = p_pc__pipe_5b_7_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4639
	if (posedge_p_clk) {
		p_pc__pipe_5b_9_5d_.next = p_pc__pipe_5b_8_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4640
	if (posedge_p_clk) {
		p_pc__pipe_5b_10_5d_.next = p_pc__pipe_5b_9_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4641
	if (posedge_p_clk) {
		p_pc__pipe_5b_11_5d_.next = p_pc__pipe_5b_10_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4642
	if (posedge_p_clk) {
		p_pc__pipe_5b_12_5d_.next = p_pc__pipe_5b_11_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4643
	if (posedge_p_clk) {
		p_pc__pipe_5b_13_5d_.next = p_pc__pipe_5b_12_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4644
	if (posedge_p_clk) {
		p_pc__pipe_5b_14_5d_.next = p_pc__pipe_5b_13_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4645
	if (posedge_p_clk) {
		p_pc__pipe_5b_15_5d_.next = p_pc__pipe_5b_14_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4646
	if (posedge_p_clk) {
		p_pc__pipe_5b_16_5d_.next = p_pc__pipe_5b_15_5d_.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4647
	if (posedge_p_clk) {
		p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e__24_result.next = value<12>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4648
	if (posedge_p_clk) {
		p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_slot__idx.next = value<9>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4649
	if (posedge_p_clk) {
		p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_ctx__idx.next = value<5>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:418.5-481.8
	// cell $procdff$4650
	if (posedge_p_clk) {
		p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_s__ext.next = value<12>{0u};
	}
	// connection
	p_hostout.next = p_hostout__r.curr;
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:403$logic_and$1986 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:403$logic_not$1985
	p_compute__done.next = logic_and<1>(p_core__busy__d.curr, logic_not<1>(p_core__busy));
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:400.19-400.42
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:400$logic_or$1984
	p_busy.next = logic_or<1>(p_core__busy, p_drain__busy.curr);
	return converged;
}

void i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr::debug_eval() {
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2543_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2541_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2539_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2537_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2535_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2533_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2531_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2529_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2527_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2525_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2523_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2521_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2519_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2517_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2515_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2513_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2511_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2509_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2507_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2505_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2503_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2501_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2499_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2497_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2495_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2493_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2491_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2489_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2487_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2485_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2483_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2481_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2472_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2470_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2468_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2466_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2464_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2462_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2460_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2458_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2456_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2454_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2452_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2450_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2448_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2446_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2444_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2442_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2440_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2438_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2436_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2434_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2432_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2430_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2428_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2426_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2424_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2422_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2420_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2418_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2416_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2414_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	value<15> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2412_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	value<3> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2410_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// \single_bit_vector: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:616.29-616.42
	value<1> i_mem2reg__rd_24__5c_lane__fault__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_616_24_1908__ADDR;
	// \single_bit_vector: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:615.29-615.45
	value<1> i_mem2reg__rd_24__5c_lane__fault__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_615_24_1907__ADDR;
	// \single_bit_vector: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:614.29-614.44
	value<1> i_mem2reg__rd_24__5c_lane__fault__seen_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_614_24_1906__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:415.51-415.57
	value<3> i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1899;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1898;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1896;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1895;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1892;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1891;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1889;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18
	value<32> i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1888;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	value<27> i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1882;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	value<27> i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1878;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	value<27> i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1874;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	value<27> i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1870;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14
	value<27> i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1866;
	// connection
	p_completed__ctx = p_dst__ctx_5b_16_5d_.curr.slice<3,0>().val();
	// connection
	p_underflow.slice<1>().concat(p_overflow.slice<1>()).concat(p_gate0.slice<1>()) = p_lanes_5b_1_5d__2e_status.curr;
	// connection
	p_underflow.slice<0>().concat(p_overflow.slice<0>()).concat(p_gate0.slice<0>()) = p_lanes_5b_0_5d__2e_status.curr;
	// connection
	p_core__busy = logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(p_running.curr, p_enf.curr), p_en0.curr), p_en.curr), reduce_or<1>(p_valid.curr));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:413$or$1990 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:413$or$1989
	p_any__fault__lane = or_uu<2>(or_uu<2>(p_gate0, p_overflow), p_underflow);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:405.34-405.78
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:405$logic_and$1987
	p_commit = logic_and<1>(p_valid.curr.slice<16>().val(), p_active__pipe.curr.slice<16>().val());
	// connection
	i_mem2reg__rd_24__5c_lane__fault__seen_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_614_24_1906__ADDR = p_scan__lane.curr.slice<0>().val();
	// connection
	i_mem2reg__rd_24__5c_lane__fault__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_615_24_1907__ADDR = p_scan__lane.curr.slice<0>().val();
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 1
	auto tmp_222 = memory_index(value<32>{0u}, 0, 16);
	CXXRTL_ASSERT(tmp_222.valid && "out of bounds read");
	if(tmp_222.valid) {
		value<3> tmp_223 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_222.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2410_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_223;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2410_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 2
	auto tmp_224 = memory_index(value<32>{0x1u}, 0, 16);
	CXXRTL_ASSERT(tmp_224.valid && "out of bounds read");
	if(tmp_224.valid) {
		value<3> tmp_225 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_224.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2414_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_225;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2414_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 3
	auto tmp_226 = memory_index(value<32>{0x2u}, 0, 16);
	CXXRTL_ASSERT(tmp_226.valid && "out of bounds read");
	if(tmp_226.valid) {
		value<3> tmp_227 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_226.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2418_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_227;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2418_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 4
	auto tmp_228 = memory_index(value<32>{0x3u}, 0, 16);
	CXXRTL_ASSERT(tmp_228.valid && "out of bounds read");
	if(tmp_228.valid) {
		value<3> tmp_229 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_228.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2422_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_229;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2422_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 5
	auto tmp_230 = memory_index(value<32>{0x4u}, 0, 16);
	CXXRTL_ASSERT(tmp_230.valid && "out of bounds read");
	if(tmp_230.valid) {
		value<3> tmp_231 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_230.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2426_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_231;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2426_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 6
	auto tmp_232 = memory_index(value<32>{0x5u}, 0, 16);
	CXXRTL_ASSERT(tmp_232.valid && "out of bounds read");
	if(tmp_232.valid) {
		value<3> tmp_233 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_232.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2430_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_233;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2430_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 7
	auto tmp_234 = memory_index(value<32>{0x6u}, 0, 16);
	CXXRTL_ASSERT(tmp_234.valid && "out of bounds read");
	if(tmp_234.valid) {
		value<3> tmp_235 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_234.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2434_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_235;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2434_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 8
	auto tmp_236 = memory_index(value<32>{0x7u}, 0, 16);
	CXXRTL_ASSERT(tmp_236.valid && "out of bounds read");
	if(tmp_236.valid) {
		value<3> tmp_237 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_236.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2438_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_237;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2438_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 9
	auto tmp_238 = memory_index(value<32>{0x8u}, 0, 16);
	CXXRTL_ASSERT(tmp_238.valid && "out of bounds read");
	if(tmp_238.valid) {
		value<3> tmp_239 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_238.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2442_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_239;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2442_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 10
	auto tmp_240 = memory_index(value<32>{0x9u}, 0, 16);
	CXXRTL_ASSERT(tmp_240.valid && "out of bounds read");
	if(tmp_240.valid) {
		value<3> tmp_241 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_240.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2446_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_241;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2446_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 11
	auto tmp_242 = memory_index(value<32>{0xau}, 0, 16);
	CXXRTL_ASSERT(tmp_242.valid && "out of bounds read");
	if(tmp_242.valid) {
		value<3> tmp_243 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_242.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2450_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_243;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2450_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 12
	auto tmp_244 = memory_index(value<32>{0xbu}, 0, 16);
	CXXRTL_ASSERT(tmp_244.valid && "out of bounds read");
	if(tmp_244.valid) {
		value<3> tmp_245 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_244.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2454_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_245;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2454_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 13
	auto tmp_246 = memory_index(value<32>{0xcu}, 0, 16);
	CXXRTL_ASSERT(tmp_246.valid && "out of bounds read");
	if(tmp_246.valid) {
		value<3> tmp_247 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_246.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2458_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_247;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2458_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 14
	auto tmp_248 = memory_index(value<32>{0xdu}, 0, 16);
	CXXRTL_ASSERT(tmp_248.valid && "out of bounds read");
	if(tmp_248.valid) {
		value<3> tmp_249 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_248.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2462_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_249;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2462_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 15
	auto tmp_250 = memory_index(value<32>{0xeu}, 0, 16);
	CXXRTL_ASSERT(tmp_250.valid && "out of bounds read");
	if(tmp_250.valid) {
		value<3> tmp_251 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_250.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2466_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_251;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2466_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[0].f_flags read port 16
	auto tmp_252 = memory_index(value<32>{0xfu}, 0, 16);
	CXXRTL_ASSERT(tmp_252.valid && "out of bounds read");
	if(tmp_252.valid) {
		value<3> tmp_253 = memory_p_lanes_5b_0_5d__2e_f__flags[tmp_252.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2470_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = tmp_253;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2470_24__5c_lanes_5b_0_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 1
	auto tmp_254 = memory_index(value<32>{0u}, 0, 16);
	CXXRTL_ASSERT(tmp_254.valid && "out of bounds read");
	if(tmp_254.valid) {
		value<3> tmp_255 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_254.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2481_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_255;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2481_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 2
	auto tmp_256 = memory_index(value<32>{0x1u}, 0, 16);
	CXXRTL_ASSERT(tmp_256.valid && "out of bounds read");
	if(tmp_256.valid) {
		value<3> tmp_257 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_256.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2485_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_257;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2485_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 3
	auto tmp_258 = memory_index(value<32>{0x2u}, 0, 16);
	CXXRTL_ASSERT(tmp_258.valid && "out of bounds read");
	if(tmp_258.valid) {
		value<3> tmp_259 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_258.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2489_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_259;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2489_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 4
	auto tmp_260 = memory_index(value<32>{0x3u}, 0, 16);
	CXXRTL_ASSERT(tmp_260.valid && "out of bounds read");
	if(tmp_260.valid) {
		value<3> tmp_261 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_260.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2493_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_261;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2493_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 5
	auto tmp_262 = memory_index(value<32>{0x4u}, 0, 16);
	CXXRTL_ASSERT(tmp_262.valid && "out of bounds read");
	if(tmp_262.valid) {
		value<3> tmp_263 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_262.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2497_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_263;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2497_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 6
	auto tmp_264 = memory_index(value<32>{0x5u}, 0, 16);
	CXXRTL_ASSERT(tmp_264.valid && "out of bounds read");
	if(tmp_264.valid) {
		value<3> tmp_265 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_264.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2501_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_265;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2501_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 7
	auto tmp_266 = memory_index(value<32>{0x6u}, 0, 16);
	CXXRTL_ASSERT(tmp_266.valid && "out of bounds read");
	if(tmp_266.valid) {
		value<3> tmp_267 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_266.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2505_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_267;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2505_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 8
	auto tmp_268 = memory_index(value<32>{0x7u}, 0, 16);
	CXXRTL_ASSERT(tmp_268.valid && "out of bounds read");
	if(tmp_268.valid) {
		value<3> tmp_269 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_268.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2509_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_269;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2509_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 9
	auto tmp_270 = memory_index(value<32>{0x8u}, 0, 16);
	CXXRTL_ASSERT(tmp_270.valid && "out of bounds read");
	if(tmp_270.valid) {
		value<3> tmp_271 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_270.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2513_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_271;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2513_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 10
	auto tmp_272 = memory_index(value<32>{0x9u}, 0, 16);
	CXXRTL_ASSERT(tmp_272.valid && "out of bounds read");
	if(tmp_272.valid) {
		value<3> tmp_273 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_272.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2517_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_273;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2517_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 11
	auto tmp_274 = memory_index(value<32>{0xau}, 0, 16);
	CXXRTL_ASSERT(tmp_274.valid && "out of bounds read");
	if(tmp_274.valid) {
		value<3> tmp_275 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_274.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2521_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_275;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2521_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 12
	auto tmp_276 = memory_index(value<32>{0xbu}, 0, 16);
	CXXRTL_ASSERT(tmp_276.valid && "out of bounds read");
	if(tmp_276.valid) {
		value<3> tmp_277 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_276.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2525_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_277;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2525_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 13
	auto tmp_278 = memory_index(value<32>{0xcu}, 0, 16);
	CXXRTL_ASSERT(tmp_278.valid && "out of bounds read");
	if(tmp_278.valid) {
		value<3> tmp_279 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_278.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2529_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_279;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2529_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 14
	auto tmp_280 = memory_index(value<32>{0xdu}, 0, 16);
	CXXRTL_ASSERT(tmp_280.valid && "out of bounds read");
	if(tmp_280.valid) {
		value<3> tmp_281 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_280.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2533_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_281;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2533_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 15
	auto tmp_282 = memory_index(value<32>{0xeu}, 0, 16);
	CXXRTL_ASSERT(tmp_282.valid && "out of bounds read");
	if(tmp_282.valid) {
		value<3> tmp_283 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_282.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2537_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_283;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2537_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:592.60-592.67
	// memory \lanes[1].f_flags read port 16
	auto tmp_284 = memory_index(value<32>{0xfu}, 0, 16);
	CXXRTL_ASSERT(tmp_284.valid && "out of bounds read");
	if(tmp_284.valid) {
		value<3> tmp_285 = memory_p_lanes_5b_1_5d__2e_f__flags[tmp_284.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2541_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = tmp_285;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2541_24__5c_lanes_5b_1_5d__2e_f__flags__DATA = value<3> {};
	}
	// connection
	i_mem2reg__rd_24__5c_lane__fault__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_616_24_1908__ADDR = p_scan__lane.curr.slice<0>().val();
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 0
	auto tmp_286 = memory_index(value<32>{0u}, 0, 16);
	CXXRTL_ASSERT(tmp_286.valid && "out of bounds read");
	if(tmp_286.valid) {
		value<15> tmp_287 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_286.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2412_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_287;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2412_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 1
	auto tmp_288 = memory_index(value<32>{0x1u}, 0, 16);
	CXXRTL_ASSERT(tmp_288.valid && "out of bounds read");
	if(tmp_288.valid) {
		value<15> tmp_289 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_288.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2416_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_289;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2416_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 2
	auto tmp_290 = memory_index(value<32>{0x2u}, 0, 16);
	CXXRTL_ASSERT(tmp_290.valid && "out of bounds read");
	if(tmp_290.valid) {
		value<15> tmp_291 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_290.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2420_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_291;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2420_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 3
	auto tmp_292 = memory_index(value<32>{0x3u}, 0, 16);
	CXXRTL_ASSERT(tmp_292.valid && "out of bounds read");
	if(tmp_292.valid) {
		value<15> tmp_293 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_292.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2424_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_293;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2424_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 4
	auto tmp_294 = memory_index(value<32>{0x4u}, 0, 16);
	CXXRTL_ASSERT(tmp_294.valid && "out of bounds read");
	if(tmp_294.valid) {
		value<15> tmp_295 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_294.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2428_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_295;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2428_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 5
	auto tmp_296 = memory_index(value<32>{0x5u}, 0, 16);
	CXXRTL_ASSERT(tmp_296.valid && "out of bounds read");
	if(tmp_296.valid) {
		value<15> tmp_297 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_296.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2432_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_297;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2432_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 6
	auto tmp_298 = memory_index(value<32>{0x6u}, 0, 16);
	CXXRTL_ASSERT(tmp_298.valid && "out of bounds read");
	if(tmp_298.valid) {
		value<15> tmp_299 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_298.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2436_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_299;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2436_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 7
	auto tmp_300 = memory_index(value<32>{0x7u}, 0, 16);
	CXXRTL_ASSERT(tmp_300.valid && "out of bounds read");
	if(tmp_300.valid) {
		value<15> tmp_301 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_300.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2440_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_301;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2440_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 8
	auto tmp_302 = memory_index(value<32>{0x8u}, 0, 16);
	CXXRTL_ASSERT(tmp_302.valid && "out of bounds read");
	if(tmp_302.valid) {
		value<15> tmp_303 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_302.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2444_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_303;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2444_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 9
	auto tmp_304 = memory_index(value<32>{0x9u}, 0, 16);
	CXXRTL_ASSERT(tmp_304.valid && "out of bounds read");
	if(tmp_304.valid) {
		value<15> tmp_305 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_304.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2448_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_305;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2448_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 10
	auto tmp_306 = memory_index(value<32>{0xau}, 0, 16);
	CXXRTL_ASSERT(tmp_306.valid && "out of bounds read");
	if(tmp_306.valid) {
		value<15> tmp_307 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_306.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2452_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_307;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2452_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 11
	auto tmp_308 = memory_index(value<32>{0xbu}, 0, 16);
	CXXRTL_ASSERT(tmp_308.valid && "out of bounds read");
	if(tmp_308.valid) {
		value<15> tmp_309 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_308.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2456_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_309;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2456_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 12
	auto tmp_310 = memory_index(value<32>{0xcu}, 0, 16);
	CXXRTL_ASSERT(tmp_310.valid && "out of bounds read");
	if(tmp_310.valid) {
		value<15> tmp_311 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_310.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2460_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_311;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2460_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 13
	auto tmp_312 = memory_index(value<32>{0xdu}, 0, 16);
	CXXRTL_ASSERT(tmp_312.valid && "out of bounds read");
	if(tmp_312.valid) {
		value<15> tmp_313 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_312.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2464_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_313;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2464_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 14
	auto tmp_314 = memory_index(value<32>{0xeu}, 0, 16);
	CXXRTL_ASSERT(tmp_314.valid && "out of bounds read");
	if(tmp_314.valid) {
		value<15> tmp_315 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_314.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2468_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_315;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2468_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[0].f_pc read port 15
	auto tmp_316 = memory_index(value<32>{0xfu}, 0, 16);
	CXXRTL_ASSERT(tmp_316.valid && "out of bounds read");
	if(tmp_316.valid) {
		value<15> tmp_317 = memory_p_lanes_5b_0_5d__2e_f__pc[tmp_316.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2472_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = tmp_317;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2472_24__5c_lanes_5b_0_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 0
	auto tmp_318 = memory_index(value<32>{0u}, 0, 16);
	CXXRTL_ASSERT(tmp_318.valid && "out of bounds read");
	if(tmp_318.valid) {
		value<15> tmp_319 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_318.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2483_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_319;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2483_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 1
	auto tmp_320 = memory_index(value<32>{0x1u}, 0, 16);
	CXXRTL_ASSERT(tmp_320.valid && "out of bounds read");
	if(tmp_320.valid) {
		value<15> tmp_321 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_320.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2487_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_321;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2487_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 2
	auto tmp_322 = memory_index(value<32>{0x2u}, 0, 16);
	CXXRTL_ASSERT(tmp_322.valid && "out of bounds read");
	if(tmp_322.valid) {
		value<15> tmp_323 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_322.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2491_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_323;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2491_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 3
	auto tmp_324 = memory_index(value<32>{0x3u}, 0, 16);
	CXXRTL_ASSERT(tmp_324.valid && "out of bounds read");
	if(tmp_324.valid) {
		value<15> tmp_325 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_324.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2495_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_325;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2495_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 4
	auto tmp_326 = memory_index(value<32>{0x4u}, 0, 16);
	CXXRTL_ASSERT(tmp_326.valid && "out of bounds read");
	if(tmp_326.valid) {
		value<15> tmp_327 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_326.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2499_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_327;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2499_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 5
	auto tmp_328 = memory_index(value<32>{0x5u}, 0, 16);
	CXXRTL_ASSERT(tmp_328.valid && "out of bounds read");
	if(tmp_328.valid) {
		value<15> tmp_329 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_328.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2503_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_329;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2503_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 6
	auto tmp_330 = memory_index(value<32>{0x6u}, 0, 16);
	CXXRTL_ASSERT(tmp_330.valid && "out of bounds read");
	if(tmp_330.valid) {
		value<15> tmp_331 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_330.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2507_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_331;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2507_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 7
	auto tmp_332 = memory_index(value<32>{0x7u}, 0, 16);
	CXXRTL_ASSERT(tmp_332.valid && "out of bounds read");
	if(tmp_332.valid) {
		value<15> tmp_333 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_332.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2511_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_333;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2511_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 8
	auto tmp_334 = memory_index(value<32>{0x8u}, 0, 16);
	CXXRTL_ASSERT(tmp_334.valid && "out of bounds read");
	if(tmp_334.valid) {
		value<15> tmp_335 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_334.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2515_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_335;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2515_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 9
	auto tmp_336 = memory_index(value<32>{0x9u}, 0, 16);
	CXXRTL_ASSERT(tmp_336.valid && "out of bounds read");
	if(tmp_336.valid) {
		value<15> tmp_337 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_336.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2519_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_337;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2519_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 10
	auto tmp_338 = memory_index(value<32>{0xau}, 0, 16);
	CXXRTL_ASSERT(tmp_338.valid && "out of bounds read");
	if(tmp_338.valid) {
		value<15> tmp_339 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_338.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2523_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_339;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2523_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 11
	auto tmp_340 = memory_index(value<32>{0xbu}, 0, 16);
	CXXRTL_ASSERT(tmp_340.valid && "out of bounds read");
	if(tmp_340.valid) {
		value<15> tmp_341 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_340.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2527_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_341;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2527_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 12
	auto tmp_342 = memory_index(value<32>{0xcu}, 0, 16);
	CXXRTL_ASSERT(tmp_342.valid && "out of bounds read");
	if(tmp_342.valid) {
		value<15> tmp_343 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_342.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2531_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_343;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2531_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 13
	auto tmp_344 = memory_index(value<32>{0xdu}, 0, 16);
	CXXRTL_ASSERT(tmp_344.valid && "out of bounds read");
	if(tmp_344.valid) {
		value<15> tmp_345 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_344.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2535_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_345;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2535_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 14
	auto tmp_346 = memory_index(value<32>{0xeu}, 0, 16);
	CXXRTL_ASSERT(tmp_346.valid && "out of bounds read");
	if(tmp_346.valid) {
		value<15> tmp_347 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_346.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2539_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_347;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2539_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:593.60-593.64
	// memory \lanes[1].f_pc read port 15
	auto tmp_348 = memory_index(value<32>{0xfu}, 0, 16);
	CXXRTL_ASSERT(tmp_348.valid && "out of bounds read");
	if(tmp_348.valid) {
		value<15> tmp_349 = memory_p_lanes_5b_1_5d__2e_f__pc[tmp_348.index];
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2543_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = tmp_349;
	} else {
		i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2543_24__5c_lanes_5b_1_5d__2e_f__pc__DATA = value<15> {};
	}
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<2,0>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2410_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<5,3>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2414_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<8,6>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2418_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<11,9>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2422_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<14,12>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2426_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<17,15>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2430_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<20,18>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2434_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<23,21>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2438_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<26,24>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2442_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<29,27>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2446_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<32,30>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2450_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<35,33>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2454_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<38,36>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2458_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<41,39>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2462_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<44,42>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2466_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_0_5d_.slice<47,45>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2470_24__5c_lanes_5b_0_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<2,0>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2481_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<5,3>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2485_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<8,6>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2489_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<11,9>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2493_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<14,12>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2497_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<17,15>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2501_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<20,18>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2505_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<23,21>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2509_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<26,24>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2513_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<29,27>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2517_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<32,30>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2521_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<35,33>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2525_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<38,36>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2529_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<41,39>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2533_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<44,42>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2537_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__flags_5b_1_5d_.slice<47,45>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_592_24_memrd_24_2541_24__5c_lanes_5b_1_5d__2e_f__flags__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<14,0>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2412_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<29,15>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2416_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<44,30>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2420_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<59,45>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2424_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<74,60>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2428_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<89,75>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2432_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<104,90>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2436_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<119,105>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2440_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<134,120>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2444_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<149,135>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2448_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<164,150>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2452_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<179,165>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2456_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<194,180>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2460_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<209,195>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2464_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<224,210>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2468_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_0_5d_.slice<239,225>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2472_24__5c_lanes_5b_0_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<14,0>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2483_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<29,15>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2487_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<44,30>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2491_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<59,45>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2495_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<74,60>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2499_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<89,75>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2503_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<104,90>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2507_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<119,105>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2511_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<134,120>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2515_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<149,135>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2519_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<164,150>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2523_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<179,165>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2527_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<194,180>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2531_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<209,195>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2535_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<224,210>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2539_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// connection
	p_lane__fault__pc_5b_1_5d_.slice<239,225>() = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_593_24_memrd_24_2543_24__5c_lanes_5b_1_5d__2e_f__pc__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:406.34-406.68
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:406$logic_and$1988
	p_commit__we = logic_and<1>(p_commit, p_dest__ok__pipe.curr.slice<16>().val());
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2102 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$lt$2101 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2100 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$eq$2099 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2098 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_not$2097
	p_lanes_5b_0_5d__2e_host__load__ok = logic_and<1>(logic_and<1>(logic_and<1>(logic_not<1>(p_core__busy), p_load), logic_not<1>(p_lane)), lt_uu<1>(p_hostaddr.slice<12,4>().val(), value<9>{0x150u}));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2246 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$lt$2245 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2244 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$eq$2243 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2242 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_not$2241
	p_lanes_5b_1_5d__2e_host__load__ok = logic_and<1>(logic_and<1>(logic_and<1>(logic_not<1>(p_core__busy), p_load), eq_uu<1>(p_lane, value<8>{0x1u})), lt_uu<1>(p_hostaddr.slice<12,4>().val(), value<9>{0x150u}));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:614$shiftx$2030 $procmux$3441 $procmux$3443_CMP0
	p_cur__seen = shiftx_uu<1>((i_mem2reg__rd_24__5c_lane__fault__seen_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_614_24_1906__ADDR ? p_lanes_5b_1_5d__2e_f__seen.curr : (not_u<1>(i_mem2reg__rd_24__5c_lane__fault__seen_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_614_24_1906__ADDR) ? p_lanes_5b_0_5d__2e_f__seen.curr : value<16>{0u})), p_scan__ctx.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:540.33-540.50
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:540$ternary$2407
	p_readout_5b_0_5d_ = (p_lanes_5b_0_5d__2e_parity1.curr ? p_lanes_5b_0_5d__2e_a1.curr : p_lanes_5b_0_5d__2e_a0.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:540.33-540.50
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:540$ternary$2478
	p_readout_5b_1_5d_ = (p_lanes_5b_1_5d__2e_parity1.curr ? p_lanes_5b_1_5d__2e_a1.curr : p_lanes_5b_1_5d__2e_a0.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:489.35-489.78
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:489$ternary$2022
	p_write__parity = (p_commit__we ? p_dst__ctx_5b_16_5d_.curr.slice<0>().val() : p_hostaddr.slice<0>().val());
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2076 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2075
	p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1884_2e__24_result = add_uu<12>(add_uu<12>(p_hostaddr.slice<12,4>().concat(value<3>{0u}).val(), value<1>{0u}.concat(p_hostaddr.slice<12,4>()).concat(value<2>{0u}).val()), value<9>{0u}.concat(p_hostaddr.slice<3,1>()).val());
	// connection
	i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR = p_bank__sel0.curr;
	// cells \prog_banks[0].u_pbank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2050 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$eq$2049 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2048 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_not$2047
	// cells \prog_banks[1].u_pbank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2054 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$eq$2053 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2052 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_not$2051
	// cells \prog_banks[2].u_pbank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2058 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$eq$2057 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2056 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_not$2055
	// cells \prog_banks[3].u_pbank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2062 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$eq$2061 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2060 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_not$2059
	// cells \prog_banks[4].u_pbank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2066 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$eq$2065 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_and$2064 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:367$logic_not$2063
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:512$logic_or$2103 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2102 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$lt$2101 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2100 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$eq$2099 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2098 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_not$2097
	p_lanes_5b_0_5d__2e_writegate = logic_or<1>(p_commit__we, p_lanes_5b_0_5d__2e_host__load__ok);
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2086 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2085
	p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1885_2e__24_result = add_uu<12>(add_uu<12>(p_op.curr.slice<17,9>().concat(value<3>{0u}).val(), value<1>{0u}.concat(p_op.curr.slice<17,9>()).concat(value<2>{0u}).val()), value<8>{0u}.concat(p_ctx.curr.slice<4,1>()).val());
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:512$logic_or$2247 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2246 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$lt$2245 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2244 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$eq$2243 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_and$2242 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511$logic_not$2241
	p_lanes_5b_1_5d__2e_writegate = logic_or<1>(p_commit__we, p_lanes_5b_1_5d__2e_host__load__ok);
	// connection
	p_prog__q_5b_0_5d_ = i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1866;
	// connection
	p_prog__q_5b_1_5d_ = i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1870;
	// connection
	p_prog__q_5b_2_5d_ = i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1874;
	// connection
	p_prog__q_5b_3_5d_ = i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1878;
	// connection
	p_prog__q_5b_4_5d_ = i_indirect_24__5c_q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_365_24_1882;
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2096 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2095
	p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1886_2e__24_result = add_uu<12>(add_uu<12>(p_op.curr.slice<8,0>().concat(value<3>{0u}).val(), value<1>{0u}.concat(p_op.curr.slice<8,0>()).concat(value<2>{0u}).val()), value<8>{0u}.concat(p_ctx.curr.slice<4,1>()).val());
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513.40-513.65
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513$ternary$2104
	p_lanes_5b_0_5d__2e_wd = (p_commit__we ? p_lanes_5b_0_5d__2e_wb.curr : p_hostdata);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:488.35-488.78
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:488$ternary$2021
	p_write__bank__addr = (p_commit__we ? p_dst__addr_5b_16_5d_.curr : p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1884_2e__24_result);
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:484$ternary$2019 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2086 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:382$add$2085
	p_left__bank__addr = (p_en.curr ? p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1885_2e__24_result : p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1884_2e__24_result);
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513.40-513.65
	// cell $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513$ternary$2248
	p_lanes_5b_1_5d__2e_wd = (p_commit__we ? p_lanes_5b_1_5d__2e_wb.curr : p_hostdata);
	// cells \lanes[0].banks[0].bank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$logic_and$2106 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$eq$2105
	// cells \lanes[0].banks[1].bank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$logic_and$2108
	// cells \lanes[1].banks[0].bank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$logic_and$2250 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$eq$2249
	// cells \lanes[1].banks[1].bank $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:518$logic_and$2252
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:548.34-556.14
	// cell \lanes[1].math
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:548.34-556.14
	// cell \lanes[0].math
	// connection
	p_lanes_5b_0_5d__2e_qa_5b_0_5d_ = i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1888;
	// connection
	p_lanes_5b_0_5d__2e_qa_5b_1_5d_ = i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1891;
	// connection
	p_lanes_5b_0_5d__2e_qb_5b_0_5d_ = i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1889;
	// connection
	p_lanes_5b_0_5d__2e_qb_5b_1_5d_ = i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1892;
	// connection
	p_lanes_5b_1_5d__2e_qa_5b_0_5d_ = i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1895;
	// connection
	p_lanes_5b_1_5d__2e_qa_5b_1_5d_ = i_indirect_24__5c_qa_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1898;
	// connection
	p_lanes_5b_1_5d__2e_qb_5b_0_5d_ = i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1896;
	// connection
	p_lanes_5b_1_5d__2e_qb_5b_1_5d_ = i_indirect_24__5c_qb_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_516_24_1899;
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:616$shiftx$2036 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:616$add$2035 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:616$mul$2034 $procmux$3435 $procmux$3437_CMP0
	p_cur__pc = shiftx_us<15>((i_mem2reg__rd_24__5c_lane__fault__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_616_24_1908__ADDR ? p_lane__fault__pc_5b_1_5d_ : (not_u<1>(i_mem2reg__rd_24__5c_lane__fault__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_616_24_1908__ADDR) ? p_lane__fault__pc_5b_0_5d_ : value<240>{0u,0u,0u,0u,0u,0u,0u,0u})), add_uu<32>(mul_uu<32>(p_scan__ctx.curr, value<32>{0xfu}), value<32>{0u}));
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:615$shiftx$2033 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:615$add$2032 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:615$mul$2031 $procmux$3438 $procmux$3440_CMP0
	p_cur__flags = shiftx_us<3>((i_mem2reg__rd_24__5c_lane__fault__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_615_24_1907__ADDR ? p_lane__fault__flags_5b_1_5d_ : (not_u<1>(i_mem2reg__rd_24__5c_lane__fault__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_615_24_1907__ADDR) ? p_lane__fault__flags_5b_0_5d_ : value<48>{0u,0u})), add_uu<32>(mul_uu<32>(p_scan__ctx.curr, value<32>{0x3u}), value<32>{0u}));
	// connection
	p_left__parity = (p_en.curr ? p_ctx.curr.slice<0>().val() : p_hostaddr.slice<0>().val());
	// cells $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:415$ternary$1992 $hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:415$lt$1991 $procmux$3445 $procmux$3446_CMP0 $procmux$3447_CMP0 $procmux$3448_CMP0 $procmux$3449_CMP0 $procmux$3450_CMP0
	p_fetched__op = (lt_uu<1>(p_bank__sel0.curr, value<3>{0x5u}) ? (eq_uu<1>(i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR, value<3>{0x4u}) ? p_prog__q_5b_4_5d_ : (eq_uu<1>(i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR, value<3>{0x3u}) ? p_prog__q_5b_3_5d_ : (eq_uu<1>(i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR, value<3>{0x2u}) ? p_prog__q_5b_2_5d_ : (eq_uu<1>(i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR, value<3>{0x1u}) ? p_prog__q_5b_1_5d_ : (logic_not<1>(i_mem2reg__rd_24__5c_prog__q_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_415_24_1904__ADDR) ? p_prog__q_5b_0_5d_ : value<27>{0u}))))) : value<27>{0u});
}

CXXRTL_EXTREMELY_COLD
void i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "champion_cluster_slr", metadata_map({
			{ "dynports", INT64_C(1) },
			{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:319.1-660.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		items->add(path, "lookahead\\lanes[1].f_seen$2258", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580.25-580.31\000", i_lookahead_5c_lanes_5b_1_5d__2e_f__seen_24_2258, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "lookahead\\lanes[0].f_seen$2114", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580.25-580.31\000", i_lookahead_5c_lanes_5b_0_5d__2e_f__seen_24_2114, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584$1978_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584$1978_DATA", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584$1978_ADDR", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1978__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582$1977_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582$1977_DATA", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582$1977_ADDR", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1977__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581$1976_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581$1976_DATA", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581$1976_ADDR", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1976__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1975_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1975__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1974_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1974__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1973_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1973__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1972_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1972__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1971_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1971__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1970_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1970__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1969_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1969__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1968_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1968__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1967_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1967__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1966_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1966__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1965_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1965__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1964_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1964__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1963_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1963__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1962_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1962__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1961_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1961__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1960_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1960__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1959_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1959__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1958_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1958__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1957_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1957__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1956_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1956__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1955_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1955__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1954_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1954__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1953_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1953__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1952_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1952__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1951_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1951__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1950_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1950__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1949_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1949__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1948_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1948__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1947_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1947__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1946_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1946__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1945_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1945__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[1].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1944_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_1_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1944__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584$1943_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584$1943_DATA", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584$1943_ADDR", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:584.25-584.82\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_584_24_1943__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582$1942_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582$1942_DATA", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582$1942_ADDR", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:582.25-582.57\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_582_24_1942__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581$1941_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581$1941_DATA", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581$1941_ADDR", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:581.25-581.63\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_581_24_1941__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1940_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1940__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1939_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1939__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1938_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1938__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1937_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1937__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1936_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1936__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1935_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1935__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1934_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1934__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1933_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1933__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1932_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1932__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1931_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1931__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1930_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1930__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1929_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1929__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1928_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1928__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1927_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1927__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1926_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1926__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1925_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1925__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1924_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1924__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1923_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1923__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1922_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1922__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1921_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1921__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1920_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1920__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1919_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1919__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1918_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1918__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1917_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1917__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1916_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1916__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1915_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1915__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1914_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1914__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1913_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1913__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1912_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1912__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1911_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1911__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_pc$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576$1910_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:576.25-576.48\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__pc_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_576_24_1910__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "memwr$\\lanes[0].f_flags$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575$1909_EN", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:575.25-575.47\000", i_memwr_24__5c_lanes_5b_0_5d__2e_f__flags_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_575_24_1909__EN, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "mem2reg_rd$\\readout$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:602$1905_DATA", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:602.26-602.33\000", i_mem2reg__rd_24__5c_readout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_602_24_1905__DATA, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "mem2reg_rd$\\readout$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:602$1905_ADDR", "single_bit_vector\000u\000\000\000\000\000\000\000\001nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:602.26-602.33\000", i_mem2reg__rd_24__5c_readout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_602_24_1905__ADDR, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].qb[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:505.25-505.27\000", debug_eval_outline, p_lanes_5b_1_5d__2e_qb_5b_1_5d_);
		items->add(path, "lanes[1].qb[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:505.25-505.27\000", debug_eval_outline, p_lanes_5b_1_5d__2e_qb_5b_0_5d_);
		items->add(path, "lanes[1].qa[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:504.25-504.27\000", debug_eval_outline, p_lanes_5b_1_5d__2e_qa_5b_1_5d_);
		items->add(path, "lanes[1].qa[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:504.25-504.27\000", debug_eval_outline, p_lanes_5b_1_5d__2e_qa_5b_0_5d_);
		items->add(path, "lanes[0].qb[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:505.25-505.27\000", debug_eval_outline, p_lanes_5b_0_5d__2e_qb_5b_1_5d_);
		items->add(path, "lanes[0].qb[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:505.25-505.27\000", debug_eval_outline, p_lanes_5b_0_5d__2e_qb_5b_0_5d_);
		items->add(path, "lanes[0].qa[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:504.25-504.27\000", debug_eval_outline, p_lanes_5b_0_5d__2e_qa_5b_1_5d_);
		items->add(path, "lanes[0].qa[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:504.25-504.27\000", debug_eval_outline, p_lanes_5b_0_5d__2e_qa_5b_0_5d_);
		items->add(path, "lane_fault_pc[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:499.22-499.35\000", debug_eval_outline, p_lane__fault__pc_5b_1_5d_);
		items->add(path, "lane_fault_pc[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:499.22-499.35\000", debug_eval_outline, p_lane__fault__pc_5b_0_5d_);
		items->add(path, "lane_fault_flags[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:498.22-498.38\000", debug_eval_outline, p_lane__fault__flags_5b_1_5d_);
		items->add(path, "lane_fault_flags[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:498.22-498.38\000", debug_eval_outline, p_lane__fault__flags_5b_0_5d_);
		items->add(path, "lane_fault_seen[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:497.22-497.37\000", debug_alias(), p_lanes_5b_1_5d__2e_f__seen);
		items->add(path, "lane_fault_seen[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:497.22-497.37\000", debug_alias(), p_lanes_5b_0_5d__2e_f__seen);
		items->add(path, "readout[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:491.17-491.24\000", debug_eval_outline, p_readout_5b_1_5d_);
		items->add(path, "readout[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:491.17-491.24\000", debug_eval_outline, p_readout_5b_0_5d_);
		items->add(path, "pc_pipe[16]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_16_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[15]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_15_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[14]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_14_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[13]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_13_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[12]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_12_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[11]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_11_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[10]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_10_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[9]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_9_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[8]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_8_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[7]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_7_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[6]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_6_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[5]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_5_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[4]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_4_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[3]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_3_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[2]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_2_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_1_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc_pipe[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:397.16-397.23\000", p_pc__pipe_5b_0_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[16]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_16_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[15]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_15_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[14]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_14_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[13]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_13_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[12]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_12_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[11]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_11_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[10]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_10_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[9]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_9_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[8]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_8_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[7]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_7_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[6]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_6_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[5]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_5_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[4]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_4_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[3]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_3_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[2]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_2_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_1_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_ctx[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:396.16-396.23\000", p_dst__ctx_5b_0_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[16]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_16_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[15]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_15_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[14]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_14_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[13]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_13_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[12]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_12_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[11]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_11_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[10]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_10_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[9]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_9_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[8]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_8_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[7]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_7_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[6]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_6_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[5]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_5_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[4]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_4_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[3]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_3_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[2]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_2_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_1_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "dst_addr[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:395.16-395.24\000", p_dst__addr_5b_0_5d_, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "prog_q[4]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:361.17-361.23\000", debug_eval_outline, p_prog__q_5b_4_5d_);
		items->add(path, "prog_q[3]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:361.17-361.23\000", debug_eval_outline, p_prog__q_5b_3_5d_);
		items->add(path, "prog_q[2]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:361.17-361.23\000", debug_eval_outline, p_prog__q_5b_2_5d_);
		items->add(path, "prog_q[1]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:361.17-361.23\000", debug_eval_outline, p_prog__q_5b_1_5d_);
		items->add(path, "prog_q[0]", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:361.17-361.23\000", debug_eval_outline, p_prog__q_5b_0_5d_);
		static const value<12> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1903_2e_s__ext = value<12>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:486$1903.s_ext", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:379.21-379.26\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1903_2e_s__ext);
		static const value<5> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1903_2e_ctx__idx = value<5>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:486$1903.ctx_idx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:378.21-378.28\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1903_2e_ctx__idx);
		static const value<9> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1903_2e_slot__idx = value<9>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:486$1903.slot_idx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:377.21-377.29\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1903_2e_slot__idx);
		static const value<12> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1903_2e__24_result = value<12>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:486$1903.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1903_2e__24_result);
		static const value<12> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1902_2e_s__ext = value<12>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:484$1902.s_ext", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:379.21-379.26\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1902_2e_s__ext);
		static const value<5> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1902_2e_ctx__idx = value<5>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:484$1902.ctx_idx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:378.21-378.28\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1902_2e_ctx__idx);
		static const value<9> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1902_2e_slot__idx = value<9>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:484$1902.slot_idx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:377.21-377.29\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1902_2e_slot__idx);
		static const value<12> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1902_2e__24_result = value<12>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:484$1902.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1902_2e__24_result);
		static const value<12> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1901_2e_s__ext = value<12>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:483$1901.s_ext", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:379.21-379.26\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1901_2e_s__ext);
		static const value<5> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1901_2e_ctx__idx = value<5>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:483$1901.ctx_idx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:378.21-378.28\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1901_2e_ctx__idx);
		static const value<9> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1901_2e_slot__idx = value<9>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:483$1901.slot_idx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:377.21-377.29\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1901_2e_slot__idx);
		static const value<12> const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1901_2e__24_result = value<12>{0u};
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:483$1901.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35\000", const_p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1901_2e__24_result);
		items->add(path, "bitselwrite$pos$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$1900", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580.25-580.55\000", i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_580_24_1900, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].c_idx", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:569.21-569.26\000", p_lanes_5b_1_5d__2e_c__idx, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].f_seen", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:566.24-566.30\000", p_lanes_5b_1_5d__2e_f__seen, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].b", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:542.27-542.28\000", p_lanes_5b_1_5d__2e_b, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].a", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:542.24-542.25\000", p_lanes_5b_1_5d__2e_a, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].b1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.36-529.38\000", p_lanes_5b_1_5d__2e_b1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].b0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.32-529.34\000", p_lanes_5b_1_5d__2e_b0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].a1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.28-529.30\000", p_lanes_5b_1_5d__2e_a1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].a0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.24-529.26\000", p_lanes_5b_1_5d__2e_a0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].parity1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:528.32-528.39\000", p_lanes_5b_1_5d__2e_parity1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].parity", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:528.24-528.30\000", p_lanes_5b_1_5d__2e_parity, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].wd", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513.25-513.27\000", debug_eval_outline, p_lanes_5b_1_5d__2e_wd);
		items->add(path, "lanes[1].writegate", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:512.25-512.34\000", debug_eval_outline, p_lanes_5b_1_5d__2e_writegate);
		items->add(path, "lanes[1].host_load_ok", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511.25-511.37\000", debug_eval_outline, p_lanes_5b_1_5d__2e_host__load__ok);
		items->add(path, "lanes[1].status", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:509.25-509.31\000", p_lanes_5b_1_5d__2e_status, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].rawflags", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:508.25-508.33\000", debug_eval_outline, p_lanes_5b_1_5d__2e_rawflags);
		items->add(path, "lanes[1].wb", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:507.25-507.27\000", p_lanes_5b_1_5d__2e_wb, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[1].y", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:506.25-506.26\000", debug_eval_outline, p_lanes_5b_1_5d__2e_y);
		items->add(path, "bitselwrite$pos$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580$1893", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:580.25-580.55\000", i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_580_24_1893, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].c_idx", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:569.21-569.26\000", p_lanes_5b_0_5d__2e_c__idx, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].f_seen", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:566.24-566.30\000", p_lanes_5b_0_5d__2e_f__seen, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].b", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:542.27-542.28\000", p_lanes_5b_0_5d__2e_b, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].a", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:542.24-542.25\000", p_lanes_5b_0_5d__2e_a, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].b1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.36-529.38\000", p_lanes_5b_0_5d__2e_b1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].b0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.32-529.34\000", p_lanes_5b_0_5d__2e_b0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].a1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.28-529.30\000", p_lanes_5b_0_5d__2e_a1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].a0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:529.24-529.26\000", p_lanes_5b_0_5d__2e_a0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].parity1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:528.32-528.39\000", p_lanes_5b_0_5d__2e_parity1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].parity", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:528.24-528.30\000", p_lanes_5b_0_5d__2e_parity, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].wd", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:513.25-513.27\000", debug_eval_outline, p_lanes_5b_0_5d__2e_wd);
		items->add(path, "lanes[0].writegate", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:512.25-512.34\000", debug_eval_outline, p_lanes_5b_0_5d__2e_writegate);
		items->add(path, "lanes[0].host_load_ok", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:511.25-511.37\000", debug_eval_outline, p_lanes_5b_0_5d__2e_host__load__ok);
		items->add(path, "lanes[0].status", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:509.25-509.31\000", p_lanes_5b_0_5d__2e_status, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].rawflags", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:508.25-508.33\000", debug_eval_outline, p_lanes_5b_0_5d__2e_rawflags);
		items->add(path, "lanes[0].wb", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:507.25-507.27\000", p_lanes_5b_0_5d__2e_wb, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "lanes[0].y", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:506.25-506.26\000", debug_eval_outline, p_lanes_5b_0_5d__2e_y);
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:486$1886.$result", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35\000", debug_eval_outline, p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1886_2e__24_result);
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:484$1885.$result", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35\000", debug_eval_outline, p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_484_24_1885_2e__24_result);
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:483$1884.$result", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35\000", debug_eval_outline, p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1884_2e__24_result);
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:432$1883.s_ext", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:379.21-379.26\000", p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_s__ext, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:432$1883.ctx_idx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:378.21-378.28\000", p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_ctx__idx, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:432$1883.slot_idx", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:377.21-377.29\000", p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e_slot__idx, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slot_bank_addr$func$hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:432$1883.$result", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:376.35-376.35\000", p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_432_24_1883_2e__24_result, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "cur_pc", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:616.17-616.23\000", debug_eval_outline, p_cur__pc);
		items->add(path, "cur_flags", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:615.17-615.26\000", debug_eval_outline, p_cur__flags);
		items->add(path, "cur_seen", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:614.17-614.25\000", debug_eval_outline, p_cur__seen);
		items->add(path, "scan_lane", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:612.15-612.24\000", p_scan__lane, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "scan_ctx", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:611.15-611.23\000", p_scan__ctx, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "hostout_r", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:599.16-599.25\000", p_hostout__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "write_parity", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:489.17-489.29\000", debug_eval_outline, p_write__parity);
		items->add(path, "write_bank_addr", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:488.17-488.32\000", debug_eval_outline, p_write__bank__addr);
		items->add(path, "right_bank_addr", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:486.17-486.32\000", debug_eval_outline, p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_486_24_1886_2e__24_result);
		items->add(path, "left_parity", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:485.17-485.28\000", debug_eval_outline, p_left__parity);
		items->add(path, "left_bank_addr", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:484.17-484.31\000", debug_eval_outline, p_left__bank__addr);
		items->add(path, "host_bank_addr", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:483.17-483.31\000", debug_eval_outline, p_slot__bank__addr_24_func_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_champion__cluster__slr_2e_v_3a_483_24_1884_2e__24_result);
		items->add(path, "i", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:417.13-417.14\000", p_i, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "fetched_op", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:415.17-415.27\000", debug_eval_outline, p_fetched__op);
		items->add(path, "any_fault_lane", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:413.24-413.38\000", debug_eval_outline, p_any__fault__lane);
		items->add(path, "underflow", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:412.41-412.50\000", debug_eval_outline, p_underflow);
		items->add(path, "overflow", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:412.31-412.39\000", debug_eval_outline, p_overflow);
		items->add(path, "gate0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:412.24-412.29\000", debug_eval_outline, p_gate0);
		items->add(path, "completed_pc", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:410.17-410.29\000", debug_alias(), p_pc__pipe_5b_16_5d_);
		items->add(path, "completed_ctx", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:409.17-409.30\000", debug_eval_outline, p_completed__ctx);
		items->add(path, "completed_ctx5", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:408.17-408.31\000", debug_alias(), p_dst__ctx_5b_16_5d_);
		items->add(path, "completed_bank", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:407.17-407.31\000", debug_alias(), p_dst__addr_5b_16_5d_);
		items->add(path, "commit_we", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:406.17-406.26\000", debug_eval_outline, p_commit__we);
		items->add(path, "commit", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:405.17-405.23\000", debug_eval_outline, p_commit);
		items->add(path, "core_busy_d", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:402.9-402.20\000", p_core__busy__d, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "core_busy", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:399.10-399.19\000", debug_eval_outline, p_core__busy);
		items->add(path, "dest_ok_pipe", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:394.24-394.36\000", p_dest__ok__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "active_pipe", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:393.24-393.35\000", p_active__pipe, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "valid", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:392.24-392.29\000", p_valid, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "en", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:391.35-391.37\000", p_en, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "en0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:391.30-391.33\000", p_en0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "enf", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:391.25-391.28\000", p_enf, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "running", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:391.16-391.23\000", p_running, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "op", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:390.16-390.18\000", p_op, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "bank_sel0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:389.27-389.36\000", p_bank__sel0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "bank_self", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:389.16-389.25\000", p_bank__self, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc1", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:388.26-388.29\000", p_pc1, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:388.21-388.24\000", p_pc0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pcf", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:388.16-388.19\000", p_pcf, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ctx", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:387.35-387.38\000", p_ctx, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ctx0", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:387.29-387.33\000", p_ctx0, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ctxf", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:387.23-387.27\000", p_ctxf, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "phase", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:387.16-387.21\000", p_phase, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "run_length", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:386.20-386.30\000", p_run__length, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "pc", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:386.16-386.18\000", p_pc, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rep_first_pc", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:351.24-351.36\000", p_rep__first__pc, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "rep_flags", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:350.24-350.33\000", p_rep__flags, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "rep_lane", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:349.24-349.32\000", p_rep__lane, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "rep_ctx", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:348.24-348.31\000", p_rep__ctx, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "rep_valid", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:347.24-347.33\000", p_rep__valid, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "drain_done", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:346.24-346.34\000", p_drain__done, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "drain_busy", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:345.24-345.34\000", p_drain__busy, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "drain_start", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:344.24-344.35\000", p_drain__start, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "sticky", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:342.24-342.30\000", p_sticky, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "compute_done", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:341.24-341.36\000", p_compute__done, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "busy", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:340.24-340.28\000", p_busy, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "hostout", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:338.24-338.31\000", p_hostout, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "hostdata", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:337.24-337.32\000", p_hostdata, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "hostaddr", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:336.24-336.32\000", p_hostaddr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "lane", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:335.24-335.28\000", p_lane, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "load", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:334.24-334.28\000", p_load, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "ins", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:332.24-332.27\000", p_ins, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "ia", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:331.24-331.26\000", p_ia, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "iw", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:330.24-330.26\000", p_iw, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "length", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:328.24-328.30\000", p_length, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "start", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:327.24-327.29\000", p_start, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "reset", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:325.24-325.29\000", p_reset, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:324.24-324.27\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "lanes[1].f_pc", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:568.24-568.28\000", memory_p_lanes_5b_1_5d__2e_f__pc, 0);
		items->add(path, "lanes[1].f_flags", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:567.24-567.31\000", memory_p_lanes_5b_1_5d__2e_f__flags, 0);
		items->add(path, "lanes[0].f_pc", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:568.24-568.28\000", memory_p_lanes_5b_0_5d__2e_f__pc, 0);
		items->add(path, "lanes[0].f_flags", "src\000shardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:567.24-567.31\000", memory_p_lanes_5b_0_5d__2e_f__flags, 0);
	}
	cell_p_lanes_5b_1_5d__2e_math.debug_info(items, scopes, path + "lanes[1].math ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:548.34-556.14" },
	}));
	cell_p_lanes_5b_1_5d__2e_banks_5b_1_5d__2e_bank.debug_info(items, scopes, path + "lanes[1].banks[1].bank ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18" },
	}));
	cell_p_lanes_5b_1_5d__2e_banks_5b_0_5d__2e_bank.debug_info(items, scopes, path + "lanes[1].banks[0].bank ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18" },
	}));
	cell_p_lanes_5b_0_5d__2e_math.debug_info(items, scopes, path + "lanes[0].math ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:548.34-556.14" },
	}));
	cell_p_lanes_5b_0_5d__2e_banks_5b_1_5d__2e_bank.debug_info(items, scopes, path + "lanes[0].banks[1].bank ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18" },
	}));
	cell_p_lanes_5b_0_5d__2e_banks_5b_0_5d__2e_bank.debug_info(items, scopes, path + "lanes[0].banks[0].bank ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:516.44-525.18" },
	}));
	cell_p_prog__banks_5b_4_5d__2e_u__pbank.debug_info(items, scopes, path + "prog_banks[4].u_pbank ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14" },
	}));
	cell_p_prog__banks_5b_3_5d__2e_u__pbank.debug_info(items, scopes, path + "prog_banks[3].u_pbank ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14" },
	}));
	cell_p_prog__banks_5b_2_5d__2e_u__pbank.debug_info(items, scopes, path + "prog_banks[2].u_pbank ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14" },
	}));
	cell_p_prog__banks_5b_1_5d__2e_u__pbank.debug_info(items, scopes, path + "prog_banks[1].u_pbank ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14" },
	}));
	cell_p_prog__banks_5b_0_5d__2e_u__pbank.debug_info(items, scopes, path + "prog_banks[0].u_pbank ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/champion_cluster_slr.v:365.40-372.14" },
	}));
}

// \hdlname: eml_f2_champion_axi_top
// \dynports: 1
// \top: 1
// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:84.1-746.10
struct p_eml__f2__champion__axi__top : public module {
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:367.21-367.36
	wire<3> i_lookahead_5c_drain__start__vec_24_1684;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.65-483.76
	wire<30> p_slr__cluster_5b_2_5d__2e_rev__s2__rpay;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.51-483.62
	wire<30> p_slr__cluster_5b_2_5d__2e_rev__s1__rpay;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.65-482.76
	wire<1> p_slr__cluster_5b_2_5d__2e_rev__s2__rval;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.51-482.62
	wire<1> p_slr__cluster_5b_2_5d__2e_rev__s1__rval;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.65-481.76
	wire<3> p_slr__cluster_5b_2_5d__2e_rev__s2__stky;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.51-481.62
	wire<3> p_slr__cluster_5b_2_5d__2e_rev__s1__stky;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.65-480.76
	wire<32> p_slr__cluster_5b_2_5d__2e_rev__s2__hout;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.51-480.62
	wire<32> p_slr__cluster_5b_2_5d__2e_rev__s1__hout;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.65-479.77
	wire<1> p_slr__cluster_5b_2_5d__2e_rev__s2__ddone;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.51-479.63
	wire<1> p_slr__cluster_5b_2_5d__2e_rev__s1__ddone;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.65-478.76
	wire<1> p_slr__cluster_5b_2_5d__2e_rev__s2__busy;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.51-478.62
	wire<1> p_slr__cluster_5b_2_5d__2e_rev__s1__busy;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.65-406.77
	wire<32> p_slr__cluster_5b_2_5d__2e_fwd__s2__hdata;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.51-406.63
	wire<32> p_slr__cluster_5b_2_5d__2e_fwd__s1__hdata;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.65-405.77
	wire<13> p_slr__cluster_5b_2_5d__2e_fwd__s2__haddr;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.51-405.63
	wire<13> p_slr__cluster_5b_2_5d__2e_fwd__s1__haddr;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.65-404.76
	wire<8> p_slr__cluster_5b_2_5d__2e_fwd__s2__lane;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.51-404.62
	wire<8> p_slr__cluster_5b_2_5d__2e_fwd__s1__lane;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.65-403.76
	wire<1> p_slr__cluster_5b_2_5d__2e_fwd__s2__load;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.51-403.62
	wire<1> p_slr__cluster_5b_2_5d__2e_fwd__s1__load;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.65-402.75
	wire<27> p_slr__cluster_5b_2_5d__2e_fwd__s2__ins;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.51-402.61
	wire<27> p_slr__cluster_5b_2_5d__2e_fwd__s1__ins;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.65-401.74
	wire<15> p_slr__cluster_5b_2_5d__2e_fwd__s2__ia;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.51-401.60
	wire<15> p_slr__cluster_5b_2_5d__2e_fwd__s1__ia;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.65-400.74
	wire<1> p_slr__cluster_5b_2_5d__2e_fwd__s2__iw;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.51-400.60
	wire<1> p_slr__cluster_5b_2_5d__2e_fwd__s1__iw;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.65-399.75
	wire<15> p_slr__cluster_5b_2_5d__2e_fwd__s2__len;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.51-399.61
	wire<15> p_slr__cluster_5b_2_5d__2e_fwd__s1__len;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.65-398.77
	wire<1> p_slr__cluster_5b_2_5d__2e_fwd__s2__drain;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.51-398.63
	wire<1> p_slr__cluster_5b_2_5d__2e_fwd__s1__drain;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.65-397.77
	wire<1> p_slr__cluster_5b_2_5d__2e_fwd__s2__start;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.51-397.63
	wire<1> p_slr__cluster_5b_2_5d__2e_fwd__s1__start;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.65-396.75
	wire<1> p_slr__cluster_5b_2_5d__2e_fwd__s2__rst;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.51-396.61
	wire<1> p_slr__cluster_5b_2_5d__2e_fwd__s1__rst;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.65-483.76
	wire<30> p_slr__cluster_5b_1_5d__2e_rev__s2__rpay;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.51-483.62
	wire<30> p_slr__cluster_5b_1_5d__2e_rev__s1__rpay;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.65-482.76
	wire<1> p_slr__cluster_5b_1_5d__2e_rev__s2__rval;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.51-482.62
	wire<1> p_slr__cluster_5b_1_5d__2e_rev__s1__rval;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.65-481.76
	wire<3> p_slr__cluster_5b_1_5d__2e_rev__s2__stky;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.51-481.62
	wire<3> p_slr__cluster_5b_1_5d__2e_rev__s1__stky;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.65-480.76
	wire<32> p_slr__cluster_5b_1_5d__2e_rev__s2__hout;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.51-480.62
	wire<32> p_slr__cluster_5b_1_5d__2e_rev__s1__hout;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.65-479.77
	wire<1> p_slr__cluster_5b_1_5d__2e_rev__s2__ddone;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.51-479.63
	wire<1> p_slr__cluster_5b_1_5d__2e_rev__s1__ddone;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.65-478.76
	wire<1> p_slr__cluster_5b_1_5d__2e_rev__s2__busy;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.51-478.62
	wire<1> p_slr__cluster_5b_1_5d__2e_rev__s1__busy;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.65-406.77
	wire<32> p_slr__cluster_5b_1_5d__2e_fwd__s2__hdata;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.51-406.63
	wire<32> p_slr__cluster_5b_1_5d__2e_fwd__s1__hdata;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.65-405.77
	wire<13> p_slr__cluster_5b_1_5d__2e_fwd__s2__haddr;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.51-405.63
	wire<13> p_slr__cluster_5b_1_5d__2e_fwd__s1__haddr;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.65-404.76
	wire<8> p_slr__cluster_5b_1_5d__2e_fwd__s2__lane;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.51-404.62
	wire<8> p_slr__cluster_5b_1_5d__2e_fwd__s1__lane;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.65-403.76
	wire<1> p_slr__cluster_5b_1_5d__2e_fwd__s2__load;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.51-403.62
	wire<1> p_slr__cluster_5b_1_5d__2e_fwd__s1__load;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.65-402.75
	wire<27> p_slr__cluster_5b_1_5d__2e_fwd__s2__ins;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.51-402.61
	wire<27> p_slr__cluster_5b_1_5d__2e_fwd__s1__ins;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.65-401.74
	wire<15> p_slr__cluster_5b_1_5d__2e_fwd__s2__ia;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.51-401.60
	wire<15> p_slr__cluster_5b_1_5d__2e_fwd__s1__ia;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.65-400.74
	wire<1> p_slr__cluster_5b_1_5d__2e_fwd__s2__iw;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.51-400.60
	wire<1> p_slr__cluster_5b_1_5d__2e_fwd__s1__iw;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.65-399.75
	wire<15> p_slr__cluster_5b_1_5d__2e_fwd__s2__len;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.51-399.61
	wire<15> p_slr__cluster_5b_1_5d__2e_fwd__s1__len;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.65-398.77
	wire<1> p_slr__cluster_5b_1_5d__2e_fwd__s2__drain;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.51-398.63
	wire<1> p_slr__cluster_5b_1_5d__2e_fwd__s1__drain;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.65-397.77
	wire<1> p_slr__cluster_5b_1_5d__2e_fwd__s2__start;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.51-397.63
	wire<1> p_slr__cluster_5b_1_5d__2e_fwd__s1__start;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.65-396.75
	wire<1> p_slr__cluster_5b_1_5d__2e_fwd__s2__rst;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.51-396.61
	wire<1> p_slr__cluster_5b_1_5d__2e_fwd__s1__rst;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.65-483.76
	wire<30> p_slr__cluster_5b_0_5d__2e_rev__s2__rpay;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.51-483.62
	wire<30> p_slr__cluster_5b_0_5d__2e_rev__s1__rpay;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.65-482.76
	wire<1> p_slr__cluster_5b_0_5d__2e_rev__s2__rval;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.51-482.62
	wire<1> p_slr__cluster_5b_0_5d__2e_rev__s1__rval;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.65-481.76
	wire<3> p_slr__cluster_5b_0_5d__2e_rev__s2__stky;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.51-481.62
	wire<3> p_slr__cluster_5b_0_5d__2e_rev__s1__stky;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.65-480.76
	wire<32> p_slr__cluster_5b_0_5d__2e_rev__s2__hout;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.51-480.62
	wire<32> p_slr__cluster_5b_0_5d__2e_rev__s1__hout;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.65-479.77
	wire<1> p_slr__cluster_5b_0_5d__2e_rev__s2__ddone;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.51-479.63
	wire<1> p_slr__cluster_5b_0_5d__2e_rev__s1__ddone;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.65-478.76
	wire<1> p_slr__cluster_5b_0_5d__2e_rev__s2__busy;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.51-478.62
	wire<1> p_slr__cluster_5b_0_5d__2e_rev__s1__busy;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.65-406.77
	wire<32> p_slr__cluster_5b_0_5d__2e_fwd__s2__hdata;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.51-406.63
	wire<32> p_slr__cluster_5b_0_5d__2e_fwd__s1__hdata;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.65-405.77
	wire<13> p_slr__cluster_5b_0_5d__2e_fwd__s2__haddr;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.51-405.63
	wire<13> p_slr__cluster_5b_0_5d__2e_fwd__s1__haddr;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.65-404.76
	wire<8> p_slr__cluster_5b_0_5d__2e_fwd__s2__lane;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.51-404.62
	wire<8> p_slr__cluster_5b_0_5d__2e_fwd__s1__lane;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.65-403.76
	wire<1> p_slr__cluster_5b_0_5d__2e_fwd__s2__load;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.51-403.62
	wire<1> p_slr__cluster_5b_0_5d__2e_fwd__s1__load;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.65-402.75
	wire<27> p_slr__cluster_5b_0_5d__2e_fwd__s2__ins;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.51-402.61
	wire<27> p_slr__cluster_5b_0_5d__2e_fwd__s1__ins;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.65-401.74
	wire<15> p_slr__cluster_5b_0_5d__2e_fwd__s2__ia;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.51-401.60
	wire<15> p_slr__cluster_5b_0_5d__2e_fwd__s1__ia;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.65-400.74
	wire<1> p_slr__cluster_5b_0_5d__2e_fwd__s2__iw;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.51-400.60
	wire<1> p_slr__cluster_5b_0_5d__2e_fwd__s1__iw;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.65-399.75
	wire<15> p_slr__cluster_5b_0_5d__2e_fwd__s2__len;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.51-399.61
	wire<15> p_slr__cluster_5b_0_5d__2e_fwd__s1__len;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.65-398.77
	wire<1> p_slr__cluster_5b_0_5d__2e_fwd__s2__drain;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.51-398.63
	wire<1> p_slr__cluster_5b_0_5d__2e_fwd__s1__drain;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.65-397.77
	wire<1> p_slr__cluster_5b_0_5d__2e_fwd__s2__start;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.51-397.63
	wire<1> p_slr__cluster_5b_0_5d__2e_fwd__s1__start;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.65-396.75
	wire<1> p_slr__cluster_5b_0_5d__2e_fwd__s2__rst;
	// \shreg_extract: no
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.51-396.61
	wire<1> p_slr__cluster_5b_0_5d__2e_fwd__s1__rst;
	// \nosync: 1
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:367.21-367.63
	wire<8> i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_367_24_1648;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:523.16-523.25
	wire<32> p_w__latched;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:522.16-522.26
	wire<8> p_aw__latched;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:521.25-521.31
	wire<1> p_w__seen;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:521.16-521.23
	wire<1> p_aw__seen;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:520.15-520.27
	wire<4> p_strb__latched;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:517.15-517.26
	wire<4> p_rd__wait__cnt;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:516.15-516.30
	wire<6> p_rd__addr__latched;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:515.15-515.25
	wire<1> p_rd__pending;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:297.13-297.15
	wire<32> p_ci;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:265.16-265.32
	wire<1> p_ovf__unf__sticky__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:264.16-264.30
	wire<1> p_gate0__sticky__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:263.26-263.48
	wire<3> p_cluster__fault__sticky__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:262.16-262.29
	wire<64> p_cycle__count__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:261.16-261.29
	wire<1> p_done__sticky__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:260.16-260.33
	wire<1> p_start__broadcast__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:259.26-259.41
	wire<3> p_drain__start__vec;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:258.16-258.33
	wire<8> p_drain__cluster__idx;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:257.16-257.26
	wire<4> p_launch__cnt;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:256.16-256.27
	wire<3> p_batch__state;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:184.16-184.29
	wire<64> p_bypass__word__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:183.16-183.29
	wire<1> p_bypass__peek__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:162.16-162.31
	wire<1> p_peek__prefetch__d;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:161.16-161.28
	wire<1> p_peek__valid__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:160.16-160.27
	wire<64> p_peek__word__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:148.16-148.37
	wire<16> p_replay__total__pushed__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:147.16-147.37
	wire<1> p_replay__overflow__err__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:146.16-146.26
	wire<10> p_fifo__count;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:145.16-145.27
	wire<9> p_fifo__rd__ptr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:144.16-144.27
	wire<9> p_fifo__wr__ptr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:137.16-137.32
	wire<1> p_replay__pop__req__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:136.16-136.29
	wire<16> p_batch__count__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:135.28-135.40
	wire<16> p_active__epoch;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:135.16-135.26
	wire<16> p_epoch__id__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:134.16-134.28
	wire<32> p_slot__wdata__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:133.16-133.25
	wire<1> p_slot__we__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:132.16-132.30
	wire<8> p_slot__cluster__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:131.16-131.26
	wire<4> p_slot__ctx__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:130.16-130.27
	wire<9> p_slot__addr__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:129.16-129.27
	wire<8> p_slot__lane__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:128.16-128.29
	wire<27> p_instr__wdata__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:127.16-127.26
	wire<1> p_instr__we__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:126.16-126.26
	wire<32> p_instr__hi__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:125.16-125.28
	wire<15> p_instr__addr__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:124.16-124.26
	wire<15> p_prog__len__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:123.16-123.32
	wire<1> p_broadcast__prog__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:122.16-122.30
	wire<1> p_replay__clear__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:121.16-121.27
	wire<1> p_start__req__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:120.16-120.26
	wire<1> p_soft__rst__r;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:112.24-112.36
	/*input*/ value<1> p_s__axi__rready;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:111.24-111.36
	/*output*/ wire<1> p_s__axi__rvalid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:110.24-110.35
	/*output*/ wire<2> p_s__axi__rresp;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:109.24-109.35
	/*output*/ wire<32> p_s__axi__rdata;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:107.24-107.37
	/*output*/ wire<1> p_s__axi__arready;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:106.24-106.37
	/*input*/ value<1> p_s__axi__arvalid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:105.24-105.36
	/*input*/ value<8> p_s__axi__araddr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:103.24-103.36
	/*input*/ value<1> p_s__axi__bready;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:102.24-102.36
	/*output*/ wire<1> p_s__axi__bvalid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:101.24-101.35
	/*output*/ wire<2> p_s__axi__bresp;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:99.24-99.36
	/*output*/ wire<1> p_s__axi__wready;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:98.24-98.36
	/*input*/ value<1> p_s__axi__wvalid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:97.24-97.35
	/*input*/ value<4> p_s__axi__wstrb;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:96.24-96.35
	/*input*/ value<32> p_s__axi__wdata;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:94.24-94.37
	/*output*/ wire<1> p_s__axi__awready;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:93.24-93.37
	/*input*/ value<1> p_s__axi__awvalid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:92.24-92.36
	/*input*/ value<8> p_s__axi__awaddr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:90.24-90.31
	/*input*/ value<1> p_aresetn;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:89.24-89.28
	/*input*/ value<1> p_aclk;
	value<1> prev_p_aclk;
	bool posedge_p_aclk() const {
		return !prev_p_aclk.slice<0>().val() && p_aclk.slice<0>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:446.25-446.33
	/*outline*/ value<15> p_slr__cluster_5b_2_5d__2e_c__rep__pc;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:445.25-445.36
	/*outline*/ value<3> p_slr__cluster_5b_2_5d__2e_c__rep__flags;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:444.25-444.35
	/*outline*/ value<8> p_slr__cluster_5b_2_5d__2e_c__rep__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:443.25-443.34
	/*outline*/ value<4> p_slr__cluster_5b_2_5d__2e_c__rep__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:442.25-442.36
	/*outline*/ value<1> p_slr__cluster_5b_2_5d__2e_c__rep__valid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:441.25-441.33
	/*outline*/ value<3> p_slr__cluster_5b_2_5d__2e_c__sticky;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:440.25-440.34
	/*outline*/ value<32> p_slr__cluster_5b_2_5d__2e_c__hostout;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.63-439.75
	/*outline*/ value<1> p_slr__cluster_5b_2_5d__2e_c__drain__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.49-439.61
	/*outline*/ value<1> p_slr__cluster_5b_2_5d__2e_c__drain__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.33-439.47
	/*outline*/ value<1> p_slr__cluster_5b_2_5d__2e_c__compute__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.25-439.31
	/*outline*/ value<1> p_slr__cluster_5b_2_5d__2e_c__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409.18-409.27
	/*outline*/ value<1> p_slr__cluster_5b_2_5d__2e_load__this;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408.18-408.25
	/*outline*/ value<1> p_slr__cluster_5b_2_5d__2e_iw__this;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:446.25-446.33
	/*outline*/ value<15> p_slr__cluster_5b_1_5d__2e_c__rep__pc;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:445.25-445.36
	/*outline*/ value<3> p_slr__cluster_5b_1_5d__2e_c__rep__flags;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:444.25-444.35
	/*outline*/ value<8> p_slr__cluster_5b_1_5d__2e_c__rep__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:443.25-443.34
	/*outline*/ value<4> p_slr__cluster_5b_1_5d__2e_c__rep__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:442.25-442.36
	/*outline*/ value<1> p_slr__cluster_5b_1_5d__2e_c__rep__valid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:441.25-441.33
	/*outline*/ value<3> p_slr__cluster_5b_1_5d__2e_c__sticky;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:440.25-440.34
	/*outline*/ value<32> p_slr__cluster_5b_1_5d__2e_c__hostout;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.63-439.75
	/*outline*/ value<1> p_slr__cluster_5b_1_5d__2e_c__drain__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.49-439.61
	/*outline*/ value<1> p_slr__cluster_5b_1_5d__2e_c__drain__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.33-439.47
	/*outline*/ value<1> p_slr__cluster_5b_1_5d__2e_c__compute__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.25-439.31
	/*outline*/ value<1> p_slr__cluster_5b_1_5d__2e_c__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409.18-409.27
	/*outline*/ value<1> p_slr__cluster_5b_1_5d__2e_load__this;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408.18-408.25
	/*outline*/ value<1> p_slr__cluster_5b_1_5d__2e_iw__this;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:446.25-446.33
	/*outline*/ value<15> p_slr__cluster_5b_0_5d__2e_c__rep__pc;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:445.25-445.36
	/*outline*/ value<3> p_slr__cluster_5b_0_5d__2e_c__rep__flags;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:444.25-444.35
	/*outline*/ value<8> p_slr__cluster_5b_0_5d__2e_c__rep__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:443.25-443.34
	/*outline*/ value<4> p_slr__cluster_5b_0_5d__2e_c__rep__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:442.25-442.36
	/*outline*/ value<1> p_slr__cluster_5b_0_5d__2e_c__rep__valid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:441.25-441.33
	/*outline*/ value<3> p_slr__cluster_5b_0_5d__2e_c__sticky;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:440.25-440.34
	/*outline*/ value<32> p_slr__cluster_5b_0_5d__2e_c__hostout;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.63-439.75
	/*outline*/ value<1> p_slr__cluster_5b_0_5d__2e_c__drain__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.49-439.61
	/*outline*/ value<1> p_slr__cluster_5b_0_5d__2e_c__drain__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.33-439.47
	/*outline*/ value<1> p_slr__cluster_5b_0_5d__2e_c__compute__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.25-439.31
	/*outline*/ value<1> p_slr__cluster_5b_0_5d__2e_c__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409.18-409.27
	/*outline*/ value<1> p_slr__cluster_5b_0_5d__2e_load__this;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408.18-408.25
	/*outline*/ value<1> p_slr__cluster_5b_0_5d__2e_iw__this;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:667.17-667.34
	/*outline*/ value<32> p_cluster__fault__ext;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:666.17-666.35
	/*outline*/ value<16> p_low__cluster__faults;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:665.17-665.33
	/*outline*/ value<32> p_cluster__busy__ext;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:651.17-651.28
	/*outline*/ value<32> p_status__word;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:648.17-648.33
	/*outline*/ value<32> p_selected__hostout;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:532.10-532.23
	/*outline*/ value<1> p_invalid__start;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:531.17-531.21
	/*outline*/ value<32> p_mask;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:530.16-530.20
	/*outline*/ value<4> p_strb;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:528.17-528.24
	/*outline*/ value<32> p_wr__data;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:527.17-527.24
	/*outline*/ value<8> p_wr__addr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:525.17-525.25
	/*outline*/ value<1> p_do__write;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:518.10-518.19
	/*outline*/ value<1> p_slot__read;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:284.17-284.27
	/*outline*/ value<15> p_cur__rep__pc;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:283.17-283.30
	/*outline*/ value<3> p_cur__rep__flags;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:282.17-282.29
	/*outline*/ value<8> p_cur__rep__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:281.17-281.28
	/*outline*/ value<4> p_cur__rep__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:280.17-280.28
	/*outline*/ value<30> p_cur__rep__pay;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:278.17-278.30
	/*outline*/ value<1> p_cur__rep__valid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:275.10-275.18
	/*outline*/ value<1> p_top__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:274.10-274.26
	/*outline*/ value<1> p_any__cluster__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:271.27-271.44
	/*outline*/ value<3> p_sll__rev__rep__valid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:268.27-268.45
	/*outline*/ value<3> p_sll__rev__drain__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:267.27-267.39
	/*outline*/ value<3> p_sll__rev__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:171.17-171.27
	/*outline*/ value<64> p_bram__rdata;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:170.17-170.27
	/*outline*/ value<9> p_bram__raddr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:168.17-168.28
	/*outline*/ value<1> p_fifo__do__pop;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:167.17-167.29
	/*outline*/ value<1> p_fifo__do__push;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:166.17-166.31
	/*outline*/ value<64> p_fifo__push__data;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:157.16-157.38
	/*outline*/ value<1> p_replay__admission__stall;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:152.16-152.25
	/*outline*/ value<10> p_fifo__free;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:151.16-151.25
	/*outline*/ value<1> p_fifo__full;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:150.16-150.26
	/*outline*/ value<1> p_fifo__empty;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:139.10-139.18
	/*outline*/ value<1> p_core__rst;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14
	i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr cell_p_slr__cluster_5b_2_5d__2e_u__cluster {interior()};
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14
	i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr cell_p_slr__cluster_5b_1_5d__2e_u__cluster {interior()};
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14
	i_paramod_24_af7209793ab2668d2491c8684d5eebd7d0c51cd5_5c_champion__cluster__slr cell_p_slr__cluster_5b_0_5d__2e_u__cluster {interior()};
	// \module_not_derived: 1
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:173.29-180.6
	p_replay__fifo__bram__512x64 cell_p_u__replay__bram {interior()};

	p_eml__f2__champion__axi__top(interior) {}
	p_eml__f2__champion__axi__top() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (i_lookahead_5c_drain__start__vec_24_1684.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s2__rpay.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s1__rpay.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s2__rval.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s1__rval.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s2__stky.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s1__stky.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s2__hout.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s1__hout.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s2__ddone.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s1__ddone.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s2__busy.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_rev__s1__busy.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__hdata.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__hdata.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__haddr.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__haddr.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__lane.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__lane.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__load.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__load.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__ins.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__ins.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__ia.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__ia.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__iw.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__iw.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__len.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__len.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__drain.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__drain.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__start.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__start.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s2__rst.commit(observer)) changed = true;
		if (p_slr__cluster_5b_2_5d__2e_fwd__s1__rst.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s2__rpay.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s1__rpay.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s2__rval.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s1__rval.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s2__stky.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s1__stky.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s2__hout.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s1__hout.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s2__ddone.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s1__ddone.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s2__busy.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_rev__s1__busy.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__hdata.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__hdata.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__haddr.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__haddr.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__lane.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__lane.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__load.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__load.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__ins.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__ins.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__ia.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__ia.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__iw.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__iw.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__len.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__len.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__drain.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__drain.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__start.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__start.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s2__rst.commit(observer)) changed = true;
		if (p_slr__cluster_5b_1_5d__2e_fwd__s1__rst.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s2__rpay.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s1__rpay.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s2__rval.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s1__rval.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s2__stky.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s1__stky.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s2__hout.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s1__hout.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s2__ddone.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s1__ddone.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s2__busy.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_rev__s1__busy.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__hdata.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__hdata.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__haddr.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__haddr.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__lane.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__lane.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__load.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__load.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__ins.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__ins.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__ia.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__ia.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__iw.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__iw.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__len.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__len.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__drain.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__drain.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__start.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__start.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s2__rst.commit(observer)) changed = true;
		if (p_slr__cluster_5b_0_5d__2e_fwd__s1__rst.commit(observer)) changed = true;
		if (i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_367_24_1648.commit(observer)) changed = true;
		if (p_w__latched.commit(observer)) changed = true;
		if (p_aw__latched.commit(observer)) changed = true;
		if (p_w__seen.commit(observer)) changed = true;
		if (p_aw__seen.commit(observer)) changed = true;
		if (p_strb__latched.commit(observer)) changed = true;
		if (p_rd__wait__cnt.commit(observer)) changed = true;
		if (p_rd__addr__latched.commit(observer)) changed = true;
		if (p_rd__pending.commit(observer)) changed = true;
		if (p_ci.commit(observer)) changed = true;
		if (p_ovf__unf__sticky__r.commit(observer)) changed = true;
		if (p_gate0__sticky__r.commit(observer)) changed = true;
		if (p_cluster__fault__sticky__r.commit(observer)) changed = true;
		if (p_cycle__count__r.commit(observer)) changed = true;
		if (p_done__sticky__r.commit(observer)) changed = true;
		if (p_start__broadcast__r.commit(observer)) changed = true;
		if (p_drain__start__vec.commit(observer)) changed = true;
		if (p_drain__cluster__idx.commit(observer)) changed = true;
		if (p_launch__cnt.commit(observer)) changed = true;
		if (p_batch__state.commit(observer)) changed = true;
		if (p_bypass__word__r.commit(observer)) changed = true;
		if (p_bypass__peek__r.commit(observer)) changed = true;
		if (p_peek__prefetch__d.commit(observer)) changed = true;
		if (p_peek__valid__r.commit(observer)) changed = true;
		if (p_peek__word__r.commit(observer)) changed = true;
		if (p_replay__total__pushed__r.commit(observer)) changed = true;
		if (p_replay__overflow__err__r.commit(observer)) changed = true;
		if (p_fifo__count.commit(observer)) changed = true;
		if (p_fifo__rd__ptr.commit(observer)) changed = true;
		if (p_fifo__wr__ptr.commit(observer)) changed = true;
		if (p_replay__pop__req__r.commit(observer)) changed = true;
		if (p_batch__count__r.commit(observer)) changed = true;
		if (p_active__epoch.commit(observer)) changed = true;
		if (p_epoch__id__r.commit(observer)) changed = true;
		if (p_slot__wdata__r.commit(observer)) changed = true;
		if (p_slot__we__r.commit(observer)) changed = true;
		if (p_slot__cluster__r.commit(observer)) changed = true;
		if (p_slot__ctx__r.commit(observer)) changed = true;
		if (p_slot__addr__r.commit(observer)) changed = true;
		if (p_slot__lane__r.commit(observer)) changed = true;
		if (p_instr__wdata__r.commit(observer)) changed = true;
		if (p_instr__we__r.commit(observer)) changed = true;
		if (p_instr__hi__r.commit(observer)) changed = true;
		if (p_instr__addr__r.commit(observer)) changed = true;
		if (p_prog__len__r.commit(observer)) changed = true;
		if (p_broadcast__prog__r.commit(observer)) changed = true;
		if (p_replay__clear__r.commit(observer)) changed = true;
		if (p_start__req__r.commit(observer)) changed = true;
		if (p_soft__rst__r.commit(observer)) changed = true;
		if (p_s__axi__rvalid.commit(observer)) changed = true;
		if (p_s__axi__rresp.commit(observer)) changed = true;
		if (p_s__axi__rdata.commit(observer)) changed = true;
		if (p_s__axi__arready.commit(observer)) changed = true;
		if (p_s__axi__bvalid.commit(observer)) changed = true;
		if (p_s__axi__bresp.commit(observer)) changed = true;
		if (p_s__axi__wready.commit(observer)) changed = true;
		if (p_s__axi__awready.commit(observer)) changed = true;
		prev_p_aclk = p_aclk;
		if (cell_p_slr__cluster_5b_2_5d__2e_u__cluster.commit(observer)) changed = true;
		if (cell_p_slr__cluster_5b_1_5d__2e_u__cluster.commit(observer)) changed = true;
		if (cell_p_slr__cluster_5b_0_5d__2e_u__cluster.commit(observer)) changed = true;
		if (cell_p_u__replay__bram.commit(observer)) changed = true;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&p_eml__f2__champion__axi__top::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_eml__f2__champion__axi__top

void p_eml__f2__champion__axi__top::reset() {
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.reset();
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.reset();
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.reset();
	cell_p_u__replay__bram.reset();
}

bool p_eml__f2__champion__axi__top::eval(performer *performer) {
	bool converged = true;
	bool posedge_p_aclk = this->posedge_p_aclk();
	value<64> i_procmux_24_3242__Y;
	value<1> i_procmux_24_3222__Y;
	value<1> i_procmux_24_3201__Y;
	value<1> i_procmux_24_3152__Y;
	value<1> i_procmux_24_3135__Y;
	value<1> i_procmux_24_3111__Y;
	value<15> i_procmux_24_2952__Y;
	value<9> i_procmux_24_2885__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:730.21-730.40
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_730_24_eq_24_1823__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:696.30-697.67
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_696_24_logic__and_24_1820__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:693.30-693.56
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_693_24_eq_24_1815__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:688.21-688.59
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_688_24_logic__and_24_1814__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:682.26-682.56
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_682_24_logic__and_24_1812__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:679.17-679.45
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_679_24_logic__and_24_1811__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:626.29-626.133
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_626_24_logic__or_24_1793__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:617.29-617.83
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_617_24_logic__or_24_1777__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:604.29-605.53
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_604_24_logic__or_24_1761__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:602.21-602.26
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:596.17-596.56
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:589.17-589.45
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_589_24_logic__and_24_1750__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:584.17-584.47
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_584_24_logic__and_24_1749__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:578.17-578.45
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_578_24_logic__and_24_1748__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:528.28-528.62
	value<32> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_528_24_ternary_24_1737__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:373.29-373.72
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_373_24_eq_24_1723__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:372.43-372.62
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_372_24_shiftx_24_1721__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:366.37-366.64
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_366_24_ge_24_1711__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:352.25-352.43
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_352_24_eq_24_1708__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:335.25-335.109
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:321.17-321.42
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_321_24_eq_24_1692__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:275.29-275.73
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_275_24_logic__or_24_1680__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:274.29-274.42
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_274_24_reduce__or_24_1678__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:236.26-236.52
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_236_24_logic__and_24_1677__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:227.30-227.67
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_227_24_logic__and_24_1676__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:223.21-223.59
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_223_24_logic__and_24_1674__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:187.13-187.39
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:157.41-157.78
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_157_24_logic__or_24_1657__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:151.30-151.59
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_151_24_eq_24_1654__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:150.30-150.49
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_150_24_eq_24_1653__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:139.21-139.44
	value<1> i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_139_24_or_24_1652__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:649.36-649.51
	value<2> i_mem2reg__rd_24__5c_sll__rev__hostout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_649_24_1650__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:280.33-280.48
	value<30> i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__DATA;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:280.33-280.48
	value<2> i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:270.27-270.41
	value<3> p_sll__rev__sticky_5b_2_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:270.27-270.41
	value<3> p_sll__rev__sticky_5b_1_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:270.27-270.41
	value<3> p_sll__rev__sticky_5b_0_5d_;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:446.25-446.33
	value<15> p_slr__cluster_5b_2_5d__2e_c__rep__pc;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:445.25-445.36
	value<3> p_slr__cluster_5b_2_5d__2e_c__rep__flags;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:444.25-444.35
	value<8> p_slr__cluster_5b_2_5d__2e_c__rep__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:443.25-443.34
	value<4> p_slr__cluster_5b_2_5d__2e_c__rep__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:442.25-442.36
	value<1> p_slr__cluster_5b_2_5d__2e_c__rep__valid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:441.25-441.33
	value<3> p_slr__cluster_5b_2_5d__2e_c__sticky;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:440.25-440.34
	value<32> p_slr__cluster_5b_2_5d__2e_c__hostout;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.63-439.75
	value<1> p_slr__cluster_5b_2_5d__2e_c__drain__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.25-439.31
	value<1> p_slr__cluster_5b_2_5d__2e_c__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:446.25-446.33
	value<15> p_slr__cluster_5b_1_5d__2e_c__rep__pc;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:445.25-445.36
	value<3> p_slr__cluster_5b_1_5d__2e_c__rep__flags;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:444.25-444.35
	value<8> p_slr__cluster_5b_1_5d__2e_c__rep__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:443.25-443.34
	value<4> p_slr__cluster_5b_1_5d__2e_c__rep__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:442.25-442.36
	value<1> p_slr__cluster_5b_1_5d__2e_c__rep__valid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:441.25-441.33
	value<3> p_slr__cluster_5b_1_5d__2e_c__sticky;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:440.25-440.34
	value<32> p_slr__cluster_5b_1_5d__2e_c__hostout;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.63-439.75
	value<1> p_slr__cluster_5b_1_5d__2e_c__drain__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.25-439.31
	value<1> p_slr__cluster_5b_1_5d__2e_c__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:446.25-446.33
	value<15> p_slr__cluster_5b_0_5d__2e_c__rep__pc;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:445.25-445.36
	value<3> p_slr__cluster_5b_0_5d__2e_c__rep__flags;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:444.25-444.35
	value<8> p_slr__cluster_5b_0_5d__2e_c__rep__lane;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:443.25-443.34
	value<4> p_slr__cluster_5b_0_5d__2e_c__rep__ctx;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:442.25-442.36
	value<1> p_slr__cluster_5b_0_5d__2e_c__rep__valid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:441.25-441.33
	value<3> p_slr__cluster_5b_0_5d__2e_c__sticky;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:440.25-440.34
	value<32> p_slr__cluster_5b_0_5d__2e_c__hostout;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.63-439.75
	value<1> p_slr__cluster_5b_0_5d__2e_c__drain__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.25-439.31
	value<1> p_slr__cluster_5b_0_5d__2e_c__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:531.17-531.21
	value<32> p_mask;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:530.16-530.20
	value<4> p_strb;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:528.17-528.24
	value<32> p_wr__data;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:527.17-527.24
	value<8> p_wr__addr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:280.17-280.28
	value<30> p_cur__rep__pay;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:275.10-275.18
	value<1> p_top__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:274.10-274.26
	value<1> p_any__cluster__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:271.27-271.44
	value<3> p_sll__rev__rep__valid;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:268.27-268.45
	value<3> p_sll__rev__drain__done;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:267.27-267.39
	value<3> p_sll__rev__busy;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:171.17-171.27
	value<64> p_bram__rdata;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:168.17-168.28
	value<1> p_fifo__do__pop;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:167.17-167.29
	value<1> p_fifo__do__push;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:165.17-165.30
	value<1> p_fifo__push__req;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:157.16-157.38
	value<1> p_replay__admission__stall;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:152.16-152.25
	value<10> p_fifo__free;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:151.16-151.25
	value<1> p_fifo__full;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:150.16-150.26
	value<1> p_fifo__empty;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:139.10-139.18
	value<1> p_core__rst;
	// connection
	p_sll__rev__busy.slice<2>() = p_slr__cluster_5b_2_5d__2e_rev__s2__busy.curr;
	// connection
	p_sll__rev__busy.slice<1>() = p_slr__cluster_5b_1_5d__2e_rev__s2__busy.curr;
	// connection
	p_sll__rev__busy.slice<0>() = p_slr__cluster_5b_0_5d__2e_rev__s2__busy.curr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:274.29-274.42
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:274$reduce_or$1678
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_274_24_reduce__or_24_1678__Y = reduce_or<1>(p_sll__rev__busy);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:152.29-152.57
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:152$sub$1655
	p_fifo__free = sub_uu<10>(value<10>{0x200u}, p_fifo__count.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:151.30-151.59
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:151$eq$1654
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_151_24_eq_24_1654__Y = eq_uu<1>(p_fifo__count.curr, value<10>{0x200u});
	// connection
	p_any__cluster__busy = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_274_24_reduce__or_24_1678__Y;
	// connection
	p_fifo__full = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_151_24_eq_24_1654__Y;
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:275$logic_or$1680 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:275$ne$1679
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_275_24_logic__or_24_1680__Y = logic_or<1>(reduce_bool<1>(p_batch__state.curr), p_any__cluster__busy);
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:157$logic_or$1657 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:157$lt$1656
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_157_24_logic__or_24_1657__Y = logic_or<1>(p_fifo__full, lt_uu<1>(p_fifo__free, value<10>{0x60u}));
	// connection
	p_top__busy = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_275_24_logic__or_24_1680__Y;
	// connection
	p_replay__admission__stall = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_157_24_logic__or_24_1657__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:528.28-528.62
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:528$ternary$1737
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_528_24_ternary_24_1737__Y = (p_w__seen.curr ? p_w__latched.curr : p_s__axi__wdata);
	// connection
	p_wr__data = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_528_24_ternary_24_1737__Y;
	// connection
	p_sll__rev__rep__valid.slice<2>() = p_slr__cluster_5b_2_5d__2e_rev__s2__rval.curr;
	// connection
	p_sll__rev__rep__valid.slice<1>() = p_slr__cluster_5b_1_5d__2e_rev__s2__rval.curr;
	// connection
	p_sll__rev__rep__valid.slice<0>() = p_slr__cluster_5b_0_5d__2e_rev__s2__rval.curr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:530.23-530.58
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:530$ternary$1738
	p_strb = (p_w__seen.curr ? p_strb__latched.curr : p_s__axi__wstrb);
	// connection
	i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__ADDR = p_drain__cluster__idx.curr.slice<1,0>().val();
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:150.30-150.49
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:150$eq$1653
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_150_24_eq_24_1653__Y = logic_not<1>(p_fifo__count.curr);
	// connection
	i_mem2reg__rd_24__5c_sll__rev__hostout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_649_24_1650__ADDR = p_slot__cluster__r.curr.slice<1,0>().val();
	// connection
	p_fifo__empty = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_150_24_eq_24_1653__Y;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:366.37-366.64
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:366$ge$1711
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_366_24_ge_24_1711__Y = ge_uu<1>(p_fifo__free, value<32>{0x20u});
	// connection
	p_sll__rev__sticky_5b_0_5d_ = p_slr__cluster_5b_0_5d__2e_rev__s2__stky.curr;
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:139$or$1652 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:139$not$1651
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_139_24_or_24_1652__Y = or_uu<1>(not_u<1>(p_aresetn), p_soft__rst__r.curr);
	// connection
	p_sll__rev__sticky_5b_1_5d_ = p_slr__cluster_5b_1_5d__2e_rev__s2__stky.curr;
	// cells $procmux$2550 $procmux$2551_CMP0 $procmux$2552_CMP0 $procmux$2553_CMP0
	i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__DATA = (eq_uu<1>(i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__ADDR, value<2>{0x2u}) ? p_slr__cluster_5b_2_5d__2e_rev__s2__rpay.curr : (eq_uu<1>(i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__ADDR, value<2>{0x1u}) ? p_slr__cluster_5b_1_5d__2e_rev__s2__rpay.curr : (logic_not<1>(i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__ADDR) ? p_slr__cluster_5b_0_5d__2e_rev__s2__rpay.curr : value<30>{0u})));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:278$ternary$1683 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:278$eq$1681 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:279$shiftx$1682
	p_fifo__push__req = (eq_uu<1>(p_batch__state.curr, value<3>{0x4u}) ? shiftx_uu<1>(p_sll__rev__rep__valid, p_drain__cluster__idx.curr) : value<1>{0u});
	// connection
	p_core__rst = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_139_24_or_24_1652__Y;
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:696$logic_and$1820 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:697$logic_or$1819 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:696$logic_or$1818 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:696$eq$1817 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:696$eq$1816
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_696_24_logic__and_24_1820__Y = logic_and<1>(logic_or<1>(eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0xfu}), eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x10u})), logic_or<1>(p_peek__prefetch__d.curr, p_replay__pop__req__r.curr));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:604$logic_or$1761 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:605$logic_and$1760 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:604$logic_and$1759 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:604$logic_or$1758 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:604$logic_or$1757 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:604$ne$1756 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:532$logic_or$1743 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:533$gt$1742 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:532$logic_or$1741 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:533$eq$1740 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:532$logic_or$1739
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_604_24_logic__or_24_1761__Y = logic_or<1>(logic_and<1>(p_wr__data.slice<0>().val(), logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(p_top__busy, p_replay__admission__stall), logic_not<1>(p_prog__len__r.curr)), gt_uu<1>(p_prog__len__r.curr, value<32>{0x47aau})), reduce_bool<1>(p_wr__data.slice<2,1>().val())), p_soft__rst__r.curr)), logic_and<1>(p_wr__data.slice<2>().val(), p_top__busy));
	// connection
	p_mask = p_strb.slice<3>().val().repeat<7>().concat(p_strb.slice<3,2>()).concat(p_strb.slice<2>().val().repeat<6>()).concat(p_strb.slice<2,1>()).concat(p_strb.slice<1>().val().repeat<6>()).concat(p_strb.slice<1,0>()).concat(p_strb.slice<0>().val().repeat<7>()).val();
	// connection
	p_sll__rev__sticky_5b_2_5d_ = p_slr__cluster_5b_2_5d__2e_rev__s2__stky.curr;
	// connection
	p_cur__rep__pay = i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__DATA;
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:168$logic_and$1661 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:168$logic_not$1660
	p_fifo__do__pop = logic_and<1>(p_replay__pop__req__r.curr, logic_not<1>(p_fifo__empty));
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:730.21-730.40
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:730$eq$1823
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_730_24_eq_24_1823__Y = logic_not<1>(p_rd__wait__cnt.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:693.30-693.56
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:693$eq$1815
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_693_24_eq_24_1815__Y = eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0xbu});
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:626$logic_or$1793 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:626$ge$1792 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:626$logic_or$1791 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:626$ge$1790 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:626$logic_or$1789 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:626$ge$1788 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:626$logic_or$1787 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:626$ne$1786
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_626_24_logic__or_24_1793__Y = logic_or<1>(logic_or<1>(logic_or<1>(logic_or<1>(ne_uu<1>(p_strb, value<4>{0xfu}), p_top__busy), ge_uu<1>(p_slot__lane__r.curr, value<32>{0x2u})), ge_uu<1>(p_slot__cluster__r.curr, value<32>{0x3u})), ge_uu<1>(p_slot__addr__r.curr, value<32>{0x150u}));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:617$logic_or$1777 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:617$ge$1776 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:617$logic_or$1775 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:617$ne$1774
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_617_24_logic__or_24_1777__Y = logic_or<1>(logic_or<1>(ne_uu<1>(p_strb, value<4>{0xfu}), p_top__busy), ge_uu<1>(p_instr__addr__r.curr, value<32>{0x47aau}));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:167$logic_and$1659 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:167$logic_not$1658
	p_fifo__do__push = logic_and<1>(p_fifo__push__req, logic_not<1>(p_fifo__full));
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:321.17-321.42
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:321$eq$1692
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_321_24_eq_24_1692__Y = eq_uu<1>(p_batch__state.curr, value<3>{0x2u});
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:688$logic_and$1814 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:688$eq$1813
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_688_24_logic__and_24_1814__Y = logic_and<1>(eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0xbu}), p_top__busy);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:527.28-527.63
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:527$ternary$1736
	p_wr__addr = (p_aw__seen.curr ? p_aw__latched.curr : p_s__axi__awaddr);
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:373$eq$1723 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:373$add$1722
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_373_24_eq_24_1723__Y = eq_uu<1>(add_uu<8>(p_drain__cluster__idx.curr, value<8>{0x1u}), value<8>{0x3u});
	// connection
	p_sll__rev__drain__done.slice<2>() = p_slr__cluster_5b_2_5d__2e_rev__s2__ddone.curr;
	// connection
	p_sll__rev__drain__done.slice<1>() = p_slr__cluster_5b_1_5d__2e_rev__s2__ddone.curr;
	// connection
	p_sll__rev__drain__done.slice<0>() = p_slr__cluster_5b_0_5d__2e_rev__s2__ddone.curr;
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:227$logic_and$1676 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:227$eq$1675
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_227_24_logic__and_24_1676__Y = logic_and<1>(eq_uu<1>(p_fifo__count.curr, value<10>{0x1u}), p_fifo__do__push);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:682.26-682.56
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:682$logic_and$1812
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_682_24_logic__and_24_1812__Y = logic_and<1>(p_s__axi__arvalid, p_s__axi__arready.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:578.17-578.45
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:578$logic_and$1748
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_578_24_logic__and_24_1748__Y = logic_and<1>(p_s__axi__bvalid.curr, p_s__axi__bready);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:602.21-602.26
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:602$reduce_or$1755
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y = reduce_or<1>(p_strb);
	// cells $procmux$2952 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:572$add$1746
	i_procmux_24_2952__Y = (p_instr__we__r.curr ? add_uu<15>(p_instr__addr__r.curr, value<15>{0x1u}) : p_instr__addr__r.curr);
	// cells $procmux$2885 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:575$add$1747
	i_procmux_24_2885__Y = (p_slot__we__r.curr ? add_uu<9>(p_slot__addr__r.curr, value<9>{0x1u}) : p_slot__addr__r.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:584.17-584.47
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:584$logic_and$1749
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_584_24_logic__and_24_1749__Y = logic_and<1>(p_s__axi__awvalid, p_s__axi__awready.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:589.17-589.45
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:589$logic_and$1750
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_589_24_logic__and_24_1750__Y = logic_and<1>(p_s__axi__wvalid, p_s__axi__wready.curr);
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:335$logic_and$1706 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:335$ne$1705 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:335$logic_and$1704 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:335$logic_not$1703 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:335$logic_and$1702 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:335$logic_not$1701
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y = logic_and<1>(logic_and<1>(logic_and<1>(p_start__req__r.curr, logic_not<1>(p_any__cluster__busy)), logic_not<1>(p_replay__admission__stall)), reduce_bool<1>(p_prog__len__r.curr));
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:372.43-372.62
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:372$shiftx$1721
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_372_24_shiftx_24_1721__Y = shiftx_uu<1>(p_sll__rev__drain__done, p_drain__cluster__idx.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:352.25-352.43
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:352$eq$1708
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_352_24_eq_24_1708__Y = eq_uu<1>(p_launch__cnt.curr, value<4>{0x6u});
	// cells \u_replay_bram $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:170$ternary$1663 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:170$add$1662
	cell_p_u__replay__bram.p_raddr = (p_fifo__do__pop ? add_uu<9>(p_fifo__rd__ptr.curr, value<9>{0x1u}) : p_fifo__rd__ptr.curr);
	cell_p_u__replay__bram.p_wdata = p_active__epoch.curr.concat(p_drain__cluster__idx.curr).concat(value<4>{0u}).concat(p_cur__rep__pay.slice<29,26>()).concat(p_cur__rep__pay.slice<25,18>()).concat(p_cur__rep__pay.slice<17,15>()).concat(value<6>{0u}).concat(p_cur__rep__pay.slice<14,0>()).val();
	cell_p_u__replay__bram.p_waddr = p_fifo__wr__ptr.curr;
	cell_p_u__replay__bram.p_we = p_fifo__do__push;
	cell_p_u__replay__bram.p_clk = p_aclk;
	if (cell_p_u__replay__bram.eval(performer)) {
		p_bram__rdata = cell_p_u__replay__bram.p_rdata.curr;
	} else {
		converged = false;
		p_bram__rdata = cell_p_u__replay__bram.p_rdata.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:236.26-236.52
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:236$logic_and$1677
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_236_24_logic__and_24_1677__Y = logic_and<1>(p_fifo__do__push, p_fifo__empty);
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:223$logic_and$1674 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:223$logic_not$1673 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:223$eq$1672
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_223_24_logic__and_24_1674__Y = logic_and<1>(eq_uu<1>(p_fifo__count.curr, value<10>{0x1u}), logic_not<1>(p_fifo__do__push));
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:679.17-679.45
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:679$logic_and$1811
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_679_24_logic__and_24_1811__Y = logic_and<1>(p_s__axi__rvalid.curr, p_s__axi__rready);
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:596$logic_and$1754 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:596$logic_not$1753 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:518$logic_or$1730 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:519$logic_and$1729 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:519$eq$1728 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:519$logic_and$1727 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:518$logic_and$1726 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:518$eq$1725 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:596$logic_and$1752 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:596$logic_not$1751 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:525$logic_and$1735 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:526$logic_or$1734 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:526$logic_and$1733 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:525$logic_or$1732 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:525$logic_and$1731
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y = logic_and<1>(logic_and<1>(logic_and<1>(logic_or<1>(p_aw__seen.curr, logic_and<1>(p_s__axi__awvalid, p_s__axi__awready.curr)), logic_or<1>(p_w__seen.curr, logic_and<1>(p_s__axi__wvalid, p_s__axi__wready.curr))), logic_not<1>(p_s__axi__bvalid.curr)), logic_not<1>(logic_or<1>(logic_and<1>(p_rd__pending.curr, eq_uu<1>(p_rd__addr__latched.curr, value<6>{0xbu})), logic_and<1>(logic_and<1>(p_s__axi__arvalid, p_s__axi__arready.curr), eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0xbu})))));
	// cells $procmux$3242 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:316$ne$1690 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:317$add$1691
	i_procmux_24_3242__Y = (reduce_bool<1>(p_batch__state.curr) ? add_uu<64>(p_cycle__count__r.curr, value<64>{0x1u,0u}) : p_cycle__count__r.curr);
	// cells $procmux$3111 $procmux$3109 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:322$reduce_or$1697
	i_procmux_24_3111__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_321_24_eq_24_1692__Y ? (reduce_or<1>(p_sll__rev__sticky_5b_2_5d_) ? value<1>{0x1u} : p_cluster__fault__sticky__r.curr.slice<2>().val()) : p_cluster__fault__sticky__r.curr.slice<2>().val());
	// cells $procmux$3135 $procmux$3133 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:322$reduce_or$1695
	i_procmux_24_3135__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_321_24_eq_24_1692__Y ? (reduce_or<1>(p_sll__rev__sticky_5b_1_5d_) ? value<1>{0x1u} : p_cluster__fault__sticky__r.curr.slice<1>().val()) : p_cluster__fault__sticky__r.curr.slice<1>().val());
	// cells $procmux$3152 $procmux$3150 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:322$reduce_or$1693
	i_procmux_24_3152__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_321_24_eq_24_1692__Y ? (reduce_or<1>(p_sll__rev__sticky_5b_0_5d_) ? value<1>{0x1u} : p_cluster__fault__sticky__r.curr.slice<0>().val()) : p_cluster__fault__sticky__r.curr.slice<0>().val());
	// cells $procmux$3222 $procmux$3220 $procmux$3218 $procmux$3216
	i_procmux_24_3222__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_321_24_eq_24_1692__Y ? (p_sll__rev__sticky_5b_2_5d_.slice<0>().val() ? value<1>{0x1u} : (p_sll__rev__sticky_5b_1_5d_.slice<0>().val() ? value<1>{0x1u} : (p_sll__rev__sticky_5b_0_5d_.slice<0>().val() ? value<1>{0x1u} : p_gate0__sticky__r.curr))) : p_gate0__sticky__r.curr);
	// cells $procmux$3201 $procmux$3199 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:328$logic_or$1698 $procmux$3197 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:328$logic_or$1696 $procmux$3195 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:328$logic_or$1694
	i_procmux_24_3201__Y = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_321_24_eq_24_1692__Y ? (logic_or<1>(p_sll__rev__sticky_5b_2_5d_.slice<1>().val(), p_sll__rev__sticky_5b_2_5d_.slice<2>().val()) ? value<1>{0x1u} : (logic_or<1>(p_sll__rev__sticky_5b_1_5d_.slice<1>().val(), p_sll__rev__sticky_5b_1_5d_.slice<2>().val()) ? value<1>{0x1u} : (logic_or<1>(p_sll__rev__sticky_5b_0_5d_.slice<1>().val(), p_sll__rev__sticky_5b_0_5d_.slice<2>().val()) ? value<1>{0x1u} : p_ovf__unf__sticky__r.curr))) : p_ovf__unf__sticky__r.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:187.13-187.39
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:187$logic_or$1665
	i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y = logic_or<1>(p_core__rst, p_replay__clear__r.curr);
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14
	// cell \slr_cluster[2].u_cluster
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_drain__start = p_slr__cluster_5b_2_5d__2e_fwd__s2__drain.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_hostdata = p_slr__cluster_5b_2_5d__2e_fwd__s2__hdata.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_hostaddr = p_slr__cluster_5b_2_5d__2e_fwd__s2__haddr.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_lane = p_slr__cluster_5b_2_5d__2e_fwd__s2__lane.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_load = p_slr__cluster_5b_2_5d__2e_fwd__s2__load.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_ins = p_slr__cluster_5b_2_5d__2e_fwd__s2__ins.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_ia = p_slr__cluster_5b_2_5d__2e_fwd__s2__ia.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_iw = p_slr__cluster_5b_2_5d__2e_fwd__s2__iw.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_length = p_slr__cluster_5b_2_5d__2e_fwd__s2__len.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_start = p_slr__cluster_5b_2_5d__2e_fwd__s2__start.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_reset = p_slr__cluster_5b_2_5d__2e_fwd__s2__rst.curr;
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_clk = p_aclk;
	if (cell_p_slr__cluster_5b_2_5d__2e_u__cluster.eval(performer)) {
		p_slr__cluster_5b_2_5d__2e_c__rep__pc = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_rep__first__pc.curr;
		p_slr__cluster_5b_2_5d__2e_c__rep__flags = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_rep__flags.curr;
		p_slr__cluster_5b_2_5d__2e_c__rep__lane = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_rep__lane.curr;
		p_slr__cluster_5b_2_5d__2e_c__rep__ctx = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_rep__ctx.curr;
		p_slr__cluster_5b_2_5d__2e_c__rep__valid = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_rep__valid.curr;
		p_slr__cluster_5b_2_5d__2e_c__drain__done = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_drain__done.curr;
		value<1>() = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_drain__busy.curr;
		p_slr__cluster_5b_2_5d__2e_c__sticky = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_sticky.curr;
		value<1>() = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_compute__done.curr;
		p_slr__cluster_5b_2_5d__2e_c__busy = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_busy.curr;
		p_slr__cluster_5b_2_5d__2e_c__hostout = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_hostout.curr;
	} else {
		converged = false;
		p_slr__cluster_5b_2_5d__2e_c__rep__pc = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_rep__first__pc.curr;
		p_slr__cluster_5b_2_5d__2e_c__rep__flags = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_rep__flags.curr;
		p_slr__cluster_5b_2_5d__2e_c__rep__lane = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_rep__lane.curr;
		p_slr__cluster_5b_2_5d__2e_c__rep__ctx = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_rep__ctx.curr;
		p_slr__cluster_5b_2_5d__2e_c__rep__valid = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_rep__valid.curr;
		p_slr__cluster_5b_2_5d__2e_c__drain__done = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_drain__done.curr;
		value<1>() = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_drain__busy.curr;
		p_slr__cluster_5b_2_5d__2e_c__sticky = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_sticky.curr;
		value<1>() = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_compute__done.curr;
		p_slr__cluster_5b_2_5d__2e_c__busy = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_busy.curr;
		p_slr__cluster_5b_2_5d__2e_c__hostout = cell_p_slr__cluster_5b_2_5d__2e_u__cluster.p_hostout.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14
	// cell \slr_cluster[1].u_cluster
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_drain__start = p_slr__cluster_5b_1_5d__2e_fwd__s2__drain.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_hostdata = p_slr__cluster_5b_1_5d__2e_fwd__s2__hdata.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_hostaddr = p_slr__cluster_5b_1_5d__2e_fwd__s2__haddr.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_lane = p_slr__cluster_5b_1_5d__2e_fwd__s2__lane.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_load = p_slr__cluster_5b_1_5d__2e_fwd__s2__load.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_ins = p_slr__cluster_5b_1_5d__2e_fwd__s2__ins.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_ia = p_slr__cluster_5b_1_5d__2e_fwd__s2__ia.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_iw = p_slr__cluster_5b_1_5d__2e_fwd__s2__iw.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_length = p_slr__cluster_5b_1_5d__2e_fwd__s2__len.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_start = p_slr__cluster_5b_1_5d__2e_fwd__s2__start.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_reset = p_slr__cluster_5b_1_5d__2e_fwd__s2__rst.curr;
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_clk = p_aclk;
	if (cell_p_slr__cluster_5b_1_5d__2e_u__cluster.eval(performer)) {
		p_slr__cluster_5b_1_5d__2e_c__rep__pc = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_rep__first__pc.curr;
		p_slr__cluster_5b_1_5d__2e_c__rep__flags = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_rep__flags.curr;
		p_slr__cluster_5b_1_5d__2e_c__rep__lane = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_rep__lane.curr;
		p_slr__cluster_5b_1_5d__2e_c__rep__ctx = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_rep__ctx.curr;
		p_slr__cluster_5b_1_5d__2e_c__rep__valid = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_rep__valid.curr;
		p_slr__cluster_5b_1_5d__2e_c__drain__done = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_drain__done.curr;
		value<1>() = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_drain__busy.curr;
		p_slr__cluster_5b_1_5d__2e_c__sticky = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_sticky.curr;
		value<1>() = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_compute__done.curr;
		p_slr__cluster_5b_1_5d__2e_c__busy = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_busy.curr;
		p_slr__cluster_5b_1_5d__2e_c__hostout = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_hostout.curr;
	} else {
		converged = false;
		p_slr__cluster_5b_1_5d__2e_c__rep__pc = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_rep__first__pc.curr;
		p_slr__cluster_5b_1_5d__2e_c__rep__flags = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_rep__flags.curr;
		p_slr__cluster_5b_1_5d__2e_c__rep__lane = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_rep__lane.curr;
		p_slr__cluster_5b_1_5d__2e_c__rep__ctx = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_rep__ctx.curr;
		p_slr__cluster_5b_1_5d__2e_c__rep__valid = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_rep__valid.curr;
		p_slr__cluster_5b_1_5d__2e_c__drain__done = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_drain__done.curr;
		value<1>() = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_drain__busy.curr;
		p_slr__cluster_5b_1_5d__2e_c__sticky = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_sticky.curr;
		value<1>() = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_compute__done.curr;
		p_slr__cluster_5b_1_5d__2e_c__busy = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_busy.curr;
		p_slr__cluster_5b_1_5d__2e_c__hostout = cell_p_slr__cluster_5b_1_5d__2e_u__cluster.p_hostout.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14
	// cell \slr_cluster[0].u_cluster
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_drain__start = p_slr__cluster_5b_0_5d__2e_fwd__s2__drain.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_hostdata = p_slr__cluster_5b_0_5d__2e_fwd__s2__hdata.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_hostaddr = p_slr__cluster_5b_0_5d__2e_fwd__s2__haddr.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_lane = p_slr__cluster_5b_0_5d__2e_fwd__s2__lane.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_load = p_slr__cluster_5b_0_5d__2e_fwd__s2__load.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_ins = p_slr__cluster_5b_0_5d__2e_fwd__s2__ins.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_ia = p_slr__cluster_5b_0_5d__2e_fwd__s2__ia.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_iw = p_slr__cluster_5b_0_5d__2e_fwd__s2__iw.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_length = p_slr__cluster_5b_0_5d__2e_fwd__s2__len.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_start = p_slr__cluster_5b_0_5d__2e_fwd__s2__start.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_reset = p_slr__cluster_5b_0_5d__2e_fwd__s2__rst.curr;
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_clk = p_aclk;
	if (cell_p_slr__cluster_5b_0_5d__2e_u__cluster.eval(performer)) {
		p_slr__cluster_5b_0_5d__2e_c__rep__pc = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_rep__first__pc.curr;
		p_slr__cluster_5b_0_5d__2e_c__rep__flags = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_rep__flags.curr;
		p_slr__cluster_5b_0_5d__2e_c__rep__lane = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_rep__lane.curr;
		p_slr__cluster_5b_0_5d__2e_c__rep__ctx = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_rep__ctx.curr;
		p_slr__cluster_5b_0_5d__2e_c__rep__valid = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_rep__valid.curr;
		p_slr__cluster_5b_0_5d__2e_c__drain__done = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_drain__done.curr;
		value<1>() = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_drain__busy.curr;
		p_slr__cluster_5b_0_5d__2e_c__sticky = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_sticky.curr;
		value<1>() = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_compute__done.curr;
		p_slr__cluster_5b_0_5d__2e_c__busy = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_busy.curr;
		p_slr__cluster_5b_0_5d__2e_c__hostout = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_hostout.curr;
	} else {
		converged = false;
		p_slr__cluster_5b_0_5d__2e_c__rep__pc = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_rep__first__pc.curr;
		p_slr__cluster_5b_0_5d__2e_c__rep__flags = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_rep__flags.curr;
		p_slr__cluster_5b_0_5d__2e_c__rep__lane = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_rep__lane.curr;
		p_slr__cluster_5b_0_5d__2e_c__rep__ctx = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_rep__ctx.curr;
		p_slr__cluster_5b_0_5d__2e_c__rep__valid = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_rep__valid.curr;
		p_slr__cluster_5b_0_5d__2e_c__drain__done = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_drain__done.curr;
		value<1>() = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_drain__busy.curr;
		p_slr__cluster_5b_0_5d__2e_c__sticky = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_sticky.curr;
		value<1>() = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_compute__done.curr;
		p_slr__cluster_5b_0_5d__2e_c__busy = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_busy.curr;
		p_slr__cluster_5b_0_5d__2e_c__hostout = cell_p_slr__cluster_5b_0_5d__2e_u__cluster.p_hostout.curr;
	}
	// cells $procdff$4447 $procmux$3370
	if (posedge_p_aclk) {
		p_bypass__word__r.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y ? value<64>{0u,0u} : p_bypass__word__r.curr);
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:186.5-245.8
	// cell $procdff$4446
	if (posedge_p_aclk) {
		p_bypass__peek__r.next = value<1>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4288
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s1__busy.next = p_slr__cluster_5b_2_5d__2e_c__busy;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4289
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s2__busy.next = p_slr__cluster_5b_2_5d__2e_rev__s1__busy.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4290
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s1__ddone.next = p_slr__cluster_5b_2_5d__2e_c__drain__done;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4291
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s2__ddone.next = p_slr__cluster_5b_2_5d__2e_rev__s1__ddone.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4292
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s1__hout.next = p_slr__cluster_5b_2_5d__2e_c__hostout;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4293
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s2__hout.next = p_slr__cluster_5b_2_5d__2e_rev__s1__hout.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4294
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s1__stky.next = p_slr__cluster_5b_2_5d__2e_c__sticky;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4295
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s2__stky.next = p_slr__cluster_5b_2_5d__2e_rev__s1__stky.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4296
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s1__rval.next = p_slr__cluster_5b_2_5d__2e_c__rep__valid;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4297
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s2__rval.next = p_slr__cluster_5b_2_5d__2e_rev__s1__rval.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4298
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s1__rpay.next = p_slr__cluster_5b_2_5d__2e_c__rep__ctx.concat(p_slr__cluster_5b_2_5d__2e_c__rep__lane).concat(p_slr__cluster_5b_2_5d__2e_c__rep__flags).concat(p_slr__cluster_5b_2_5d__2e_c__rep__pc).val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4299
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_rev__s2__rpay.next = p_slr__cluster_5b_2_5d__2e_rev__s1__rpay.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4300
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__rst.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_139_24_or_24_1652__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4301
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__rst.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__rst.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4302
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__start.next = p_start__broadcast__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4303
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__start.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__start.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4304
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__drain.next = p_drain__start__vec.curr.slice<2>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4305
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__drain.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__drain.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4306
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__len.next = p_prog__len__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4307
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__len.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__len.curr;
	}
	// cells $procdff$4308 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_and$1843 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_or$1842 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$eq$1841
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__iw.next = logic_and<1>(p_instr__we__r.curr, logic_or<1>(p_broadcast__prog__r.curr, eq_uu<1>(p_slot__cluster__r.curr, value<8>{0x2u})));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4309
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__iw.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__iw.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4310
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__ia.next = p_instr__addr__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4311
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__ia.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__ia.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4312
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__ins.next = p_instr__wdata__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4313
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__ins.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__ins.curr;
	}
	// cells $procdff$4314 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$logic_and$1845 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$eq$1844
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__load.next = logic_and<1>(p_slot__we__r.curr, eq_uu<1>(p_slot__cluster__r.curr, value<8>{0x2u}));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4315
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__load.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__load.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4316
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__lane.next = p_slot__lane__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4317
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__lane.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__lane.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4318
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__haddr.next = p_slot__addr__r.curr.concat(p_slot__ctx__r.curr).val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4319
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__haddr.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__haddr.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4320
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s1__hdata.next = p_slot__wdata__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4321
	if (posedge_p_aclk) {
		p_slr__cluster_5b_2_5d__2e_fwd__s2__hdata.next = p_slr__cluster_5b_2_5d__2e_fwd__s1__hdata.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4322
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s1__busy.next = p_slr__cluster_5b_1_5d__2e_c__busy;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4323
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s2__busy.next = p_slr__cluster_5b_1_5d__2e_rev__s1__busy.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4324
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s1__ddone.next = p_slr__cluster_5b_1_5d__2e_c__drain__done;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4325
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s2__ddone.next = p_slr__cluster_5b_1_5d__2e_rev__s1__ddone.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4326
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s1__hout.next = p_slr__cluster_5b_1_5d__2e_c__hostout;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4327
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s2__hout.next = p_slr__cluster_5b_1_5d__2e_rev__s1__hout.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4328
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s1__stky.next = p_slr__cluster_5b_1_5d__2e_c__sticky;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4329
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s2__stky.next = p_slr__cluster_5b_1_5d__2e_rev__s1__stky.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4330
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s1__rval.next = p_slr__cluster_5b_1_5d__2e_c__rep__valid;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4331
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s2__rval.next = p_slr__cluster_5b_1_5d__2e_rev__s1__rval.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4332
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s1__rpay.next = p_slr__cluster_5b_1_5d__2e_c__rep__ctx.concat(p_slr__cluster_5b_1_5d__2e_c__rep__lane).concat(p_slr__cluster_5b_1_5d__2e_c__rep__flags).concat(p_slr__cluster_5b_1_5d__2e_c__rep__pc).val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4333
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_rev__s2__rpay.next = p_slr__cluster_5b_1_5d__2e_rev__s1__rpay.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4334
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__rst.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_139_24_or_24_1652__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4335
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__rst.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__rst.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4336
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__start.next = p_start__broadcast__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4337
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__start.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__start.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4338
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__drain.next = p_drain__start__vec.curr.slice<1>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4339
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__drain.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__drain.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4340
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__len.next = p_prog__len__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4341
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__len.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__len.curr;
	}
	// cells $procdff$4342 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_and$1836 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_or$1835 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$eq$1834
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__iw.next = logic_and<1>(p_instr__we__r.curr, logic_or<1>(p_broadcast__prog__r.curr, eq_uu<1>(p_slot__cluster__r.curr, value<8>{0x1u})));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4343
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__iw.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__iw.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4344
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__ia.next = p_instr__addr__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4345
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__ia.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__ia.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4346
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__ins.next = p_instr__wdata__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4347
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__ins.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__ins.curr;
	}
	// cells $procdff$4348 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$logic_and$1838 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$eq$1837
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__load.next = logic_and<1>(p_slot__we__r.curr, eq_uu<1>(p_slot__cluster__r.curr, value<8>{0x1u}));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4349
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__load.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__load.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4350
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__lane.next = p_slot__lane__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4351
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__lane.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__lane.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4352
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__haddr.next = p_slot__addr__r.curr.concat(p_slot__ctx__r.curr).val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4353
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__haddr.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__haddr.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4354
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s1__hdata.next = p_slot__wdata__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4355
	if (posedge_p_aclk) {
		p_slr__cluster_5b_1_5d__2e_fwd__s2__hdata.next = p_slr__cluster_5b_1_5d__2e_fwd__s1__hdata.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4356
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s1__busy.next = p_slr__cluster_5b_0_5d__2e_c__busy;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4357
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s2__busy.next = p_slr__cluster_5b_0_5d__2e_rev__s1__busy.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4358
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s1__ddone.next = p_slr__cluster_5b_0_5d__2e_c__drain__done;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4359
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s2__ddone.next = p_slr__cluster_5b_0_5d__2e_rev__s1__ddone.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4360
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s1__hout.next = p_slr__cluster_5b_0_5d__2e_c__hostout;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4361
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s2__hout.next = p_slr__cluster_5b_0_5d__2e_rev__s1__hout.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4362
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s1__stky.next = p_slr__cluster_5b_0_5d__2e_c__sticky;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4363
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s2__stky.next = p_slr__cluster_5b_0_5d__2e_rev__s1__stky.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4364
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s1__rval.next = p_slr__cluster_5b_0_5d__2e_c__rep__valid;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4365
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s2__rval.next = p_slr__cluster_5b_0_5d__2e_rev__s1__rval.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4366
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s1__rpay.next = p_slr__cluster_5b_0_5d__2e_c__rep__ctx.concat(p_slr__cluster_5b_0_5d__2e_c__rep__lane).concat(p_slr__cluster_5b_0_5d__2e_c__rep__flags).concat(p_slr__cluster_5b_0_5d__2e_c__rep__pc).val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:485.13-501.16
	// cell $procdff$4367
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_rev__s2__rpay.next = p_slr__cluster_5b_0_5d__2e_rev__s1__rpay.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4368
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__rst.next = i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_139_24_or_24_1652__Y;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4369
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__rst.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__rst.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4370
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__start.next = p_start__broadcast__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4371
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__start.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__start.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4372
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__drain.next = p_drain__start__vec.curr.slice<0>().val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4373
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__drain.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__drain.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4374
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__len.next = p_prog__len__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4375
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__len.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__len.curr;
	}
	// cells $procdff$4376 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_and$1829 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_or$1828 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$eq$1827
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__iw.next = logic_and<1>(p_instr__we__r.curr, logic_or<1>(p_broadcast__prog__r.curr, logic_not<1>(p_slot__cluster__r.curr)));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4377
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__iw.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__iw.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4378
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__ia.next = p_instr__addr__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4379
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__ia.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__ia.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4380
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__ins.next = p_instr__wdata__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4381
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__ins.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__ins.curr;
	}
	// cells $procdff$4382 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$logic_and$1831 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$eq$1830
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__load.next = logic_and<1>(p_slot__we__r.curr, logic_not<1>(p_slot__cluster__r.curr));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4383
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__load.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__load.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4384
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__lane.next = p_slot__lane__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4385
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__lane.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__lane.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4386
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__haddr.next = p_slot__addr__r.curr.concat(p_slot__ctx__r.curr).val();
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4387
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__haddr.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__haddr.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4388
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s1__hdata.next = p_slot__wdata__r.curr;
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:411.13-437.16
	// cell $procdff$4389
	if (posedge_p_aclk) {
		p_slr__cluster_5b_0_5d__2e_fwd__s2__hdata.next = p_slr__cluster_5b_0_5d__2e_fwd__s1__hdata.curr;
	}
	// cells $procdff$4390 $procmux$2711 $procmux$2708 $procmux$2705
	if (posedge_p_aclk) {
		p_s__axi__arready.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_679_24_logic__and_24_1811__Y ? value<1>{0x1u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_682_24_logic__and_24_1812__Y ? value<1>{0u} : p_s__axi__arready.curr)) : value<1>{0x1u});
	}
	// cells $procdff$4391 $procmux$2702 $procmux$2699 $procmux$2696 $procmux$2694 $procmux$2691 $procmux$2688 $procmux$2667 $procmux$2668_CMP0 $procmux$2669_CMP0 $procmux$2670_CMP0 $procmux$2671_CMP0 $procmux$2672_CMP0 $procmux$2673_CMP0 $procmux$2674_CMP0 $procmux$2675_CMP0 $procmux$2676_CMP0 $procmux$2677_CMP0 $procmux$2678_CMP0 $procmux$2679_CMP0 $procmux$2680_CMP0 $procmux$2681_CMP0 $procmux$2682_CMP0 $procmux$2683_CMP0 $procmux$2684_CMP0 $procmux$2685_CMP0 $procmux$2686_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:718$ternary$1822 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:717$ternary$1821 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:658$not$1808 $procmux$2663 $procmux$2661 $procmux$2657 $procmux$2658_CMP0 $procmux$2659_CMP0 $procmux$2660_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:737$ternary$1825 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:736$ternary$1824 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:648$ternary$1807 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:648$lt$1806 $procmux$2545 $procmux$2546_CMP0 $procmux$2547_CMP0 $procmux$2548_CMP0
	if (posedge_p_aclk) {
		p_s__axi__rdata.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_679_24_logic__and_24_1811__Y ? p_s__axi__rdata.curr : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_682_24_logic__and_24_1812__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_688_24_logic__and_24_1814__Y ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_693_24_eq_24_1815__Y ? p_s__axi__rdata.curr : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_696_24_logic__and_24_1820__Y ? p_s__axi__rdata.curr : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x16u}) ? value<29>{0u}.concat(p_cluster__fault__sticky__r.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x15u}) ? value<29>{0x400000u}.concat(p_cluster__fault__sticky__r.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x14u}) ? value<29>{0u}.concat(p_slr__cluster_5b_2_5d__2e_rev__s2__busy.curr).concat(p_slr__cluster_5b_1_5d__2e_rev__s2__busy.curr).concat(p_slr__cluster_5b_0_5d__2e_rev__s2__busy.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x13u}) ? p_replay__total__pushed__r.curr.concat(value<1>{0u}).concat(p_peek__valid__r.curr).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_157_24_logic__or_24_1657__Y).concat(p_replay__overflow__err__r.curr).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_151_24_eq_24_1654__Y).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_150_24_eq_24_1653__Y).concat(p_fifo__count.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x12u}) ? p_batch__count__r.curr.concat(p_epoch__id__r.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x10u}) ? (p_peek__valid__r.curr ? p_peek__word__r.curr.slice<63,32>().val() : value<32>{0u}) : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0xfu}) ? (p_peek__valid__r.curr ? p_peek__word__r.curr.slice<31,0>().val() : value<32>{0u}) : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0xeu}) ? i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_151_24_eq_24_1654__Y.concat(p_replay__overflow__err__r.curr).concat(value<20>{0u}).concat(p_fifo__count.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0xdu}) ? value<24>{0u}.concat(p_slot__cluster__r.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0xcu}) ? value<28>{0u}.concat(p_slot__ctx__r.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x9u}) ? value<23>{0u}.concat(p_slot__addr__r.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x8u}) ? value<24>{0u}.concat(p_slot__lane__r.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x6u}) ? p_instr__hi__r.curr : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x5u}) ? value<17>{0u}.concat(p_instr__addr__r.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x4u}) ? value<17>{0u}.concat(p_prog__len__r.curr).val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x3u}) ? p_cycle__count__r.curr.slice<63,32>().val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x2u}) ? p_cycle__count__r.curr.slice<31,0>().val() : (eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0x1u}) ? value<24>{0x210302u}.concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_157_24_logic__or_24_1657__Y).concat(p_replay__overflow__err__r.curr).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_151_24_eq_24_1654__Y).concat(not_u<1>(p_fifo__empty)).concat(p_ovf__unf__sticky__r.curr).concat(p_gate0__sticky__r.curr).concat(p_done__sticky__r.curr).concat(i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_275_24_logic__or_24_1680__Y).val() : (logic_not<1>(p_s__axi__araddr.slice<7,2>().val()) ? value<28>{0u}.concat(p_broadcast__prog__r.curr).concat(value<1>{0u}).concat(p_soft__rst__r.curr).concat(value<1>{0u}).val() : value<32>{0u})))))))))))))))))))))) : (p_rd__pending.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_730_24_eq_24_1823__Y ? (eq_uu<1>(p_rd__addr__latched.curr, value<6>{0x10u}) ? (p_peek__valid__r.curr ? p_peek__word__r.curr.slice<63,32>().val() : value<32>{0u}) : (eq_uu<1>(p_rd__addr__latched.curr, value<6>{0xfu}) ? (p_peek__valid__r.curr ? p_peek__word__r.curr.slice<31,0>().val() : value<32>{0u}) : (eq_uu<1>(p_rd__addr__latched.curr, value<6>{0xbu}) ? (lt_uu<1>(p_slot__cluster__r.curr, value<8>{0x3u}) ? (eq_uu<1>(i_mem2reg__rd_24__5c_sll__rev__hostout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_649_24_1650__ADDR, value<2>{0x2u}) ? p_slr__cluster_5b_2_5d__2e_rev__s2__hout.curr : (eq_uu<1>(i_mem2reg__rd_24__5c_sll__rev__hostout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_649_24_1650__ADDR, value<2>{0x1u}) ? p_slr__cluster_5b_1_5d__2e_rev__s2__hout.curr : (logic_not<1>(i_mem2reg__rd_24__5c_sll__rev__hostout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_649_24_1650__ADDR) ? p_slr__cluster_5b_0_5d__2e_rev__s2__hout.curr : value<32>{0u}))) : value<32>{0u}) : value<32>{0u}))) : p_s__axi__rdata.curr) : p_s__axi__rdata.curr))) : value<32>{0u});
	}
	// cells $procdff$4392 $procmux$2653 $procmux$2650 $procmux$2647 $procmux$2645 $procmux$2642 $procmux$2639 $procmux$2635 $procmux$2633
	if (posedge_p_aclk) {
		p_s__axi__rresp.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_679_24_logic__and_24_1811__Y ? p_s__axi__rresp.curr : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_682_24_logic__and_24_1812__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_688_24_logic__and_24_1814__Y ? value<2>{0x2u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_693_24_eq_24_1815__Y ? p_s__axi__rresp.curr : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_696_24_logic__and_24_1820__Y ? p_s__axi__rresp.curr : value<2>{0u}))) : (p_rd__pending.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_730_24_eq_24_1823__Y ? value<2>{0u} : p_s__axi__rresp.curr) : p_s__axi__rresp.curr))) : value<2>{0u});
	}
	// cells $procdff$4393 $procmux$2630 $procmux$2627 $procmux$2624 $procmux$2622 $procmux$2619 $procmux$2616 $procmux$2612 $procmux$2610
	if (posedge_p_aclk) {
		p_s__axi__rvalid.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_679_24_logic__and_24_1811__Y ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_682_24_logic__and_24_1812__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_688_24_logic__and_24_1814__Y ? value<1>{0x1u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_693_24_eq_24_1815__Y ? p_s__axi__rvalid.curr : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_696_24_logic__and_24_1820__Y ? p_s__axi__rvalid.curr : value<1>{0x1u}))) : (p_rd__pending.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_730_24_eq_24_1823__Y ? value<1>{0x1u} : p_s__axi__rvalid.curr) : p_s__axi__rvalid.curr))) : value<1>{0u});
	}
	// cells $procdff$4394 $procmux$2607 $procmux$2604 $procmux$2601 $procmux$2599 $procmux$2596 $procmux$2593 $procmux$2589 $procmux$2587
	if (posedge_p_aclk) {
		p_rd__pending.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_679_24_logic__and_24_1811__Y ? p_rd__pending.curr : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_682_24_logic__and_24_1812__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_688_24_logic__and_24_1814__Y ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_693_24_eq_24_1815__Y ? value<1>{0x1u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_696_24_logic__and_24_1820__Y ? value<1>{0x1u} : value<1>{0u}))) : (p_rd__pending.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_730_24_eq_24_1823__Y ? value<1>{0u} : p_rd__pending.curr) : p_rd__pending.curr))) : value<1>{0u});
	}
	// cells $procdff$4395 $procmux$2584 $procmux$2581 $procmux$2578
	if (posedge_p_aclk) {
		p_rd__addr__latched.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_679_24_logic__and_24_1811__Y ? p_rd__addr__latched.curr : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_682_24_logic__and_24_1812__Y ? p_s__axi__araddr.slice<7,2>().val() : p_rd__addr__latched.curr)) : value<6>{0u});
	}
	// cells $procdff$4396 $procmux$2575 $procmux$2572 $procmux$2569 $procmux$2567 $procmux$2564 $procmux$2561 $procmux$2557 $procmux$2555 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:741$sub$1826
	if (posedge_p_aclk) {
		p_rd__wait__cnt.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_679_24_logic__and_24_1811__Y ? p_rd__wait__cnt.curr : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_682_24_logic__and_24_1812__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_688_24_logic__and_24_1814__Y ? p_rd__wait__cnt.curr : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_693_24_eq_24_1815__Y ? value<4>{0x8u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_696_24_logic__and_24_1820__Y ? value<4>{0x2u} : p_rd__wait__cnt.curr))) : (p_rd__pending.curr ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_730_24_eq_24_1823__Y ? p_rd__wait__cnt.curr : sub_uu<4>(p_rd__wait__cnt.curr, value<4>{0x1u})) : p_rd__wait__cnt.curr))) : value<4>{0u});
	}
	// cells $procdff$4397 $procmux$3086 $procmux$3083 $procmux$3081
	if (posedge_p_aclk) {
		p_s__axi__awready.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_584_24_logic__and_24_1749__Y ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_578_24_logic__and_24_1748__Y ? value<1>{0x1u} : p_s__axi__awready.curr)) : value<1>{0x1u});
	}
	// cells $procdff$4398 $procmux$3079 $procmux$3076 $procmux$3074
	if (posedge_p_aclk) {
		p_s__axi__wready.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_589_24_logic__and_24_1750__Y ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_578_24_logic__and_24_1748__Y ? value<1>{0x1u} : p_s__axi__wready.curr)) : value<1>{0x1u});
	}
	// cells $procdff$4399 $procmux$3072 $procmux$3069 $procmux$3067 $procmux$3055 $procmux$3056_CMP0 $procmux$3060_CMP0 $procmux$3066_CMP0 $procmux$3053 $procmux$3058 $procmux$3064 $procmux$3062
	if (posedge_p_aclk) {
		p_s__axi__bresp.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0xau}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_626_24_logic__or_24_1793__Y ? value<2>{0x2u} : value<2>{0u}) : (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0x7u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_617_24_logic__or_24_1777__Y ? value<2>{0x2u} : value<2>{0u}) : (logic_not<1>(p_wr__addr.slice<7,2>().val()) ? (p_strb.slice<0>().val() ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_604_24_logic__or_24_1761__Y ? value<2>{0x2u} : value<2>{0u}) : value<2>{0u}) : value<2>{0u}))) : value<2>{0u}) : p_s__axi__bresp.curr) : value<2>{0u});
	}
	// cells $procdff$4400 $procmux$3046 $procmux$3043 $procmux$3041
	if (posedge_p_aclk) {
		p_s__axi__bvalid.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? value<1>{0x1u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_578_24_logic__and_24_1748__Y ? value<1>{0u} : p_s__axi__bvalid.curr)) : value<1>{0u});
	}
	// cells $procdff$4401 $procmux$3039 $procmux$3036 $procmux$3034 $procmux$3032 $procmux$3033_CMP0 $procmux$3030 $procmux$3028
	if (posedge_p_aclk) {
		p_soft__rst__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (logic_not<1>(p_wr__addr.slice<7,2>().val()) ? (p_strb.slice<0>().val() ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_604_24_logic__or_24_1761__Y ? p_soft__rst__r.curr : i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_528_24_ternary_24_1737__Y.slice<1>().val()) : p_soft__rst__r.curr) : p_soft__rst__r.curr) : p_soft__rst__r.curr) : p_soft__rst__r.curr) : value<1>{0u});
	}
	// cells $procdff$4402 $procmux$2806 $procmux$2803 $procmux$2801 $procmux$2799 $procmux$2800_CMP0 $procmux$2797 $procmux$2795
	if (posedge_p_aclk) {
		p_start__req__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (logic_not<1>(p_wr__addr.slice<7,2>().val()) ? (p_strb.slice<0>().val() ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_604_24_logic__or_24_1761__Y ? value<1>{0u} : i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_528_24_ternary_24_1737__Y.slice<0>().val()) : value<1>{0u}) : value<1>{0u}) : value<1>{0u}) : value<1>{0u}) : value<1>{0u});
	}
	// cells $procdff$4403 $procmux$2781 $procmux$2778 $procmux$2776 $procmux$2774 $procmux$2775_CMP0 $procmux$2772 $procmux$2770
	if (posedge_p_aclk) {
		p_replay__clear__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (logic_not<1>(p_wr__addr.slice<7,2>().val()) ? (p_strb.slice<0>().val() ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_604_24_logic__or_24_1761__Y ? value<1>{0u} : i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_528_24_ternary_24_1737__Y.slice<2>().val()) : value<1>{0u}) : value<1>{0u}) : value<1>{0u}) : value<1>{0u}) : value<1>{0u});
	}
	// cells $procdff$4404 $procmux$3014 $procmux$3011 $procmux$3009 $procmux$3007 $procmux$3008_CMP0 $procmux$3005 $procmux$3003
	if (posedge_p_aclk) {
		p_broadcast__prog__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (logic_not<1>(p_wr__addr.slice<7,2>().val()) ? (p_strb.slice<0>().val() ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_604_24_logic__or_24_1761__Y ? p_broadcast__prog__r.curr : i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_528_24_ternary_24_1737__Y.slice<3>().val()) : p_broadcast__prog__r.curr) : p_broadcast__prog__r.curr) : p_broadcast__prog__r.curr) : p_broadcast__prog__r.curr) : value<1>{0x1u});
	}
	// cells $procdff$4405 $procmux$2989 $procmux$2986 $procmux$2984 $procmux$2982 $procmux$2983_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:613$or$1765 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:613$and$1764 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:613$and$1763 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:613$not$1762
	if (posedge_p_aclk) {
		p_prog__len__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0x4u}) ? or_uu<32>(and_uu<32>(p_prog__len__r.curr, not_u<32>(p_mask)), and_uu<32>(p_wr__data, p_mask)).slice<14,0>().val() : p_prog__len__r.curr) : p_prog__len__r.curr) : p_prog__len__r.curr) : value<15>{0u});
	}
	// cells $procdff$4406 $procmux$2970 $procmux$2967 $procmux$2965 $procmux$2963 $procmux$2964_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:614$or$1769 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:614$and$1768 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:614$and$1767 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:614$not$1766
	if (posedge_p_aclk) {
		p_instr__addr__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0x5u}) ? or_uu<32>(and_uu<32>(p_instr__addr__r.curr, not_u<32>(p_mask)), and_uu<32>(p_wr__data, p_mask)).slice<14,0>().val() : i_procmux_24_2952__Y) : i_procmux_24_2952__Y) : i_procmux_24_2952__Y) : value<15>{0u});
	}
	// cells $procdff$4407 $procmux$2950 $procmux$2947 $procmux$2945 $procmux$2943 $procmux$2944_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:615$or$1773 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:615$and$1772 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:615$and$1771 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:615$not$1770
	if (posedge_p_aclk) {
		p_instr__hi__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0x6u}) ? or_uu<32>(and_uu<32>(p_instr__hi__r.curr, not_u<32>(p_mask)), and_uu<32>(p_wr__data, p_mask)) : p_instr__hi__r.curr) : p_instr__hi__r.curr) : p_instr__hi__r.curr) : value<32>{0u});
	}
	// cells $procdff$4408 $procmux$2756 $procmux$2753 $procmux$2751 $procmux$2749 $procmux$2750_CMP0 $procmux$2747
	if (posedge_p_aclk) {
		p_instr__we__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0x7u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_617_24_logic__or_24_1777__Y ? value<1>{0u} : value<1>{0x1u}) : value<1>{0u}) : value<1>{0u}) : value<1>{0u}) : value<1>{0u});
	}
	// cells $procdff$4409 $procmux$2933 $procmux$2930 $procmux$2928 $procmux$2926 $procmux$2927_CMP0 $procmux$2924
	if (posedge_p_aclk) {
		p_instr__wdata__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0x7u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_617_24_logic__or_24_1777__Y ? p_instr__wdata__r.curr : i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_528_24_ternary_24_1737__Y.slice<26,0>().val()) : p_instr__wdata__r.curr) : p_instr__wdata__r.curr) : p_instr__wdata__r.curr) : value<27>{0u});
	}
	// cells $procdff$4410 $procmux$2914 $procmux$2911 $procmux$2909 $procmux$2907 $procmux$2908_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:623$or$1781 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:623$and$1780 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:623$and$1779 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:623$not$1778
	if (posedge_p_aclk) {
		p_slot__lane__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0x8u}) ? or_uu<32>(and_uu<32>(p_slot__lane__r.curr, not_u<32>(p_mask)), and_uu<32>(p_wr__data, p_mask)).slice<7,0>().val() : p_slot__lane__r.curr) : p_slot__lane__r.curr) : p_slot__lane__r.curr) : value<8>{0u});
	}
	// cells $procdff$4411 $procmux$2899 $procmux$2896 $procmux$2894 $procmux$2892 $procmux$2893_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:624$or$1785 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:624$and$1784 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:624$and$1783 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:624$not$1782
	if (posedge_p_aclk) {
		p_slot__addr__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0x9u}) ? or_uu<32>(and_uu<32>(p_slot__addr__r.curr, not_u<32>(p_mask)), and_uu<32>(p_wr__data, p_mask)).slice<8,0>().val() : i_procmux_24_2885__Y) : i_procmux_24_2885__Y) : i_procmux_24_2885__Y) : value<9>{0u});
	}
	// cells $procdff$4412 $procmux$2883 $procmux$2880 $procmux$2878 $procmux$2876 $procmux$2877_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:632$or$1797 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:632$and$1796 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:632$and$1795 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:632$not$1794
	if (posedge_p_aclk) {
		p_slot__ctx__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0xcu}) ? or_uu<32>(and_uu<32>(p_slot__ctx__r.curr, not_u<32>(p_mask)), and_uu<32>(p_wr__data, p_mask)).slice<3,0>().val() : p_slot__ctx__r.curr) : p_slot__ctx__r.curr) : p_slot__ctx__r.curr) : value<4>{0u});
	}
	// cells $procdff$4413 $procmux$2871 $procmux$2868 $procmux$2866 $procmux$2864 $procmux$2865_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:633$or$1801 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:633$and$1800 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:633$and$1799 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:633$not$1798
	if (posedge_p_aclk) {
		p_slot__cluster__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0xdu}) ? or_uu<32>(and_uu<32>(p_slot__cluster__r.curr, not_u<32>(p_mask)), and_uu<32>(p_wr__data, p_mask)).slice<7,0>().val() : p_slot__cluster__r.curr) : p_slot__cluster__r.curr) : p_slot__cluster__r.curr) : value<8>{0u});
	}
	// cells $procdff$4414 $procmux$2737 $procmux$2734 $procmux$2732 $procmux$2730 $procmux$2731_CMP0 $procmux$2728
	if (posedge_p_aclk) {
		p_slot__we__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0xau}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_626_24_logic__or_24_1793__Y ? value<1>{0u} : value<1>{0x1u}) : value<1>{0u}) : value<1>{0u}) : value<1>{0u}) : value<1>{0u});
	}
	// cells $procdff$4415 $procmux$2860 $procmux$2857 $procmux$2855 $procmux$2853 $procmux$2854_CMP0 $procmux$2851
	if (posedge_p_aclk) {
		p_slot__wdata__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0xau}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_626_24_logic__or_24_1793__Y ? p_slot__wdata__r.curr : i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_528_24_ternary_24_1737__Y) : p_slot__wdata__r.curr) : p_slot__wdata__r.curr) : p_slot__wdata__r.curr) : value<32>{0u});
	}
	// cells $procdff$4416 $procmux$2844 $procmux$2841 $procmux$2839 $procmux$2837 $procmux$2838_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:635$or$1805 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:635$and$1804 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:635$and$1803 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:635$not$1802
	if (posedge_p_aclk) {
		p_epoch__id__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0x12u}) ? or_uu<32>(and_uu<32>(p_epoch__id__r.curr, not_u<32>(p_mask)), and_uu<32>(p_wr__data, p_mask)).slice<15,0>().val() : p_epoch__id__r.curr) : p_epoch__id__r.curr) : p_epoch__id__r.curr) : value<16>{0u});
	}
	// cells $procdff$4417 $procmux$2721 $procmux$2718 $procmux$2716 $procmux$2714 $procmux$2715_CMP0
	if (posedge_p_aclk) {
		p_replay__pop__req__r.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_602_24_reduce__or_24_1755__Y ? (eq_uu<1>(p_wr__addr.slice<7,2>().val(), value<6>{0x11u}) ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u}) : value<1>{0u}) : value<1>{0u});
	}
	// cells $procdff$4418 $procmux$2835 $procmux$2832
	if (posedge_p_aclk) {
		p_strb__latched.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_589_24_logic__and_24_1750__Y ? p_s__axi__wstrb : p_strb__latched.curr) : p_strb__latched.curr);
	}
	// cells $procdff$4419 $procmux$2830 $procmux$2827 $procmux$2825
	if (posedge_p_aclk) {
		p_aw__seen.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_584_24_logic__and_24_1749__Y ? value<1>{0x1u} : p_aw__seen.curr)) : value<1>{0u});
	}
	// cells $procdff$4420 $procmux$2823 $procmux$2820 $procmux$2818
	if (posedge_p_aclk) {
		p_w__seen.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_596_24_logic__and_24_1754__Y ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_589_24_logic__and_24_1750__Y ? value<1>{0x1u} : p_w__seen.curr)) : value<1>{0u});
	}
	// cells $procdff$4421 $procmux$2816 $procmux$2813
	if (posedge_p_aclk) {
		p_aw__latched.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_584_24_logic__and_24_1749__Y ? p_s__axi__awaddr : p_aw__latched.curr) : value<8>{0u});
	}
	// cells $procdff$4422 $procmux$2811 $procmux$2808
	if (posedge_p_aclk) {
		p_w__latched.next = (p_aresetn ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_589_24_logic__and_24_1750__Y ? p_s__axi__wdata : p_w__latched.curr) : value<32>{0u});
	}
	// cells $procdff$4423 $procmux$3346 $procmux$3343 $procmux$3344_CMP0 $procmux$3341
	if (posedge_p_aclk) {
		p_active__epoch.next = (p_core__rst ? value<16>{0u} : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? p_epoch__id__r.curr : p_active__epoch.curr) : p_active__epoch.curr));
	}
	// cells $procdff$4424 $procmux$3334 $procmux$3331 $procmux$3332_CMP0 $procmux$3329 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:340$add$1707
	if (posedge_p_aclk) {
		p_batch__count__r.next = (p_core__rst ? value<16>{0u} : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? add_uu<16>(p_batch__count__r.curr, value<16>{0x1u}) : p_batch__count__r.curr) : p_batch__count__r.curr));
	}
	// cells $procdff$4425 $procmux$3322 $procmux$3305 $procmux$3306_CMP0 $procmux$3310_CMP0 $procmux$3313_CMP0 $procmux$3317_CMP0 $procmux$3320_CMP0 $procmux$3303 $procmux$3301 $procmux$3308 $procmux$3311 $procmux$3315 $procmux$3318
	if (posedge_p_aclk) {
		p_batch__state.next = (p_core__rst ? value<3>{0u} : (eq_uu<1>(p_batch__state.curr, value<3>{0x4u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_372_24_shiftx_24_1721__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_373_24_eq_24_1723__Y ? value<3>{0u} : value<3>{0x3u}) : p_batch__state.curr) : (eq_uu<1>(p_batch__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_366_24_ge_24_1711__Y ? value<3>{0x4u} : p_batch__state.curr) : (eq_uu<1>(p_batch__state.curr, value<3>{0x2u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_274_24_reduce__or_24_1678__Y ? p_batch__state.curr : value<3>{0x3u}) : (eq_uu<1>(p_batch__state.curr, value<3>{0x1u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_352_24_eq_24_1708__Y ? value<3>{0x2u} : p_batch__state.curr) : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? value<3>{0x1u} : p_batch__state.curr) : value<3>{0u}))))));
	}
	// cells $procdff$4426 $procmux$3297 $procmux$3291 $procmux$3292_CMP0 $procmux$3295_CMP0 $procmux$3289 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:355$add$1709 $procmux$3293
	if (posedge_p_aclk) {
		p_launch__cnt.next = (p_core__rst ? value<4>{0u} : (eq_uu<1>(p_batch__state.curr, value<3>{0x1u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_352_24_eq_24_1708__Y ? p_launch__cnt.curr : add_uu<4>(p_launch__cnt.curr, value<4>{0x1u})) : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? value<4>{0u} : p_launch__cnt.curr) : p_launch__cnt.curr)));
	}
	// cells $procdff$4427 $procmux$3282 $procmux$3276 $procmux$3277_CMP0 $procmux$3280_CMP0 $procmux$3274 $procmux$3272 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:377$add$1724 $procmux$3278
	if (posedge_p_aclk) {
		p_drain__cluster__idx.next = (p_core__rst ? value<8>{0u} : (eq_uu<1>(p_batch__state.curr, value<3>{0x4u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_372_24_shiftx_24_1721__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_373_24_eq_24_1723__Y ? p_drain__cluster__idx.curr : add_uu<8>(p_drain__cluster__idx.curr, value<8>{0x1u})) : p_drain__cluster__idx.curr) : (eq_uu<1>(p_batch__state.curr, value<3>{0x2u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_274_24_reduce__or_24_1678__Y ? p_drain__cluster__idx.curr : value<8>{0u}) : p_drain__cluster__idx.curr)));
	}
	// cells $procdff$4428 $procmux$3186 $procmux$3171 $procmux$3168 $procmux$3169_CMP0 $procmux$3096 $procmux$3093 $procmux$3094_CMP0 $procmux$3091 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:367$shift$1719 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:367$neg$1718
	if (posedge_p_aclk) {
		p_drain__start__vec.next = (p_core__rst ? value<3>{0u} : (p_core__rst ? value<3>{0u} : (eq_uu<1>(p_batch__state.curr, value<3>{0x3u}) ? (p_core__rst ? value<3>{0u} : (eq_uu<1>(p_batch__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_366_24_ge_24_1711__Y ? shift_us<3>(value<1>{0x1u}, neg_s<9>(value<1>{0u}.concat(p_drain__cluster__idx.curr).val())) : value<3>{0u}) : value<3>{0u})) : value<3>{0u})));
	}
	// cells $procdff$4429 $procmux$3183 $procmux$3180 $procmux$3181_CMP0 $procmux$3178
	if (posedge_p_aclk) {
		p_start__broadcast__r.next = (p_core__rst ? value<1>{0u} : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u}));
	}
	// cells $procdff$4430 $procmux$3268 $procmux$3262 $procmux$3263_CMP0 $procmux$3266_CMP0 $procmux$3260 $procmux$3258 $procmux$3264
	if (posedge_p_aclk) {
		p_done__sticky__r.next = (p_core__rst ? value<1>{0u} : (eq_uu<1>(p_batch__state.curr, value<3>{0x4u}) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_372_24_shiftx_24_1721__Y ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_373_24_eq_24_1723__Y ? value<1>{0x1u} : p_done__sticky__r.curr) : p_done__sticky__r.curr) : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? value<1>{0u} : p_done__sticky__r.curr) : p_done__sticky__r.curr)));
	}
	// cells $procdff$4431 $procmux$3254 $procmux$3251 $procmux$3252_CMP0 $procmux$3249
	if (posedge_p_aclk) {
		p_cycle__count__r.next = (p_core__rst ? value<64>{0u,0u} : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? value<64>{0u,0u} : i_procmux_24_3242__Y) : i_procmux_24_3242__Y));
	}
	// cells $procdff$4432 $procmux$3164 $procmux$3161 $procmux$3162_CMP0 $procmux$3159 $procmux$3147 $procmux$3144 $procmux$3145_CMP0 $procmux$3142 $procmux$3123 $procmux$3120 $procmux$3121_CMP0 $procmux$3118
	if (posedge_p_aclk) {
		p_cluster__fault__sticky__r.next = (p_core__rst ? value<1>{0u} : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? value<1>{0u} : i_procmux_24_3111__Y) : i_procmux_24_3111__Y)).concat((p_core__rst ? value<1>{0u} : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? value<1>{0u} : i_procmux_24_3135__Y) : i_procmux_24_3135__Y))).concat((p_core__rst ? value<1>{0u} : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? value<1>{0u} : i_procmux_24_3152__Y) : i_procmux_24_3152__Y))).val();
	}
	// cells $procdff$4433 $procmux$3234 $procmux$3231 $procmux$3232_CMP0 $procmux$3229
	if (posedge_p_aclk) {
		p_gate0__sticky__r.next = (p_core__rst ? value<1>{0u} : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? value<1>{0u} : i_procmux_24_3222__Y) : i_procmux_24_3222__Y));
	}
	// cells $procdff$4434 $procmux$3213 $procmux$3210 $procmux$3211_CMP0 $procmux$3208
	if (posedge_p_aclk) {
		p_ovf__unf__sticky__r.next = (p_core__rst ? value<1>{0u} : (logic_not<1>(p_batch__state.curr) ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_335_24_logic__and_24_1706__Y ? value<1>{0u} : i_procmux_24_3201__Y) : i_procmux_24_3201__Y));
	}
	// cells $procdff$4435 $procmux$3192 $procmux$3240 $procmux$3237
	if (posedge_p_aclk) {
		p_ci.next = (p_core__rst ? p_ci.curr : (p_core__rst ? value<32>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_321_24_eq_24_1692__Y ? value<32>{0x3u} : p_ci.curr)));
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:298.5-386.8
	// cell $procdff$4436
	if (posedge_p_aclk) {
		i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_367_24_1648.next = value<8>{0u};
	}
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:298.5-386.8
	// cell $procdff$4437
	if (posedge_p_aclk) {
		i_lookahead_5c_drain__start__vec_24_1684.next = value<3>{0u};
	}
	// cells $procdff$4438 $procmux$3424 $procmux$3421 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:207$add$1667
	if (posedge_p_aclk) {
		p_fifo__wr__ptr.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y ? value<9>{0u} : (p_fifo__do__push ? add_uu<9>(p_fifo__wr__ptr.curr, value<9>{0x1u}) : p_fifo__wr__ptr.curr));
	}
	// cells $procdff$4439 $procmux$3419 $procmux$3416 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:211$add$1669
	if (posedge_p_aclk) {
		p_fifo__rd__ptr.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y ? value<9>{0u} : (p_fifo__do__pop ? add_uu<9>(p_fifo__rd__ptr.curr, value<9>{0x1u}) : p_fifo__rd__ptr.curr));
	}
	// cells $procdff$4440 $procmux$3367 $procmux$3363 $procmux$3364_CMP0 $procmux$3365_CMP0 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:216$sub$1671 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:215$add$1670
	if (posedge_p_aclk) {
		p_fifo__count.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y ? value<10>{0u} : (eq_uu<1>(p_fifo__do__push.concat(p_fifo__do__pop).val(), value<2>{0x1u}) ? sub_uu<10>(p_fifo__count.curr, value<10>{0x1u}) : (eq_uu<1>(p_fifo__do__push.concat(p_fifo__do__pop).val(), value<2>{0x2u}) ? add_uu<10>(p_fifo__count.curr, value<10>{0x1u}) : p_fifo__count.curr)));
	}
	// cells $procdff$4441 $procmux$3414 $procmux$3411 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:202$logic_and$1666
	if (posedge_p_aclk) {
		p_replay__overflow__err__r.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y ? value<1>{0u} : (logic_and<1>(p_fifo__push__req, p_fifo__full) ? value<1>{0x1u} : p_replay__overflow__err__r.curr));
	}
	// cells $procdff$4442 $procmux$3409 $procmux$3406 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:208$add$1668
	if (posedge_p_aclk) {
		p_replay__total__pushed__r.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y ? value<16>{0u} : (p_fifo__do__push ? add_uu<16>(p_replay__total__pushed__r.curr, value<16>{0x1u}) : p_replay__total__pushed__r.curr));
	}
	// cells $procdff$4443 $procmux$3404 $procmux$3401 $procmux$3399 $procmux$3396 $procmux$3392 $procmux$3389
	if (posedge_p_aclk) {
		p_peek__word__r.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y ? value<64>{0u,0u} : (p_fifo__do__pop ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_223_24_logic__and_24_1674__Y ? value<64>{0u,0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_227_24_logic__and_24_1676__Y ? p_active__epoch.curr.concat(p_drain__cluster__idx.curr).concat(value<4>{0u}).concat(i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__DATA.slice<29,15>()).concat(value<6>{0u}).concat(i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__DATA.slice<14,0>()).val() : p_peek__word__r.curr)) : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_236_24_logic__and_24_1677__Y ? p_active__epoch.curr.concat(p_drain__cluster__idx.curr).concat(value<4>{0u}).concat(i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__DATA.slice<29,15>()).concat(value<6>{0u}).concat(i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__DATA.slice<14,0>()).val() : (p_peek__prefetch__d.curr ? p_bram__rdata : p_peek__word__r.curr))));
	}
	// cells $procdff$4444 $procmux$3387 $procmux$3384 $procmux$3382 $procmux$3379 $procmux$3375 $procmux$3372
	if (posedge_p_aclk) {
		p_peek__valid__r.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y ? value<1>{0u} : (p_fifo__do__pop ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_223_24_logic__and_24_1674__Y ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_227_24_logic__and_24_1676__Y ? value<1>{0x1u} : value<1>{0u})) : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_236_24_logic__and_24_1677__Y ? value<1>{0x1u} : (p_peek__prefetch__d.curr ? value<1>{0x1u} : p_peek__valid__r.curr))));
	}
	// cells $procdff$4445 $procmux$3360 $procmux$3357 $procmux$3355 $procmux$3352
	if (posedge_p_aclk) {
		p_peek__prefetch__d.next = (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_187_24_logic__or_24_1665__Y ? value<1>{0u} : (p_fifo__do__pop ? (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_223_24_logic__and_24_1674__Y ? value<1>{0u} : (i_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_227_24_logic__and_24_1676__Y ? value<1>{0u} : value<1>{0x1u})) : value<1>{0u}));
	}
	return converged;
}

void p_eml__f2__champion__axi__top::debug_eval() {
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:649.36-649.51
	value<2> i_mem2reg__rd_24__5c_sll__rev__hostout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_649_24_1650__ADDR;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:280.33-280.48
	value<2> i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__ADDR;
	// connection
	p_sll__rev__busy.slice<2>() = p_slr__cluster_5b_2_5d__2e_rev__s2__busy.curr;
	// connection
	p_sll__rev__busy.slice<1>() = p_slr__cluster_5b_1_5d__2e_rev__s2__busy.curr;
	// connection
	p_sll__rev__busy.slice<0>() = p_slr__cluster_5b_0_5d__2e_rev__s2__busy.curr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:152.29-152.57
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:152$sub$1655
	p_fifo__free = sub_uu<10>(value<10>{0x200u}, p_fifo__count.curr);
	// connection
	p_any__cluster__busy = reduce_or<1>(p_sll__rev__busy);
	// connection
	p_fifo__full = eq_uu<1>(p_fifo__count.curr, value<10>{0x200u});
	// connection
	p_top__busy = logic_or<1>(reduce_bool<1>(p_batch__state.curr), p_any__cluster__busy);
	// connection
	p_replay__admission__stall = logic_or<1>(p_fifo__full, lt_uu<1>(p_fifo__free, value<10>{0x60u}));
	// connection
	p_wr__data = (p_w__seen.curr ? p_w__latched.curr : p_s__axi__wdata);
	// connection
	p_sll__rev__rep__valid.slice<2>() = p_slr__cluster_5b_2_5d__2e_rev__s2__rval.curr;
	// connection
	p_sll__rev__rep__valid.slice<1>() = p_slr__cluster_5b_1_5d__2e_rev__s2__rval.curr;
	// connection
	p_sll__rev__rep__valid.slice<0>() = p_slr__cluster_5b_0_5d__2e_rev__s2__rval.curr;
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:530.23-530.58
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:530$ternary$1738
	p_strb = (p_w__seen.curr ? p_strb__latched.curr : p_s__axi__wstrb);
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:532$logic_or$1743 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:533$gt$1742 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:532$logic_or$1741 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:533$eq$1740 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:532$logic_or$1739
	p_invalid__start = logic_or<1>(logic_or<1>(logic_or<1>(p_top__busy, p_replay__admission__stall), logic_not<1>(p_prog__len__r.curr)), gt_uu<1>(p_prog__len__r.curr, value<32>{0x47aau}));
	// connection
	i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__ADDR = p_drain__cluster__idx.curr.slice<1,0>().val();
	// connection
	i_mem2reg__rd_24__5c_sll__rev__hostout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_649_24_1650__ADDR = p_slot__cluster__r.curr.slice<1,0>().val();
	// connection
	p_fifo__empty = logic_not<1>(p_fifo__count.curr);
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:278$ternary$1683 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:278$eq$1681 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:279$shiftx$1682
	p_cur__rep__valid = (eq_uu<1>(p_batch__state.curr, value<3>{0x4u}) ? shiftx_uu<1>(p_sll__rev__rep__valid, p_drain__cluster__idx.curr) : value<1>{0u});
	// connection
	p_core__rst = or_uu<1>(not_u<1>(p_aresetn), p_soft__rst__r.curr);
	// connection
	p_mask = p_strb.slice<3>().val().repeat<7>().concat(p_strb.slice<3,2>()).concat(p_strb.slice<2>().val().repeat<6>()).concat(p_strb.slice<2,1>()).concat(p_strb.slice<1>().val().repeat<6>()).concat(p_strb.slice<1,0>()).concat(p_strb.slice<0>().val().repeat<7>()).val();
	// connection
	p_cur__rep__pay = (eq_uu<1>(i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__ADDR, value<2>{0x2u}) ? p_slr__cluster_5b_2_5d__2e_rev__s2__rpay.curr : (eq_uu<1>(i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__ADDR, value<2>{0x1u}) ? p_slr__cluster_5b_1_5d__2e_rev__s2__rpay.curr : (logic_not<1>(i_mem2reg__rd_24__5c_sll__rev__rep__pay_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_280_24_1649__ADDR) ? p_slr__cluster_5b_0_5d__2e_rev__s2__rpay.curr : value<30>{0u})));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:168$logic_and$1661 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:168$logic_not$1660
	p_fifo__do__pop = logic_and<1>(p_replay__pop__req__r.curr, logic_not<1>(p_fifo__empty));
	// connection
	p_cur__rep__pc = p_cur__rep__pay.slice<14,0>().val();
	// connection
	p_cur__rep__flags = p_cur__rep__pay.slice<17,15>().val();
	// connection
	p_cur__rep__lane = p_cur__rep__pay.slice<25,18>().val();
	// connection
	p_cur__rep__ctx = p_cur__rep__pay.slice<29,26>().val();
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:167$logic_and$1659 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:167$logic_not$1658
	p_fifo__do__push = logic_and<1>(p_cur__rep__valid, logic_not<1>(p_fifo__full));
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:527.28-527.63
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:527$ternary$1736
	p_wr__addr = (p_aw__seen.curr ? p_aw__latched.curr : p_s__axi__awaddr);
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:525$logic_and$1735 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:526$logic_or$1734 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:526$logic_and$1733 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:525$logic_or$1732 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:525$logic_and$1731
	p_do__write = logic_and<1>(logic_or<1>(p_aw__seen.curr, logic_and<1>(p_s__axi__awvalid, p_s__axi__awready.curr)), logic_or<1>(p_w__seen.curr, logic_and<1>(p_s__axi__wvalid, p_s__axi__wready.curr)));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:518$logic_or$1730 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:519$logic_and$1729 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:519$eq$1728 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:519$logic_and$1727 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:518$logic_and$1726 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:518$eq$1725
	p_slot__read = logic_or<1>(logic_and<1>(p_rd__pending.curr, eq_uu<1>(p_rd__addr__latched.curr, value<6>{0xbu})), logic_and<1>(logic_and<1>(p_s__axi__arvalid, p_s__axi__arready.curr), eq_uu<1>(p_s__axi__araddr.slice<7,2>().val(), value<6>{0xbu})));
	// connection
	p_sll__rev__drain__done.slice<2>() = p_slr__cluster_5b_2_5d__2e_rev__s2__ddone.curr;
	// connection
	p_sll__rev__drain__done.slice<1>() = p_slr__cluster_5b_1_5d__2e_rev__s2__ddone.curr;
	// connection
	p_sll__rev__drain__done.slice<0>() = p_slr__cluster_5b_0_5d__2e_rev__s2__ddone.curr;
	// connection
	p_fifo__push__data = p_active__epoch.curr.concat(p_drain__cluster__idx.curr).concat(value<4>{0u}).concat(p_cur__rep__ctx).concat(p_cur__rep__lane).concat(p_cur__rep__flags).concat(value<6>{0u}).concat(p_cur__rep__pc).val();
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:170$ternary$1663 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:170$add$1662
	p_bram__raddr = (p_fifo__do__pop ? add_uu<9>(p_fifo__rd__ptr.curr, value<9>{0x1u}) : p_fifo__rd__ptr.curr);
	// cells \u_replay_bram $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:170$ternary$1663 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:170$add$1662
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14
	// cell \slr_cluster[2].u_cluster
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14
	// cell \slr_cluster[1].u_cluster
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14
	// cell \slr_cluster[0].u_cluster
	// connection
	p_low__cluster__faults = value<13>{0u}.concat(p_cluster__fault__sticky__r.curr).val();
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$logic_and$1845 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$eq$1844
	p_slr__cluster_5b_2_5d__2e_load__this = logic_and<1>(p_slot__we__r.curr, eq_uu<1>(p_slot__cluster__r.curr, value<8>{0x2u}));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_and$1843 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_or$1842 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$eq$1841
	p_slr__cluster_5b_2_5d__2e_iw__this = logic_and<1>(p_instr__we__r.curr, logic_or<1>(p_broadcast__prog__r.curr, eq_uu<1>(p_slot__cluster__r.curr, value<8>{0x2u})));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$logic_and$1838 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$eq$1837
	p_slr__cluster_5b_1_5d__2e_load__this = logic_and<1>(p_slot__we__r.curr, eq_uu<1>(p_slot__cluster__r.curr, value<8>{0x1u}));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_and$1836 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_or$1835 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$eq$1834
	p_slr__cluster_5b_1_5d__2e_iw__this = logic_and<1>(p_instr__we__r.curr, logic_or<1>(p_broadcast__prog__r.curr, eq_uu<1>(p_slot__cluster__r.curr, value<8>{0x1u})));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$logic_and$1831 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409$eq$1830
	p_slr__cluster_5b_0_5d__2e_load__this = logic_and<1>(p_slot__we__r.curr, logic_not<1>(p_slot__cluster__r.curr));
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_and$1829 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$logic_or$1828 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408$eq$1827
	p_slr__cluster_5b_0_5d__2e_iw__this = logic_and<1>(p_instr__we__r.curr, logic_or<1>(p_broadcast__prog__r.curr, logic_not<1>(p_slot__cluster__r.curr)));
	// connection
	p_cluster__fault__ext = value<16>{0x200u}.concat(p_low__cluster__faults).val();
	// connection
	p_cluster__busy__ext = value<29>{0u}.concat(p_sll__rev__busy).val();
	// \src: hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:658.9-658.20
	// cell $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:658$not$1808
	p_status__word = value<24>{0x210302u}.concat(p_replay__admission__stall).concat(p_replay__overflow__err__r.curr).concat(p_fifo__full).concat(not_u<1>(p_fifo__empty)).concat(p_ovf__unf__sticky__r.curr).concat(p_gate0__sticky__r.curr).concat(p_done__sticky__r.curr).concat(p_top__busy).val();
	// cells $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:648$ternary$1807 $hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:648$lt$1806 $procmux$2545 $procmux$2546_CMP0 $procmux$2547_CMP0 $procmux$2548_CMP0
	p_selected__hostout = (lt_uu<1>(p_slot__cluster__r.curr, value<8>{0x3u}) ? (eq_uu<1>(i_mem2reg__rd_24__5c_sll__rev__hostout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_649_24_1650__ADDR, value<2>{0x2u}) ? p_slr__cluster_5b_2_5d__2e_rev__s2__hout.curr : (eq_uu<1>(i_mem2reg__rd_24__5c_sll__rev__hostout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_649_24_1650__ADDR, value<2>{0x1u}) ? p_slr__cluster_5b_1_5d__2e_rev__s2__hout.curr : (logic_not<1>(i_mem2reg__rd_24__5c_sll__rev__hostout_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_649_24_1650__ADDR) ? p_slr__cluster_5b_0_5d__2e_rev__s2__hout.curr : value<32>{0u}))) : value<32>{0u});
}

CXXRTL_EXTREMELY_COLD
void p_eml__f2__champion__axi__top::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "eml_f2_champion_axi_top", metadata_map({
			{ "dynports", INT64_C(1) },
			{ "top", UINT64_C(1) },
			{ "src", "hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:84.1-746.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		items->add(path, "lookahead\\drain_start_vec$1684", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:367.21-367.36\000", i_lookahead_5c_drain__start__vec_24_1684, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "sll_rev_rep_pay[2]", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:272.27-272.42\000", debug_alias(), p_slr__cluster_5b_2_5d__2e_rev__s2__rpay);
		items->add(path, "sll_rev_rep_pay[1]", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:272.27-272.42\000", debug_alias(), p_slr__cluster_5b_1_5d__2e_rev__s2__rpay);
		items->add(path, "sll_rev_rep_pay[0]", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:272.27-272.42\000", debug_alias(), p_slr__cluster_5b_0_5d__2e_rev__s2__rpay);
		items->add(path, "sll_rev_sticky[2]", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:270.27-270.41\000", debug_alias(), p_slr__cluster_5b_2_5d__2e_rev__s2__stky);
		items->add(path, "sll_rev_sticky[1]", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:270.27-270.41\000", debug_alias(), p_slr__cluster_5b_1_5d__2e_rev__s2__stky);
		items->add(path, "sll_rev_sticky[0]", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:270.27-270.41\000", debug_alias(), p_slr__cluster_5b_0_5d__2e_rev__s2__stky);
		items->add(path, "sll_rev_hostout[2]", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:269.27-269.42\000", debug_alias(), p_slr__cluster_5b_2_5d__2e_rev__s2__hout);
		items->add(path, "sll_rev_hostout[1]", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:269.27-269.42\000", debug_alias(), p_slr__cluster_5b_1_5d__2e_rev__s2__hout);
		items->add(path, "sll_rev_hostout[0]", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:269.27-269.42\000", debug_alias(), p_slr__cluster_5b_0_5d__2e_rev__s2__hout);
		items->add(path, "slr_cluster[2].rev_s2_rpay", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.65-483.76\000", p_slr__cluster_5b_2_5d__2e_rev__s2__rpay, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s1_rpay", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.51-483.62\000", p_slr__cluster_5b_2_5d__2e_rev__s1__rpay, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s2_rval", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.65-482.76\000", p_slr__cluster_5b_2_5d__2e_rev__s2__rval, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s1_rval", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.51-482.62\000", p_slr__cluster_5b_2_5d__2e_rev__s1__rval, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s2_stky", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.65-481.76\000", p_slr__cluster_5b_2_5d__2e_rev__s2__stky, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s1_stky", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.51-481.62\000", p_slr__cluster_5b_2_5d__2e_rev__s1__stky, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s2_hout", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.65-480.76\000", p_slr__cluster_5b_2_5d__2e_rev__s2__hout, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s1_hout", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.51-480.62\000", p_slr__cluster_5b_2_5d__2e_rev__s1__hout, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s2_ddone", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.65-479.77\000", p_slr__cluster_5b_2_5d__2e_rev__s2__ddone, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s1_ddone", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.51-479.63\000", p_slr__cluster_5b_2_5d__2e_rev__s1__ddone, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s2_busy", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.65-478.76\000", p_slr__cluster_5b_2_5d__2e_rev__s2__busy, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].rev_s1_busy", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.51-478.62\000", p_slr__cluster_5b_2_5d__2e_rev__s1__busy, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].c_rep_pc", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:446.25-446.33\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__rep__pc);
		items->add(path, "slr_cluster[2].c_rep_flags", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:445.25-445.36\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__rep__flags);
		items->add(path, "slr_cluster[2].c_rep_lane", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:444.25-444.35\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__rep__lane);
		items->add(path, "slr_cluster[2].c_rep_ctx", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:443.25-443.34\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__rep__ctx);
		items->add(path, "slr_cluster[2].c_rep_valid", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:442.25-442.36\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__rep__valid);
		items->add(path, "slr_cluster[2].c_sticky", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:441.25-441.33\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__sticky);
		items->add(path, "slr_cluster[2].c_hostout", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:440.25-440.34\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__hostout);
		items->add(path, "slr_cluster[2].c_drain_done", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.63-439.75\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__drain__done);
		items->add(path, "slr_cluster[2].c_drain_busy", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.49-439.61\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__drain__busy);
		items->add(path, "slr_cluster[2].c_compute_done", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.33-439.47\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__compute__done);
		items->add(path, "slr_cluster[2].c_busy", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.25-439.31\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_c__busy);
		items->add(path, "slr_cluster[2].load_this", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409.18-409.27\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_load__this);
		items->add(path, "slr_cluster[2].iw_this", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408.18-408.25\000", debug_eval_outline, p_slr__cluster_5b_2_5d__2e_iw__this);
		items->add(path, "slr_cluster[2].fwd_s2_hdata", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.65-406.77\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__hdata, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_hdata", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.51-406.63\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__hdata, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s2_haddr", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.65-405.77\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__haddr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_haddr", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.51-405.63\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__haddr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s2_lane", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.65-404.76\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__lane, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_lane", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.51-404.62\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__lane, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s2_load", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.65-403.76\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__load, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_load", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.51-403.62\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__load, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s2_ins", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.65-402.75\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__ins, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_ins", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.51-402.61\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__ins, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s2_ia", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.65-401.74\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__ia, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_ia", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.51-401.60\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__ia, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s2_iw", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.65-400.74\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__iw, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_iw", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.51-400.60\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__iw, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s2_len", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.65-399.75\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__len, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_len", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.51-399.61\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__len, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s2_drain", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.65-398.77\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__drain, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_drain", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.51-398.63\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__drain, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s2_start", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.65-397.77\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__start, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_start", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.51-397.63\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__start, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s2_rst", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.65-396.75\000", p_slr__cluster_5b_2_5d__2e_fwd__s2__rst, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[2].fwd_s1_rst", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.51-396.61\000", p_slr__cluster_5b_2_5d__2e_fwd__s1__rst, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s2_rpay", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.65-483.76\000", p_slr__cluster_5b_1_5d__2e_rev__s2__rpay, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s1_rpay", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.51-483.62\000", p_slr__cluster_5b_1_5d__2e_rev__s1__rpay, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s2_rval", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.65-482.76\000", p_slr__cluster_5b_1_5d__2e_rev__s2__rval, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s1_rval", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.51-482.62\000", p_slr__cluster_5b_1_5d__2e_rev__s1__rval, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s2_stky", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.65-481.76\000", p_slr__cluster_5b_1_5d__2e_rev__s2__stky, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s1_stky", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.51-481.62\000", p_slr__cluster_5b_1_5d__2e_rev__s1__stky, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s2_hout", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.65-480.76\000", p_slr__cluster_5b_1_5d__2e_rev__s2__hout, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s1_hout", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.51-480.62\000", p_slr__cluster_5b_1_5d__2e_rev__s1__hout, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s2_ddone", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.65-479.77\000", p_slr__cluster_5b_1_5d__2e_rev__s2__ddone, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s1_ddone", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.51-479.63\000", p_slr__cluster_5b_1_5d__2e_rev__s1__ddone, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s2_busy", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.65-478.76\000", p_slr__cluster_5b_1_5d__2e_rev__s2__busy, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].rev_s1_busy", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.51-478.62\000", p_slr__cluster_5b_1_5d__2e_rev__s1__busy, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].c_rep_pc", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:446.25-446.33\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__rep__pc);
		items->add(path, "slr_cluster[1].c_rep_flags", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:445.25-445.36\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__rep__flags);
		items->add(path, "slr_cluster[1].c_rep_lane", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:444.25-444.35\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__rep__lane);
		items->add(path, "slr_cluster[1].c_rep_ctx", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:443.25-443.34\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__rep__ctx);
		items->add(path, "slr_cluster[1].c_rep_valid", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:442.25-442.36\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__rep__valid);
		items->add(path, "slr_cluster[1].c_sticky", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:441.25-441.33\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__sticky);
		items->add(path, "slr_cluster[1].c_hostout", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:440.25-440.34\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__hostout);
		items->add(path, "slr_cluster[1].c_drain_done", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.63-439.75\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__drain__done);
		items->add(path, "slr_cluster[1].c_drain_busy", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.49-439.61\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__drain__busy);
		items->add(path, "slr_cluster[1].c_compute_done", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.33-439.47\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__compute__done);
		items->add(path, "slr_cluster[1].c_busy", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.25-439.31\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_c__busy);
		items->add(path, "slr_cluster[1].load_this", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409.18-409.27\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_load__this);
		items->add(path, "slr_cluster[1].iw_this", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408.18-408.25\000", debug_eval_outline, p_slr__cluster_5b_1_5d__2e_iw__this);
		items->add(path, "slr_cluster[1].fwd_s2_hdata", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.65-406.77\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__hdata, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_hdata", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.51-406.63\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__hdata, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s2_haddr", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.65-405.77\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__haddr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_haddr", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.51-405.63\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__haddr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s2_lane", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.65-404.76\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__lane, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_lane", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.51-404.62\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__lane, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s2_load", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.65-403.76\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__load, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_load", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.51-403.62\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__load, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s2_ins", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.65-402.75\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__ins, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_ins", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.51-402.61\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__ins, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s2_ia", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.65-401.74\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__ia, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_ia", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.51-401.60\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__ia, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s2_iw", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.65-400.74\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__iw, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_iw", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.51-400.60\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__iw, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s2_len", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.65-399.75\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__len, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_len", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.51-399.61\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__len, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s2_drain", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.65-398.77\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__drain, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_drain", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.51-398.63\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__drain, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s2_start", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.65-397.77\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__start, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_start", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.51-397.63\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__start, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s2_rst", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.65-396.75\000", p_slr__cluster_5b_1_5d__2e_fwd__s2__rst, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[1].fwd_s1_rst", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.51-396.61\000", p_slr__cluster_5b_1_5d__2e_fwd__s1__rst, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s2_rpay", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.65-483.76\000", p_slr__cluster_5b_0_5d__2e_rev__s2__rpay, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s1_rpay", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:483.51-483.62\000", p_slr__cluster_5b_0_5d__2e_rev__s1__rpay, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s2_rval", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.65-482.76\000", p_slr__cluster_5b_0_5d__2e_rev__s2__rval, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s1_rval", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:482.51-482.62\000", p_slr__cluster_5b_0_5d__2e_rev__s1__rval, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s2_stky", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.65-481.76\000", p_slr__cluster_5b_0_5d__2e_rev__s2__stky, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s1_stky", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:481.51-481.62\000", p_slr__cluster_5b_0_5d__2e_rev__s1__stky, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s2_hout", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.65-480.76\000", p_slr__cluster_5b_0_5d__2e_rev__s2__hout, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s1_hout", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:480.51-480.62\000", p_slr__cluster_5b_0_5d__2e_rev__s1__hout, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s2_ddone", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.65-479.77\000", p_slr__cluster_5b_0_5d__2e_rev__s2__ddone, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s1_ddone", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:479.51-479.63\000", p_slr__cluster_5b_0_5d__2e_rev__s1__ddone, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s2_busy", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.65-478.76\000", p_slr__cluster_5b_0_5d__2e_rev__s2__busy, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].rev_s1_busy", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:478.51-478.62\000", p_slr__cluster_5b_0_5d__2e_rev__s1__busy, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].c_rep_pc", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:446.25-446.33\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__rep__pc);
		items->add(path, "slr_cluster[0].c_rep_flags", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:445.25-445.36\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__rep__flags);
		items->add(path, "slr_cluster[0].c_rep_lane", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:444.25-444.35\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__rep__lane);
		items->add(path, "slr_cluster[0].c_rep_ctx", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:443.25-443.34\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__rep__ctx);
		items->add(path, "slr_cluster[0].c_rep_valid", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:442.25-442.36\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__rep__valid);
		items->add(path, "slr_cluster[0].c_sticky", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:441.25-441.33\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__sticky);
		items->add(path, "slr_cluster[0].c_hostout", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:440.25-440.34\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__hostout);
		items->add(path, "slr_cluster[0].c_drain_done", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.63-439.75\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__drain__done);
		items->add(path, "slr_cluster[0].c_drain_busy", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.49-439.61\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__drain__busy);
		items->add(path, "slr_cluster[0].c_compute_done", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.33-439.47\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__compute__done);
		items->add(path, "slr_cluster[0].c_busy", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:439.25-439.31\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_c__busy);
		items->add(path, "slr_cluster[0].load_this", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:409.18-409.27\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_load__this);
		items->add(path, "slr_cluster[0].iw_this", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:408.18-408.25\000", debug_eval_outline, p_slr__cluster_5b_0_5d__2e_iw__this);
		items->add(path, "slr_cluster[0].fwd_s2_hdata", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.65-406.77\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__hdata, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_hdata", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:406.51-406.63\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__hdata, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s2_haddr", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.65-405.77\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__haddr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_haddr", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:405.51-405.63\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__haddr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s2_lane", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.65-404.76\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__lane, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_lane", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:404.51-404.62\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__lane, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s2_load", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.65-403.76\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__load, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_load", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:403.51-403.62\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__load, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s2_ins", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.65-402.75\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__ins, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_ins", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:402.51-402.61\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__ins, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s2_ia", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.65-401.74\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__ia, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_ia", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:401.51-401.60\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__ia, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s2_iw", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.65-400.74\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__iw, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_iw", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:400.51-400.60\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__iw, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s2_len", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.65-399.75\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__len, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_len", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:399.51-399.61\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__len, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s2_drain", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.65-398.77\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__drain, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_drain", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:398.51-398.63\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__drain, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s2_start", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.65-397.77\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__start, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_start", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:397.51-397.63\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__start, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s2_rst", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.65-396.75\000", p_slr__cluster_5b_0_5d__2e_fwd__s2__rst, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slr_cluster[0].fwd_s1_rst", "shreg_extract\000sno\000src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:396.51-396.61\000", p_slr__cluster_5b_0_5d__2e_fwd__s1__rst, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "bitselwrite$pos$hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:367$1648", "nosync\000u\000\000\000\000\000\000\000\001src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:367.21-367.63\000", i_bitselwrite_24_pos_24_hardware_2f_eml__fpga_2f_aws__f2__v2_2f_eml__f2__champion__axi__top_2e_v_3a_367_24_1648, 0, debug_item::GENERATED|debug_item::DRIVEN_SYNC);
		items->add(path, "cluster_fault_ext", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:667.17-667.34\000", debug_eval_outline, p_cluster__fault__ext);
		items->add(path, "low_cluster_faults", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:666.17-666.35\000", debug_eval_outline, p_low__cluster__faults);
		items->add(path, "cluster_busy_ext", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:665.17-665.33\000", debug_eval_outline, p_cluster__busy__ext);
		items->add(path, "status_word", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:651.17-651.28\000", debug_eval_outline, p_status__word);
		items->add(path, "selected_hostout", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:648.17-648.33\000", debug_eval_outline, p_selected__hostout);
		items->add(path, "invalid_start", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:532.10-532.23\000", debug_eval_outline, p_invalid__start);
		items->add(path, "mask", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:531.17-531.21\000", debug_eval_outline, p_mask);
		items->add(path, "strb", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:530.16-530.20\000", debug_eval_outline, p_strb);
		items->add(path, "wr_data", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:528.17-528.24\000", debug_eval_outline, p_wr__data);
		items->add(path, "wr_addr", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:527.17-527.24\000", debug_eval_outline, p_wr__addr);
		items->add(path, "do_write", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:525.17-525.25\000", debug_eval_outline, p_do__write);
		items->add(path, "w_latched", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:523.16-523.25\000", p_w__latched, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "aw_latched", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:522.16-522.26\000", p_aw__latched, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "w_seen", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:521.25-521.31\000", p_w__seen, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "aw_seen", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:521.16-521.23\000", p_aw__seen, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "strb_latched", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:520.15-520.27\000", p_strb__latched, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slot_read", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:518.10-518.19\000", debug_eval_outline, p_slot__read);
		items->add(path, "rd_wait_cnt", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:517.15-517.26\000", p_rd__wait__cnt, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rd_addr_latched", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:516.15-516.30\000", p_rd__addr__latched, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rd_pending", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:515.15-515.25\000", p_rd__pending, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "ci", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:297.13-297.15\000", p_ci, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "cur_rep_pc", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:284.17-284.27\000", debug_eval_outline, p_cur__rep__pc);
		items->add(path, "cur_rep_flags", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:283.17-283.30\000", debug_eval_outline, p_cur__rep__flags);
		items->add(path, "cur_rep_lane", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:282.17-282.29\000", debug_eval_outline, p_cur__rep__lane);
		items->add(path, "cur_rep_ctx", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:281.17-281.28\000", debug_eval_outline, p_cur__rep__ctx);
		items->add(path, "cur_rep_pay", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:280.17-280.28\000", debug_eval_outline, p_cur__rep__pay);
		items->add(path, "cur_rep_valid", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:278.17-278.30\000", debug_eval_outline, p_cur__rep__valid);
		items->add(path, "top_busy", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:275.10-275.18\000", debug_eval_outline, p_top__busy);
		items->add(path, "any_cluster_busy", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:274.10-274.26\000", debug_eval_outline, p_any__cluster__busy);
		items->add(path, "sll_rev_rep_valid", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:271.27-271.44\000", debug_eval_outline, p_sll__rev__rep__valid);
		items->add(path, "sll_rev_drain_done", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:268.27-268.45\000", debug_eval_outline, p_sll__rev__drain__done);
		items->add(path, "sll_rev_busy", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:267.27-267.39\000", debug_eval_outline, p_sll__rev__busy);
		items->add(path, "ovf_unf_sticky_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:265.16-265.32\000", p_ovf__unf__sticky__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "gate0_sticky_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:264.16-264.30\000", p_gate0__sticky__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "cluster_fault_sticky_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:263.26-263.48\000", p_cluster__fault__sticky__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "cycle_count_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:262.16-262.29\000", p_cycle__count__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "done_sticky_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:261.16-261.29\000", p_done__sticky__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "start_broadcast_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:260.16-260.33\000", p_start__broadcast__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "drain_start_vec", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:259.26-259.41\000", p_drain__start__vec, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "drain_cluster_idx", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:258.16-258.33\000", p_drain__cluster__idx, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "launch_cnt", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:257.16-257.26\000", p_launch__cnt, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "batch_state", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:256.16-256.27\000", p_batch__state, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "bypass_word_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:184.16-184.29\000", p_bypass__word__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "bypass_peek_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:183.16-183.29\000", p_bypass__peek__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "bram_rdata", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:171.17-171.27\000", debug_eval_outline, p_bram__rdata);
		items->add(path, "bram_raddr", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:170.17-170.27\000", debug_eval_outline, p_bram__raddr);
		items->add(path, "fifo_do_pop", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:168.17-168.28\000", debug_eval_outline, p_fifo__do__pop);
		items->add(path, "fifo_do_push", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:167.17-167.29\000", debug_eval_outline, p_fifo__do__push);
		items->add(path, "fifo_push_data", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:166.17-166.31\000", debug_eval_outline, p_fifo__push__data);
		items->add(path, "fifo_push_req", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:165.17-165.30\000", debug_eval_outline, p_cur__rep__valid);
		items->add(path, "peek_prefetch_d", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:162.16-162.31\000", p_peek__prefetch__d, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "peek_valid_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:161.16-161.28\000", p_peek__valid__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "peek_word_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:160.16-160.27\000", p_peek__word__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "replay_admission_stall", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:157.16-157.38\000", debug_eval_outline, p_replay__admission__stall);
		static const value<10> const_p_min__needed = value<10>{0x60u};
		items->add(path, "min_needed", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:155.16-155.26\000", const_p_min__needed);
		items->add(path, "fifo_free", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:152.16-152.25\000", debug_eval_outline, p_fifo__free);
		items->add(path, "fifo_full", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:151.16-151.25\000", debug_eval_outline, p_fifo__full);
		items->add(path, "fifo_empty", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:150.16-150.26\000", debug_eval_outline, p_fifo__empty);
		items->add(path, "replay_total_pushed_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:148.16-148.37\000", p_replay__total__pushed__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "replay_overflow_err_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:147.16-147.37\000", p_replay__overflow__err__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "fifo_count", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:146.16-146.26\000", p_fifo__count, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "fifo_rd_ptr", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:145.16-145.27\000", p_fifo__rd__ptr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "fifo_wr_ptr", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:144.16-144.27\000", p_fifo__wr__ptr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "core_rst", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:139.10-139.18\000", debug_eval_outline, p_core__rst);
		items->add(path, "replay_pop_req_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:137.16-137.32\000", p_replay__pop__req__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "batch_count_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:136.16-136.29\000", p_batch__count__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "active_epoch", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:135.28-135.40\000", p_active__epoch, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "epoch_id_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:135.16-135.26\000", p_epoch__id__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slot_wdata_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:134.16-134.28\000", p_slot__wdata__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slot_we_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:133.16-133.25\000", p_slot__we__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slot_cluster_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:132.16-132.30\000", p_slot__cluster__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slot_ctx_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:131.16-131.26\000", p_slot__ctx__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slot_addr_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:130.16-130.27\000", p_slot__addr__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "slot_lane_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:129.16-129.27\000", p_slot__lane__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "instr_wdata_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:128.16-128.29\000", p_instr__wdata__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "instr_we_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:127.16-127.26\000", p_instr__we__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "instr_hi_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:126.16-126.26\000", p_instr__hi__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "instr_addr_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:125.16-125.28\000", p_instr__addr__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "prog_len_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:124.16-124.26\000", p_prog__len__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "broadcast_prog_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:123.16-123.32\000", p_broadcast__prog__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "replay_clear_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:122.16-122.30\000", p_replay__clear__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "start_req_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:121.16-121.27\000", p_start__req__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "soft_rst_r", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:120.16-120.26\000", p_soft__rst__r, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "s_axi_rready", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:112.24-112.36\000", p_s__axi__rready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "s_axi_rvalid", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:111.24-111.36\000", p_s__axi__rvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "s_axi_rresp", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:110.24-110.35\000", p_s__axi__rresp, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "s_axi_rdata", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:109.24-109.35\000", p_s__axi__rdata, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "s_axi_arready", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:107.24-107.37\000", p_s__axi__arready, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "s_axi_arvalid", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:106.24-106.37\000", p_s__axi__arvalid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "s_axi_araddr", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:105.24-105.36\000", p_s__axi__araddr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "s_axi_bready", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:103.24-103.36\000", p_s__axi__bready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "s_axi_bvalid", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:102.24-102.36\000", p_s__axi__bvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "s_axi_bresp", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:101.24-101.35\000", p_s__axi__bresp, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "s_axi_wready", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:99.24-99.36\000", p_s__axi__wready, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "s_axi_wvalid", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:98.24-98.36\000", p_s__axi__wvalid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "s_axi_wstrb", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:97.24-97.35\000", p_s__axi__wstrb, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "s_axi_wdata", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:96.24-96.35\000", p_s__axi__wdata, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "s_axi_awready", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:94.24-94.37\000", p_s__axi__awready, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "s_axi_awvalid", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:93.24-93.37\000", p_s__axi__awvalid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "s_axi_awaddr", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:92.24-92.36\000", p_s__axi__awaddr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "aresetn", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:90.24-90.31\000", p_aresetn, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "aclk", "src\000shardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:89.24-89.28\000", p_aclk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
	}
	cell_p_slr__cluster_5b_2_5d__2e_u__cluster.debug_info(items, scopes, path + "slr_cluster[2].u_cluster ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14" },
	}));
	cell_p_slr__cluster_5b_1_5d__2e_u__cluster.debug_info(items, scopes, path + "slr_cluster[1].u_cluster ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14" },
	}));
	cell_p_slr__cluster_5b_0_5d__2e_u__cluster.debug_info(items, scopes, path + "slr_cluster[0].u_cluster ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:451.15-475.14" },
	}));
	cell_p_u__replay__bram.debug_info(items, scopes, path + "u_replay_bram ", metadata_map({
		{ "src", "hardware/eml_fpga/aws_f2_v2/eml_f2_champion_axi_top.v:173.29-180.6" },
	}));
}

} // namespace cxxrtl_design

extern "C"
cxxrtl_toplevel cxxrtl_design_create() {
	return new _cxxrtl_toplevel { std::unique_ptr<cxxrtl_design::p_eml__f2__champion__axi__top>(new cxxrtl_design::p_eml__f2__champion__axi__top) };
}
