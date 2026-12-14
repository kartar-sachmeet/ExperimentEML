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
// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:17.1-278.10
struct p_eml__hbm2__axi__dma : public module {
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:197.16-197.28
	wire<8> p_wr__burst__rem;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:196.16-196.28
	wire<16> p_wr__rem__beats;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:195.16-195.27
	wire<34> p_wr__cur__addr;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:194.16-194.24
	wire<3> p_wr__state;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:102.16-102.28
	wire<8> p_rd__burst__rem;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:101.16-101.28
	wire<16> p_rd__rem__beats;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:100.16-100.27
	wire<34> p_rd__cur__addr;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:99.15-99.23
	wire<3> p_rd__state;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:81.25-81.37
	/*output*/ wire<1> p_m__axi__bready;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:80.25-80.37
	/*input*/ value<1> p_m__axi__bvalid;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:79.25-79.36
	/*input*/ value<2> p_m__axi__bresp;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:76.25-76.37
	/*input*/ value<1> p_m__axi__wready;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:75.25-75.37
	/*output*/ value<1> p_m__axi__wvalid;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:74.25-74.36
	/*output*/ value<1> p_m__axi__wlast;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:73.25-73.36
	/*output*/ value<32> p_m__axi__wstrb;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:72.25-72.36
	/*output*/ value<256> p_m__axi__wdata;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:69.25-69.38
	/*input*/ value<1> p_m__axi__awready;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:68.25-68.38
	/*output*/ wire<1> p_m__axi__awvalid;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:67.25-67.38
	/*output*/ value<2> p_m__axi__awburst;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:66.25-66.37
	/*output*/ value<3> p_m__axi__awsize;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:65.25-65.36
	/*output*/ wire<8> p_m__axi__awlen;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:64.25-64.37
	/*output*/ wire<34> p_m__axi__awaddr;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:61.25-61.37
	/*output*/ value<1> p_m__axi__rready;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:60.25-60.37
	/*input*/ value<1> p_m__axi__rvalid;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:59.25-59.36
	/*input*/ value<1> p_m__axi__rlast;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:58.25-58.36
	/*input*/ value<2> p_m__axi__rresp;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:57.25-57.36
	/*input*/ value<256> p_m__axi__rdata;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:54.25-54.38
	/*input*/ value<1> p_m__axi__arready;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:53.25-53.38
	/*output*/ wire<1> p_m__axi__arvalid;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:52.25-52.38
	/*output*/ value<2> p_m__axi__arburst;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:51.25-51.37
	/*output*/ value<3> p_m__axi__arsize;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:50.25-50.36
	/*output*/ wire<8> p_m__axi__arlen;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:49.25-49.37
	/*output*/ wire<34> p_m__axi__araddr;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:46.25-46.39
	/*input*/ value<256> p_wr__stream__data;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:45.25-45.40
	/*output*/ value<1> p_wr__stream__ready;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:44.25-44.40
	/*input*/ value<1> p_wr__stream__valid;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:41.34-41.42
	/*output*/ wire<1> p_wr__error;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:41.25-41.32
	/*output*/ wire<1> p_wr__done;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:40.25-40.37
	/*input*/ value<16> p_wr__cmd__beats;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:39.25-39.36
	/*input*/ value<34> p_wr__cmd__addr;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:38.25-38.37
	/*output*/ value<1> p_wr__cmd__ready;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:37.25-37.37
	/*input*/ value<1> p_wr__cmd__valid;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:34.25-34.39
	/*output*/ value<1> p_rd__stream__last;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:33.25-33.39
	/*output*/ value<256> p_rd__stream__data;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:32.25-32.40
	/*input*/ value<1> p_rd__stream__ready;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:31.25-31.40
	/*output*/ value<1> p_rd__stream__valid;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:28.34-28.42
	/*output*/ wire<1> p_rd__error;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:28.25-28.32
	/*output*/ wire<1> p_rd__done;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:27.25-27.37
	/*input*/ value<16> p_rd__cmd__beats;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:26.25-26.36
	/*input*/ value<34> p_rd__cmd__addr;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:25.25-25.37
	/*output*/ value<1> p_rd__cmd__ready;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:24.25-24.37
	/*input*/ value<1> p_rd__cmd__valid;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:21.25-21.28
	/*input*/ value<1> p_rst;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:20.25-20.28
	/*input*/ value<1> p_clk;
	value<1> prev_p_clk;
	bool posedge_p_clk() const {
		return !prev_p_clk.slice<0>().val() && p_clk.slice<0>().val();
	}
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:205.17-205.23
	/*outline*/ value<35> p_wr__end;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:202.17-202.22
	/*outline*/ value<8> p_wr__nb;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:200.17-200.27
	/*outline*/ value<16> p_wr__cap__max;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:199.17-199.26
	/*outline*/ value<8> p_wr__to__4kb;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:110.17-110.23
	/*outline*/ value<35> p_rd__end;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:107.17-107.22
	/*outline*/ value<8> p_rd__nb;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:105.17-105.27
	/*outline*/ value<16> p_rd__cap__max;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:104.17-104.26
	/*outline*/ value<8> p_rd__to__4kb;
	p_eml__hbm2__axi__dma(interior) {}
	p_eml__hbm2__axi__dma() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		if (p_wr__burst__rem.commit(observer)) changed = true;
		if (p_wr__rem__beats.commit(observer)) changed = true;
		if (p_wr__cur__addr.commit(observer)) changed = true;
		if (p_wr__state.commit(observer)) changed = true;
		if (p_rd__burst__rem.commit(observer)) changed = true;
		if (p_rd__rem__beats.commit(observer)) changed = true;
		if (p_rd__cur__addr.commit(observer)) changed = true;
		if (p_rd__state.commit(observer)) changed = true;
		if (p_m__axi__bready.commit(observer)) changed = true;
		if (p_m__axi__awvalid.commit(observer)) changed = true;
		if (p_m__axi__awlen.commit(observer)) changed = true;
		if (p_m__axi__awaddr.commit(observer)) changed = true;
		if (p_m__axi__arvalid.commit(observer)) changed = true;
		if (p_m__axi__arlen.commit(observer)) changed = true;
		if (p_m__axi__araddr.commit(observer)) changed = true;
		if (p_wr__error.commit(observer)) changed = true;
		if (p_wr__done.commit(observer)) changed = true;
		if (p_rd__error.commit(observer)) changed = true;
		if (p_rd__done.commit(observer)) changed = true;
		prev_p_clk = p_clk;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&p_eml__hbm2__axi__dma::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_eml__hbm2__axi__dma

void p_eml__hbm2__axi__dma::reset() {
}

bool p_eml__hbm2__axi__dma::eval(performer *performer) {
	bool converged = true;
	bool posedge_p_clk = this->posedge_p_clk();
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:265.29-265.50
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_265_24_eq_24_76__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:262.25-262.53
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_262_24_logic__and_24_74__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:254.25-255.91
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_254_24_logic__and_24_73__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:250.25-250.53
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_250_24_logic__and_24_64__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:229.25-229.103
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_229_24_logic__and_24_60__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:202.31-203.58
	value<8> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_202_24_ternary_24_40__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:179.30-179.57
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_179_24_logic__and_24_35__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:167.33-167.54
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_167_24_eq_24_33__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:166.38-166.58
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_166_24_eq_24_32__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:162.29-162.61
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_162_24_ne_24_31__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:159.25-159.53
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_159_24_logic__and_24_27__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:151.25-151.55
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_151_24_logic__and_24_25__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:133.25-133.103
	value<1> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_133_24_logic__and_24_23__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:107.31-108.58
	value<8> i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_107_24_ternary_24_5__Y;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:202.17-202.22
	value<8> p_wr__nb;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:200.17-200.27
	value<16> p_wr__cap__max;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:199.17-199.26
	value<8> p_wr__to__4kb;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:105.17-105.27
	value<16> p_rd__cap__max;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:104.17-104.26
	value<8> p_rd__to__4kb;
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:207$logic_and$46 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:207$logic_and$45 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:207$ne$44 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:207$eq$43
	p_m__axi__wvalid = logic_and<1>(logic_and<1>(eq_uu<1>(p_wr__state.curr, value<3>{0x3u}), reduce_bool<1>(p_wr__burst__rem.curr)), p_wr__stream__valid);
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:209$logic_and$49 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:209$eq$48 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:209$eq$47
	p_m__axi__wlast = logic_and<1>(eq_uu<1>(p_wr__state.curr, value<3>{0x3u}), eq_uu<1>(p_wr__burst__rem.curr, value<8>{0x1u}));
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:167.33-167.54
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:167$eq$33
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_167_24_eq_24_33__Y = eq_uu<1>(p_rd__rem__beats.curr, value<16>{0x1u});
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:200$ternary$38 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:200$gt$37
	p_wr__cap__max = (gt_uu<1>(p_wr__rem__beats.curr, value<16>{0x10u}) ? value<16>{0x10u} : p_wr__rem__beats.curr);
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:199.31-199.65
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:199$sub$36
	p_wr__to__4kb = sub_uu<8>(value<8>{0x80u}, value<1>{0u}.concat(p_wr__cur__addr.curr.slice<11,5>()).val());
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:166.38-166.58
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:166$eq$32
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_166_24_eq_24_32__Y = eq_uu<1>(p_rd__burst__rem.curr, value<8>{0x1u});
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:105$ternary$3 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:105$gt$2
	p_rd__cap__max = (gt_uu<1>(p_rd__rem__beats.curr, value<16>{0x10u}) ? value<16>{0x10u} : p_rd__rem__beats.curr);
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:104.31-104.65
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:104$sub$1
	p_rd__to__4kb = sub_uu<8>(value<8>{0x80u}, value<1>{0u}.concat(p_rd__cur__addr.curr.slice<11,5>()).val());
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:265.29-265.50
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:265$eq$76
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_265_24_eq_24_76__Y = logic_not<1>(p_wr__rem__beats.curr);
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:162$ne$31 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:162$eq$30
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_162_24_ne_24_31__Y = ne_uu<1>(p_m__axi__rlast, eq_uu<1>(p_rd__burst__rem.curr, value<8>{0x1u}));
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:115$logic_or$16 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:115$logic_and$15 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:115$eq$14 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:115$eq$13
	p_m__axi__rready = logic_or<1>(eq_uu<1>(p_rd__state.curr, value<3>{0x4u}), logic_and<1>(eq_uu<1>(p_rd__state.curr, value<2>{0x3u}), p_rd__stream__ready));
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:262.25-262.53
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:262$logic_and$74
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_262_24_logic__and_24_74__Y = logic_and<1>(p_m__axi__bvalid, p_m__axi__bready.curr);
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:229$logic_and$60 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:229$logic_or$59 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:229$gt$58 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:205$add$41 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:229$logic_or$57 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:229$reduce_or$56 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:229$eq$55
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_229_24_logic__and_24_60__Y = logic_and<1>(p_wr__cmd__valid, logic_or<1>(logic_or<1>(logic_not<1>(p_wr__cmd__beats), reduce_or<1>(p_wr__cmd__addr.slice<4,0>().val())), gt_uu<1>(add_uu<35>(value<1>{0u}.concat(p_wr__cmd__addr).val(), value<14>{0u}.concat(p_wr__cmd__beats).concat(value<5>{0u}).val()), value<35>{0u,0x4u})));
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:202$ternary$40 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:202$gt$39
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_202_24_ternary_24_40__Y = (gt_uu<1>(p_wr__cap__max, value<8>{0u}.concat(p_wr__to__4kb).val()) ? p_wr__to__4kb : p_wr__cap__max.slice<7,0>().val());
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:254$logic_and$73 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:255$logic_or$72 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:255$logic_and$71 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:255$logic_and$70 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:255$eq$69 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:254$logic_or$68 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:254$logic_not$67
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_254_24_logic__and_24_73__Y = logic_and<1>(logic_or<1>(logic_not<1>(p_m__axi__awvalid.curr), p_m__axi__awready), logic_or<1>(logic_not<1>(p_wr__burst__rem.curr), logic_and<1>(logic_and<1>(p_m__axi__wvalid, p_m__axi__wready), p_m__axi__wlast)));
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:250.25-250.53
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:250$logic_and$64
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_250_24_logic__and_24_64__Y = logic_and<1>(p_m__axi__wvalid, p_m__axi__wready);
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:179.30-179.57
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:179$logic_and$35
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_179_24_logic__and_24_35__Y = logic_and<1>(p_m__axi__rvalid, p_m__axi__rlast);
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:159.25-159.53
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:159$logic_and$27
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_159_24_logic__and_24_27__Y = logic_and<1>(p_m__axi__rvalid, p_m__axi__rready);
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:133$logic_and$23 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:133$logic_or$22 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:133$gt$21 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:110$add$6 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:133$logic_or$20 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:133$reduce_or$19 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:133$eq$18
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_133_24_logic__and_24_23__Y = logic_and<1>(p_rd__cmd__valid, logic_or<1>(logic_or<1>(logic_not<1>(p_rd__cmd__beats), reduce_or<1>(p_rd__cmd__addr.slice<4,0>().val())), gt_uu<1>(add_uu<35>(value<1>{0u}.concat(p_rd__cmd__addr).val(), value<14>{0u}.concat(p_rd__cmd__beats).concat(value<5>{0u}).val()), value<35>{0u,0x4u})));
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:107$ternary$5 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:107$gt$4
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_107_24_ternary_24_5__Y = (gt_uu<1>(p_rd__cap__max, value<8>{0u}.concat(p_rd__to__4kb).val()) ? p_rd__to__4kb : p_rd__cap__max.slice<7,0>().val());
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:151.25-151.55
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:151$logic_and$25
	i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_151_24_logic__and_24_25__Y = logic_and<1>(p_m__axi__arvalid.curr, p_m__axi__arready);
	// connection
	p_wr__nb = i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_202_24_ternary_24_40__Y;
	// cells $procdff$355 $procmux$90 $procmux$83 $procmux$84_CMP0 $procmux$88_CMP0 $procmux$81 $procmux$79 $procmux$86
	if (posedge_p_clk) {
		p_wr__done.next = (p_rst ? value<1>{0u} : (eq_uu<1>(p_wr__state.curr, value<3>{0x4u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_262_24_logic__and_24_74__Y ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_265_24_eq_24_76__Y ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u}) : (logic_not<1>(p_wr__state.curr) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_229_24_logic__and_24_60__Y ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u})));
	}
	// cells $procdff$356 $procmux$102 $procmux$95 $procmux$96_CMP0 $procmux$100_CMP0 $procmux$93 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:264$ne$75 $procmux$98
	if (posedge_p_clk) {
		p_wr__error.next = (p_rst ? value<1>{0u} : (eq_uu<1>(p_wr__state.curr, value<3>{0x4u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_262_24_logic__and_24_74__Y ? reduce_bool<1>(p_m__axi__bresp) : value<1>{0u}) : (logic_not<1>(p_wr__state.curr) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_229_24_logic__and_24_60__Y ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u})));
	}
	// cells $procdff$357 $procmux$199 $procmux$196 $procmux$197_CMP0
	if (posedge_p_clk) {
		p_m__axi__awaddr.next = (p_rst ? value<34>{0u,0u} : (eq_uu<1>(p_wr__state.curr, value<3>{0x1u}) ? p_wr__cur__addr.curr : p_m__axi__awaddr.curr));
	}
	// cells $procdff$358 $procmux$191 $procmux$188 $procmux$189_CMP0 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:240$sub$61
	if (posedge_p_clk) {
		p_m__axi__awlen.next = (p_rst ? value<8>{0u} : (eq_uu<1>(p_wr__state.curr, value<3>{0x1u}) ? sub_uu<8>(p_wr__nb, value<8>{0x1u}) : p_m__axi__awlen.curr));
	}
	// cells $procdff$359 $procmux$183 $procmux$179 $procmux$180_CMP0 $procmux$181_CMP0 $procmux$177 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:249$logic_and$63
	if (posedge_p_clk) {
		p_m__axi__awvalid.next = (p_rst ? value<1>{0u} : (eq_uu<1>(p_wr__state.curr, value<3>{0x3u}) ? (logic_and<1>(p_m__axi__awvalid.curr, p_m__axi__awready) ? value<1>{0u} : p_m__axi__awvalid.curr) : (eq_uu<1>(p_wr__state.curr, value<3>{0x1u}) ? value<1>{0x1u} : p_m__axi__awvalid.curr)));
	}
	// cells $procdff$360 $procmux$173 $procmux$167 $procmux$168_CMP0 $procmux$171_CMP0 $procmux$165 $procmux$169
	if (posedge_p_clk) {
		p_m__axi__bready.next = (p_rst ? value<1>{0u} : (eq_uu<1>(p_wr__state.curr, value<3>{0x4u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_262_24_logic__and_24_74__Y ? value<1>{0u} : p_m__axi__bready.curr) : (eq_uu<1>(p_wr__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_254_24_logic__and_24_73__Y ? value<1>{0x1u} : p_m__axi__bready.curr) : p_m__axi__bready.curr)));
	}
	// cells $procdff$361 $procmux$162 $procmux$149 $procmux$150_CMP0 $procmux$153_CMP0 $procmux$154_CMP0 $procmux$160_CMP0 $procmux$147 $procmux$145 $procmux$151 $procmux$158 $procmux$155
	if (posedge_p_clk) {
		p_wr__state.next = (p_rst ? value<3>{0u} : (eq_uu<1>(p_wr__state.curr, value<3>{0x4u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_262_24_logic__and_24_74__Y ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_265_24_eq_24_76__Y ? value<3>{0u} : value<3>{0x1u}) : p_wr__state.curr) : (eq_uu<1>(p_wr__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_254_24_logic__and_24_73__Y ? value<3>{0x4u} : p_wr__state.curr) : (eq_uu<1>(p_wr__state.curr, value<3>{0x1u}) ? value<3>{0x3u} : (logic_not<1>(p_wr__state.curr) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_229_24_logic__and_24_60__Y ? p_wr__state.curr : (p_wr__cmd__valid ? value<3>{0x1u} : p_wr__state.curr)) : value<3>{0u})))));
	}
	// cells $procdff$362 $procmux$141 $procmux$132 $procmux$133_CMP0 $procmux$139_CMP0 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:243$add$62 $procmux$137 $procmux$134
	if (posedge_p_clk) {
		p_wr__cur__addr.next = (p_rst ? value<34>{0u,0u} : (eq_uu<1>(p_wr__state.curr, value<3>{0x1u}) ? add_uu<34>(p_wr__cur__addr.curr, value<21>{0u}.concat(p_wr__nb).concat(value<5>{0u}).val()) : (logic_not<1>(p_wr__state.curr) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_229_24_logic__and_24_60__Y ? p_wr__cur__addr.curr : (p_wr__cmd__valid ? p_wr__cmd__addr.slice<33,5>().concat(value<5>{0u}).val() : p_wr__cur__addr.curr)) : p_wr__cur__addr.curr)));
	}
	// cells $procdff$363 $procmux$127 $procmux$118 $procmux$119_CMP0 $procmux$125_CMP0 $procmux$116 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:251$sub$65 $procmux$123 $procmux$120
	if (posedge_p_clk) {
		p_wr__rem__beats.next = (p_rst ? value<16>{0u} : (eq_uu<1>(p_wr__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_250_24_logic__and_24_64__Y ? sub_uu<16>(p_wr__rem__beats.curr, value<1>{0x1u}) : p_wr__rem__beats.curr) : (logic_not<1>(p_wr__state.curr) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_229_24_logic__and_24_60__Y ? p_wr__rem__beats.curr : (p_wr__cmd__valid ? p_wr__cmd__beats : p_wr__rem__beats.curr)) : p_wr__rem__beats.curr)));
	}
	// cells $procdff$364 $procmux$112 $procmux$108 $procmux$109_CMP0 $procmux$110_CMP0 $procmux$106 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:252$sub$66
	if (posedge_p_clk) {
		p_wr__burst__rem.next = (p_rst ? value<8>{0u} : (eq_uu<1>(p_wr__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_250_24_logic__and_24_64__Y ? sub_uu<8>(p_wr__burst__rem.curr, value<1>{0x1u}) : p_wr__burst__rem.curr) : (eq_uu<1>(p_wr__state.curr, value<3>{0x1u}) ? i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_202_24_ternary_24_40__Y : p_wr__burst__rem.curr)));
	}
	// cells $procdff$365 $procmux$226 $procmux$204 $procmux$205_CMP0 $procmux$220_CMP0 $procmux$224_CMP0 $procmux$202 $procmux$218 $procmux$216 $procmux$214 $procmux$210 $procmux$208 $procmux$222
	if (posedge_p_clk) {
		p_rd__done.next = (p_rst ? value<1>{0u} : (eq_uu<1>(p_rd__state.curr, value<3>{0x4u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_179_24_logic__and_24_35__Y ? value<1>{0x1u} : value<1>{0u}) : (eq_uu<1>(p_rd__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_159_24_logic__and_24_27__Y ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_162_24_ne_24_31__Y ? (p_m__axi__rlast ? value<1>{0x1u} : value<1>{0u}) : (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_166_24_eq_24_32__Y ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_167_24_eq_24_33__Y ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u})) : value<1>{0u}) : (logic_not<1>(p_rd__state.curr) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_133_24_logic__and_24_23__Y ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u}))));
	}
	// cells $procdff$366 $procmux$244 $procmux$237 $procmux$238_CMP0 $procmux$242_CMP0 $procmux$235 $procmux$233 $procmux$230 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:161$ne$29 $procmux$240
	if (posedge_p_clk) {
		p_rd__error.next = (p_rst ? value<1>{0u} : (eq_uu<1>(p_rd__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_159_24_logic__and_24_27__Y ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_162_24_ne_24_31__Y ? value<1>{0x1u} : (reduce_bool<1>(p_m__axi__rresp) ? value<1>{0x1u} : value<1>{0u})) : value<1>{0u}) : (logic_not<1>(p_rd__state.curr) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_133_24_logic__and_24_23__Y ? value<1>{0x1u} : value<1>{0u}) : value<1>{0u})));
	}
	// cells $procdff$367 $procmux$353 $procmux$350 $procmux$351_CMP0
	if (posedge_p_clk) {
		p_m__axi__araddr.next = (p_rst ? value<34>{0u,0u} : (eq_uu<1>(p_rd__state.curr, value<3>{0x1u}) ? p_rd__cur__addr.curr : p_m__axi__araddr.curr));
	}
	// cells $procdff$368 $procmux$344 $procmux$341 $procmux$342_CMP0 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:144$sub$24
	if (posedge_p_clk) {
		p_m__axi__arlen.next = (p_rst ? value<8>{0u} : (eq_uu<1>(p_rd__state.curr, value<3>{0x1u}) ? sub_uu<8>(i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_107_24_ternary_24_5__Y, value<8>{0x1u}) : p_m__axi__arlen.curr));
	}
	// cells $procdff$369 $procmux$335 $procmux$331 $procmux$332_CMP0 $procmux$333_CMP0 $procmux$329
	if (posedge_p_clk) {
		p_m__axi__arvalid.next = (p_rst ? value<1>{0u} : (eq_uu<1>(p_rd__state.curr, value<3>{0x2u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_151_24_logic__and_24_25__Y ? value<1>{0u} : p_m__axi__arvalid.curr) : (eq_uu<1>(p_rd__state.curr, value<3>{0x1u}) ? value<1>{0x1u} : p_m__axi__arvalid.curr)));
	}
	// cells $procdff$370 $procmux$324 $procmux$296 $procmux$297_CMP0 $procmux$312_CMP0 $procmux$315_CMP0 $procmux$316_CMP0 $procmux$322_CMP0 $procmux$294 $procmux$310 $procmux$308 $procmux$306 $procmux$302 $procmux$300 $procmux$313 $procmux$320 $procmux$317
	if (posedge_p_clk) {
		p_rd__state.next = (p_rst ? value<3>{0u} : (eq_uu<1>(p_rd__state.curr, value<3>{0x4u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_179_24_logic__and_24_35__Y ? value<3>{0u} : p_rd__state.curr) : (eq_uu<1>(p_rd__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_159_24_logic__and_24_27__Y ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_162_24_ne_24_31__Y ? (p_m__axi__rlast ? value<3>{0u} : value<3>{0x4u}) : (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_166_24_eq_24_32__Y ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_167_24_eq_24_33__Y ? value<3>{0u} : value<3>{0x1u}) : p_rd__state.curr)) : p_rd__state.curr) : (eq_uu<1>(p_rd__state.curr, value<3>{0x2u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_151_24_logic__and_24_25__Y ? value<3>{0x3u} : p_rd__state.curr) : (eq_uu<1>(p_rd__state.curr, value<3>{0x1u}) ? value<3>{0x2u} : (logic_not<1>(p_rd__state.curr) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_133_24_logic__and_24_23__Y ? p_rd__state.curr : (p_rd__cmd__valid ? value<3>{0x1u} : p_rd__state.curr)) : value<3>{0u}))))));
	}
	// cells $procdff$371 $procmux$291 $procmux$282 $procmux$283_CMP0 $procmux$289_CMP0 $procmux$280 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:153$add$26 $procmux$287 $procmux$284
	if (posedge_p_clk) {
		p_rd__cur__addr.next = (p_rst ? value<34>{0u,0u} : (eq_uu<1>(p_rd__state.curr, value<3>{0x2u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_151_24_logic__and_24_25__Y ? add_uu<34>(p_rd__cur__addr.curr, value<21>{0u}.concat(p_rd__burst__rem.curr).concat(value<5>{0u}).val()) : p_rd__cur__addr.curr) : (logic_not<1>(p_rd__state.curr) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_133_24_logic__and_24_23__Y ? p_rd__cur__addr.curr : (p_rd__cmd__valid ? p_rd__cmd__addr.slice<33,5>().concat(value<5>{0u}).val() : p_rd__cur__addr.curr)) : p_rd__cur__addr.curr)));
	}
	// cells $procdff$372 $procmux$275 $procmux$266 $procmux$267_CMP0 $procmux$273_CMP0 $procmux$264 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:160$sub$28 $procmux$271 $procmux$268
	if (posedge_p_clk) {
		p_rd__rem__beats.next = (p_rst ? value<16>{0u} : (eq_uu<1>(p_rd__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_159_24_logic__and_24_27__Y ? sub_uu<16>(p_rd__rem__beats.curr, value<16>{0x1u}) : p_rd__rem__beats.curr) : (logic_not<1>(p_rd__state.curr) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_133_24_logic__and_24_23__Y ? p_rd__rem__beats.curr : (p_rd__cmd__valid ? p_rd__cmd__beats : p_rd__rem__beats.curr)) : p_rd__rem__beats.curr)));
	}
	// cells $procdff$373 $procmux$260 $procmux$256 $procmux$257_CMP0 $procmux$258_CMP0 $procmux$254 $procmux$252 $procmux$249 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:174$sub$34
	if (posedge_p_clk) {
		p_rd__burst__rem.next = (p_rst ? value<8>{0u} : (eq_uu<1>(p_rd__state.curr, value<3>{0x3u}) ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_159_24_logic__and_24_27__Y ? (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_162_24_ne_24_31__Y ? p_rd__burst__rem.curr : (i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_166_24_eq_24_32__Y ? p_rd__burst__rem.curr : sub_uu<8>(p_rd__burst__rem.curr, value<8>{0x1u}))) : p_rd__burst__rem.curr) : (eq_uu<1>(p_rd__state.curr, value<3>{0x1u}) ? i_hardware_2f_eml__training_2f_b2__neon__hbm__ring_2f_eml__hbm2__axi__dma_2e_v_3a_107_24_ternary_24_5__Y : p_rd__burst__rem.curr)));
	}
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:210$logic_and$53 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:210$logic_and$52 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:210$ne$51 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:210$eq$50
	p_wr__stream__ready = logic_and<1>(logic_and<1>(eq_uu<1>(p_wr__state.curr, value<3>{0x3u}), reduce_bool<1>(p_wr__burst__rem.curr)), p_m__axi__wready);
	// connection
	p_m__axi__wdata = p_wr__stream__data;
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:206.31-206.50
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:206$eq$42
	p_wr__cmd__ready = logic_not<1>(p_wr__state.curr);
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:114$logic_and$12 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:114$eq$11 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:114$eq$10
	p_rd__stream__last = logic_and<1>(eq_uu<1>(p_rd__state.curr, value<2>{0x3u}), eq_uu<1>(p_rd__rem__beats.curr, value<16>{0x1u}));
	// connection
	p_rd__stream__data = p_m__axi__rdata;
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:112$logic_and$9 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:112$eq$8
	p_rd__stream__valid = logic_and<1>(eq_uu<1>(p_rd__state.curr, value<2>{0x3u}), p_m__axi__rvalid);
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:111.31-111.50
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:111$eq$7
	p_rd__cmd__ready = logic_not<1>(p_rd__state.curr);
	// connection
	p_m__axi__wstrb = value<32>{0xffffffffu};
	// connection
	p_m__axi__awburst = value<2>{0x1u};
	// connection
	p_m__axi__awsize = value<3>{0x5u};
	// connection
	p_m__axi__arburst = value<2>{0x1u};
	// connection
	p_m__axi__arsize = value<3>{0x5u};
	return converged;
}

