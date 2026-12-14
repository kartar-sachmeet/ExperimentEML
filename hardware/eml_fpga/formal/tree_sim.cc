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
// \src: tree_ports.v:2.1-10.10
struct p_eml__tree__ports : public module {
	// \src: tree_ports.v:6.31-6.34
	/*output*/ value<28> p_lnv;
	// \src: tree_ports.v:5.31-5.32
	/*output*/ value<28> p_e;
	// \src: tree_ports.v:4.31-4.32
	/*input*/ value<28> p_l;
	// \src: tree_ports.v:3.31-3.32
	/*input*/ value<28> p_x;
	// \hdlname: u ln_q20
	// \src: eml_gate0_formal.v:54.31-54.37
	/*outline*/ value<28> p_u_2e_ln__q20;
	// \hdlname: u le
	// \src: eml_gate0_formal.v:56.24-56.26
	/*outline*/ value<50> p_u_2e_le;
	// \hdlname: u prod
	// \src: eml_gate0_formal.v:58.24-58.28
	/*outline*/ value<50> p_u_2e_prod;
	// \hdlname: t e_q20
	// \src: eml_gate0_formal.v:44.31-44.36
	/*outline*/ value<28> p_t_2e_e__q20;
	// \hdlname: t xe
	// \src: eml_gate0_formal.v:46.24-46.26
	/*outline*/ value<50> p_t_2e_xe;
	// \hdlname: t prod
	// \src: eml_gate0_formal.v:47.24-47.28
	/*outline*/ value<50> p_t_2e_prod;
	p_eml__tree__ports(interior) {}
	p_eml__tree__ports() {
		reset();
	};

	void reset() override;

	bool eval(performer *performer = nullptr) override;

	template<class ObserverT>
	bool commit(ObserverT &observer) {
		bool changed = false;
		return changed;
	}

	bool commit() override {
		observer observer;
		return commit<>(observer);
	}

	void debug_eval();
	debug_outline debug_eval_outline { std::bind(&p_eml__tree__ports::debug_eval, this) };

	void debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs = {}) override;
}; // struct p_eml__tree__ports

void p_eml__tree__ports::reset() {
}

bool p_eml__tree__ports::eval(performer *performer) {
	bool converged = true;
	// \hdlname: u l_q20
	// \src: eml_gate0_formal.v:53.31-53.36
	value<28> p_u_2e_l__q20;
	// \hdlname: t x
	// \src: eml_gate0_formal.v:43.31-43.32
	value<28> p_t_2e_x;
	// connection
	p_t_2e_x = p_x;
	// connection
	p_u_2e_l__q20 = p_l;
	// cells $flatten\u.$eml_gate0_formal.v:58$add$34 $flatten\u.$eml_gate0_formal.v:58$add$33 $flatten\u.$eml_gate0_formal.v:58$sub$31 $flatten\u.$eml_gate0_formal.v:58$sub$29 $flatten\u.$eml_gate0_formal.v:58$add$27 $flatten\u.$eml_gate0_formal.v:58$sub$25 $flatten\u.$eml_gate0_formal.v:58$sub$23
	p_lnv = add_ss<50>(add_ss<50>(sub_ss<50>(sub_ss<50>(add_ss<50>(sub_ss<50>(sub_ss<50>(p_u_2e_l__q20.slice<27>().val().repeat<2>().concat(p_u_2e_l__q20).concat(value<20>{0u}).val(), p_u_2e_l__q20.slice<27>().val().repeat<4>().concat(p_u_2e_l__q20).concat(value<18>{0u}).val()), p_u_2e_l__q20.slice<27>().val().repeat<6>().concat(p_u_2e_l__q20).concat(value<16>{0u}).val()), p_u_2e_l__q20.slice<27>().val().repeat<9>().concat(p_u_2e_l__q20).concat(value<13>{0u}).val()), p_u_2e_l__q20.slice<27>().val().repeat<11>().concat(p_u_2e_l__q20).concat(value<11>{0u}).val()), p_u_2e_l__q20.slice<27>().val().repeat<14>().concat(p_u_2e_l__q20).concat(value<8>{0u}).val()), p_u_2e_l__q20.slice<27>().val().repeat<17>().concat(p_u_2e_l__q20).concat(value<5>{0u}).val()), p_u_2e_l__q20.slice<27>().val().repeat<22>().concat(p_u_2e_l__q20).val()).slice<47,20>().val();
	// cells $flatten\t.$eml_gate0_formal.v:47$sub$20 $flatten\t.$eml_gate0_formal.v:47$add$19 $flatten\t.$eml_gate0_formal.v:47$add$17 $flatten\t.$eml_gate0_formal.v:47$add$15 $flatten\t.$eml_gate0_formal.v:47$add$13 $flatten\t.$eml_gate0_formal.v:47$add$11 $flatten\t.$eml_gate0_formal.v:47$sub$9 $flatten\t.$eml_gate0_formal.v:47$sub$7
	p_e = sub_ss<50>(add_ss<50>(add_ss<50>(add_ss<50>(add_ss<50>(add_ss<50>(sub_ss<50>(sub_ss<50>(p_t_2e_x.slice<27>().concat(p_t_2e_x).concat(value<21>{0u}).val(), p_t_2e_x.slice<27>().val().repeat<3>().concat(p_t_2e_x).concat(value<19>{0u}).val()), p_t_2e_x.slice<27>().val().repeat<6>().concat(p_t_2e_x).concat(value<16>{0u}).val()), p_t_2e_x.slice<27>().val().repeat<10>().concat(p_t_2e_x).concat(value<12>{0u}).val()), p_t_2e_x.slice<27>().val().repeat<12>().concat(p_t_2e_x).concat(value<10>{0u}).val()), p_t_2e_x.slice<27>().val().repeat<14>().concat(p_t_2e_x).concat(value<8>{0u}).val()), p_t_2e_x.slice<27>().val().repeat<16>().concat(p_t_2e_x).concat(value<6>{0u}).val()), p_t_2e_x.slice<27>().val().repeat<19>().concat(p_t_2e_x).concat(value<3>{0u}).val()), p_t_2e_x.slice<27>().val().repeat<22>().concat(p_t_2e_x).val()).slice<47,20>().val();
	return converged;
}