void p_eml__hbm2__axi__dma::debug_eval() {
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:205.24-205.68
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:205$add$41
	p_wr__end = add_uu<35>(value<1>{0u}.concat(p_wr__cmd__addr).val(), value<14>{0u}.concat(p_wr__cmd__beats).concat(value<5>{0u}).val());
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:110.24-110.68
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:110$add$6
	p_rd__end = add_uu<35>(value<1>{0u}.concat(p_rd__cmd__addr).val(), value<14>{0u}.concat(p_rd__cmd__beats).concat(value<5>{0u}).val());
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:200$ternary$38 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:200$gt$37
	p_wr__cap__max = (gt_uu<1>(p_wr__rem__beats.curr, value<16>{0x10u}) ? value<16>{0x10u} : p_wr__rem__beats.curr);
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:199.31-199.65
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:199$sub$36
	p_wr__to__4kb = sub_uu<8>(value<8>{0x80u}, value<1>{0u}.concat(p_wr__cur__addr.curr.slice<11,5>()).val());
	// cells $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:105$ternary$3 $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:105$gt$2
	p_rd__cap__max = (gt_uu<1>(p_rd__rem__beats.curr, value<16>{0x10u}) ? value<16>{0x10u} : p_rd__rem__beats.curr);
	// \src: hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:104.31-104.65
	// cell $hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:104$sub$1
	p_rd__to__4kb = sub_uu<8>(value<8>{0x80u}, value<1>{0u}.concat(p_rd__cur__addr.curr.slice<11,5>()).val());
	// connection
	p_wr__nb = (gt_uu<1>(p_wr__cap__max, value<8>{0u}.concat(p_wr__to__4kb).val()) ? p_wr__to__4kb : p_wr__cap__max.slice<7,0>().val());
	// connection
	p_rd__nb = (gt_uu<1>(p_rd__cap__max, value<8>{0u}.concat(p_rd__to__4kb).val()) ? p_rd__to__4kb : p_rd__cap__max.slice<7,0>().val());
}

CXXRTL_EXTREMELY_COLD
void p_eml__hbm2__axi__dma::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "eml_hbm2_axi_dma", metadata_map({
			{ "top", UINT64_C(1) },
			{ "src", "hardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:17.1-278.10" },
		}), std::move(cell_attrs));
	}
	if (items) {
		items->add(path, "wr_end", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:205.17-205.23\000", debug_eval_outline, p_wr__end);
		items->add(path, "wr_nb", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:202.17-202.22\000", debug_eval_outline, p_wr__nb);
		items->add(path, "wr_cap_max", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:200.17-200.27\000", debug_eval_outline, p_wr__cap__max);
		items->add(path, "wr_to_4kb", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:199.17-199.26\000", debug_eval_outline, p_wr__to__4kb);
		items->add(path, "wr_burst_rem", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:197.16-197.28\000", p_wr__burst__rem, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "wr_rem_beats", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:196.16-196.28\000", p_wr__rem__beats, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "wr_cur_addr", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:195.16-195.27\000", p_wr__cur__addr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "wr_state", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:194.16-194.24\000", p_wr__state, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rd_end", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:110.17-110.23\000", debug_eval_outline, p_rd__end);
		items->add(path, "rd_nb", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:107.17-107.22\000", debug_eval_outline, p_rd__nb);
		items->add(path, "rd_cap_max", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:105.17-105.27\000", debug_eval_outline, p_rd__cap__max);
		items->add(path, "rd_to_4kb", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:104.17-104.26\000", debug_eval_outline, p_rd__to__4kb);
		items->add(path, "rd_burst_rem", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:102.16-102.28\000", p_rd__burst__rem, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rd_rem_beats", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:101.16-101.28\000", p_rd__rem__beats, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rd_cur_addr", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:100.16-100.27\000", p_rd__cur__addr, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "rd_state", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:99.15-99.23\000", p_rd__state, 0, debug_item::DRIVEN_SYNC);
		items->add(path, "m_axi_bready", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:81.25-81.37\000", p_m__axi__bready, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "m_axi_bvalid", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:80.25-80.37\000", p_m__axi__bvalid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_axi_bresp", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:79.25-79.36\000", p_m__axi__bresp, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_axi_wready", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:76.25-76.37\000", p_m__axi__wready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_axi_wvalid", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:75.25-75.37\000", p_m__axi__wvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_axi_wlast", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:74.25-74.36\000", p_m__axi__wlast, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_axi_wstrb", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:73.25-73.36\000", p_m__axi__wstrb, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_axi_wdata", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:72.25-72.36\000", p_m__axi__wdata, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_axi_awready", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:69.25-69.38\000", p_m__axi__awready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_axi_awvalid", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:68.25-68.38\000", p_m__axi__awvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "m_axi_awburst", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:67.25-67.38\000", p_m__axi__awburst, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_axi_awsize", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:66.25-66.37\000", p_m__axi__awsize, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_axi_awlen", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:65.25-65.36\000", p_m__axi__awlen, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "m_axi_awaddr", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:64.25-64.37\000", p_m__axi__awaddr, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "m_axi_rready", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:61.25-61.37\000", p_m__axi__rready, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_axi_rvalid", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:60.25-60.37\000", p_m__axi__rvalid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_axi_rlast", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:59.25-59.36\000", p_m__axi__rlast, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_axi_rresp", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:58.25-58.36\000", p_m__axi__rresp, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_axi_rdata", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:57.25-57.36\000", p_m__axi__rdata, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_axi_arready", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:54.25-54.38\000", p_m__axi__arready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "m_axi_arvalid", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:53.25-53.38\000", p_m__axi__arvalid, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "m_axi_arburst", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:52.25-52.38\000", p_m__axi__arburst, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_axi_arsize", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:51.25-51.37\000", p_m__axi__arsize, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "m_axi_arlen", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:50.25-50.36\000", p_m__axi__arlen, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "m_axi_araddr", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:49.25-49.37\000", p_m__axi__araddr, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "wr_stream_data", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:46.25-46.39\000", p_wr__stream__data, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "wr_stream_ready", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:45.25-45.40\000", p_wr__stream__ready, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "wr_stream_valid", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:44.25-44.40\000", p_wr__stream__valid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "wr_error", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:41.34-41.42\000", p_wr__error, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "wr_done", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:41.25-41.32\000", p_wr__done, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "wr_cmd_beats", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:40.25-40.37\000", p_wr__cmd__beats, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "wr_cmd_addr", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:39.25-39.36\000", p_wr__cmd__addr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "wr_cmd_ready", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:38.25-38.37\000", p_wr__cmd__ready, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "wr_cmd_valid", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:37.25-37.37\000", p_wr__cmd__valid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rd_stream_last", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:34.25-34.39\000", p_rd__stream__last, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "rd_stream_data", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:33.25-33.39\000", p_rd__stream__data, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "rd_stream_ready", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:32.25-32.40\000", p_rd__stream__ready, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rd_stream_valid", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:31.25-31.40\000", p_rd__stream__valid, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "rd_error", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:28.34-28.42\000", p_rd__error, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "rd_done", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:28.25-28.32\000", p_rd__done, 0, debug_item::OUTPUT|debug_item::DRIVEN_SYNC);
		items->add(path, "rd_cmd_beats", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:27.25-27.37\000", p_rd__cmd__beats, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rd_cmd_addr", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:26.25-26.36\000", p_rd__cmd__addr, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rd_cmd_ready", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:25.25-25.37\000", p_rd__cmd__ready, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "rd_cmd_valid", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:24.25-24.37\000", p_rd__cmd__valid, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "rst", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:21.25-21.28\000", p_rst, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "clk", "src\000shardware/eml_training/b2_neon_hbm_ring/eml_hbm2_axi_dma.v:20.25-20.28\000", p_clk, 0, debug_item::INPUT|debug_item::UNDRIVEN);
	}
}

} // namespace cxxrtl_design

extern "C"
cxxrtl_toplevel cxxrtl_design_create() {
	return new _cxxrtl_toplevel { std::unique_ptr<cxxrtl_design::p_eml__hbm2__axi__dma>(new cxxrtl_design::p_eml__hbm2__axi__dma) };
}