void p_eml__tree__ports::debug_eval() {
	// connection
	p_u_2e_le = p_l.slice<27>().val().repeat<22>().concat(p_l).val();
	// connection
	p_t_2e_xe = p_x.slice<27>().val().repeat<22>().concat(p_x).val();
	// cells $flatten\u.$eml_gate0_formal.v:58$add$34 $flatten\u.$eml_gate0_formal.v:58$add$33 $flatten\u.$eml_gate0_formal.v:58$sub$31 $flatten\u.$eml_gate0_formal.v:58$sub$29 $flatten\u.$eml_gate0_formal.v:58$add$27 $flatten\u.$eml_gate0_formal.v:58$sub$25 $flatten\u.$eml_gate0_formal.v:58$sub$23
	p_u_2e_prod = add_ss<50>(add_ss<50>(sub_ss<50>(sub_ss<50>(add_ss<50>(sub_ss<50>(sub_ss<50>(p_l.slice<27>().val().repeat<2>().concat(p_l).concat(value<20>{0u}).val(), p_l.slice<27>().val().repeat<4>().concat(p_l).concat(value<18>{0u}).val()), p_l.slice<27>().val().repeat<6>().concat(p_l).concat(value<16>{0u}).val()), p_l.slice<27>().val().repeat<9>().concat(p_l).concat(value<13>{0u}).val()), p_l.slice<27>().val().repeat<11>().concat(p_l).concat(value<11>{0u}).val()), p_l.slice<27>().val().repeat<14>().concat(p_l).concat(value<8>{0u}).val()), p_l.slice<27>().val().repeat<17>().concat(p_l).concat(value<5>{0u}).val()), p_u_2e_le);
	// cells $flatten\t.$eml_gate0_formal.v:47$sub$20 $flatten\t.$eml_gate0_formal.v:47$add$19 $flatten\t.$eml_gate0_formal.v:47$add$17 $flatten\t.$eml_gate0_formal.v:47$add$15 $flatten\t.$eml_gate0_formal.v:47$add$13 $flatten\t.$eml_gate0_formal.v:47$add$11 $flatten\t.$eml_gate0_formal.v:47$sub$9 $flatten\t.$eml_gate0_formal.v:47$sub$7
	p_t_2e_prod = sub_ss<50>(add_ss<50>(add_ss<50>(add_ss<50>(add_ss<50>(add_ss<50>(sub_ss<50>(sub_ss<50>(p_x.slice<27>().concat(p_x).concat(value<21>{0u}).val(), p_x.slice<27>().val().repeat<3>().concat(p_x).concat(value<19>{0u}).val()), p_x.slice<27>().val().repeat<6>().concat(p_x).concat(value<16>{0u}).val()), p_x.slice<27>().val().repeat<10>().concat(p_x).concat(value<12>{0u}).val()), p_x.slice<27>().val().repeat<12>().concat(p_x).concat(value<10>{0u}).val()), p_x.slice<27>().val().repeat<14>().concat(p_x).concat(value<8>{0u}).val()), p_x.slice<27>().val().repeat<16>().concat(p_x).concat(value<6>{0u}).val()), p_x.slice<27>().val().repeat<19>().concat(p_x).concat(value<3>{0u}).val()), p_t_2e_xe);
	// cells $flatten\u.$eml_gate0_formal.v:58$add$34 $flatten\u.$eml_gate0_formal.v:58$add$33 $flatten\u.$eml_gate0_formal.v:58$sub$31 $flatten\u.$eml_gate0_formal.v:58$sub$29 $flatten\u.$eml_gate0_formal.v:58$add$27 $flatten\u.$eml_gate0_formal.v:58$sub$25 $flatten\u.$eml_gate0_formal.v:58$sub$23
	p_u_2e_ln__q20 = p_u_2e_prod.slice<47,20>().val();
	// cells $flatten\t.$eml_gate0_formal.v:47$sub$20 $flatten\t.$eml_gate0_formal.v:47$add$19 $flatten\t.$eml_gate0_formal.v:47$add$17 $flatten\t.$eml_gate0_formal.v:47$add$15 $flatten\t.$eml_gate0_formal.v:47$add$13 $flatten\t.$eml_gate0_formal.v:47$add$11 $flatten\t.$eml_gate0_formal.v:47$sub$9 $flatten\t.$eml_gate0_formal.v:47$sub$7
	p_t_2e_e__q20 = p_t_2e_prod.slice<47,20>().val();
}

CXXRTL_EXTREMELY_COLD
void p_eml__tree__ports::debug_info(debug_items *items, debug_scopes *scopes, std::string path, metadata_map &&cell_attrs) {
	assert(path.empty() || path[path.size() - 1] == ' ');
	if (scopes) {
		scopes->add(path.empty() ? path : path.substr(0, path.size() - 1), "eml_tree_ports", metadata_map({
			{ "top", UINT64_C(1) },
			{ "src", "tree_ports.v:2.1-10.10" },
		}), std::move(cell_attrs));
		scopes->add(path, "u", "eml_ln_lns_comb", "src\000seml_gate0_formal.v:52.1-61.10\000", "src\000stree_ports.v:9.21-9.48\000");
		scopes->add(path, "t", "eml_exp_tree", "src\000seml_gate0_formal.v:42.1-50.10\000", "src\000stree_ports.v:8.21-8.41\000");
	}
	if (items) {
		items->add(path, "u l_q20", "src\000seml_gate0_formal.v:53.31-53.36\000", debug_alias(), p_l);
		items->add(path, "u ln_q20", "src\000seml_gate0_formal.v:54.31-54.37\000", debug_eval_outline, p_u_2e_ln__q20);
		items->add(path, "u le", "src\000seml_gate0_formal.v:56.24-56.26\000", debug_eval_outline, p_u_2e_le);
		items->add(path, "u prod", "src\000seml_gate0_formal.v:58.24-58.28\000", debug_eval_outline, p_u_2e_prod);
		items->add(path, "t x", "src\000seml_gate0_formal.v:43.31-43.32\000", debug_alias(), p_x);
		items->add(path, "t e_q20", "src\000seml_gate0_formal.v:44.31-44.36\000", debug_eval_outline, p_t_2e_e__q20);
		items->add(path, "t xe", "src\000seml_gate0_formal.v:46.24-46.26\000", debug_eval_outline, p_t_2e_xe);
		items->add(path, "t prod", "src\000seml_gate0_formal.v:47.24-47.28\000", debug_eval_outline, p_t_2e_prod);
		items->add(path, "lnv", "src\000stree_ports.v:6.31-6.34\000", p_lnv, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "e", "src\000stree_ports.v:5.31-5.32\000", p_e, 0, debug_item::OUTPUT|debug_item::DRIVEN_COMB);
		items->add(path, "l", "src\000stree_ports.v:4.31-4.32\000", p_l, 0, debug_item::INPUT|debug_item::UNDRIVEN);
		items->add(path, "x", "src\000stree_ports.v:3.31-3.32\000", p_x, 0, debug_item::INPUT|debug_item::UNDRIVEN);
	}
}

} // namespace cxxrtl_design

extern "C"
cxxrtl_toplevel cxxrtl_design_create() {
	return new _cxxrtl_toplevel { std::unique_ptr<cxxrtl_design::p_eml__tree__ports>(new cxxrtl_design::p_eml__tree__ports) };
}
