// Run a single descriptor twice without a reset; report all AXI requests on an invalid descriptor.
#include "b2_cxxrtl.cc"
#include <cstdio>
#include <cstdlib>
int main(int argc,char**argv) {
  cxxrtl_design::p_eml__b2__channel d;
  auto tick=[&](){d.p_clk.set(false); d.step(); d.p_clk.set(true); d.step();};
  std::string mode=argc>1?argv[1]:"restart";
  bool invalid=mode=="invalid" || mode=="invalid_write";
  bool stray=mode=="stray";
  d.p_rst.set(true);tick();d.p_rst.set(false);
  d.p_cfg__cpb.set(1u);d.p_cfg__max__len.set(127u);d.p_desc__we.set(true);
  d.p_desc__rd__addr.set(mode=="invalid"?0xffcull:0xfe0ull);d.p_desc__rd__beats.set(invalid?386u:1u);
  d.p_desc__mode.set(mode=="invalid_write"?1u:0u);d.p_desc__wr__beats.set(mode=="invalid_write"?386u:0u);
  d.p_desc__wr__addr.set(0x1ffCull);tick();d.p_desc__we.set(false);
  d.p_n__tiles.set(1u);d.p_m__arready.set(true);d.p_m__awready.set(true);d.p_m__wready.set(true);
  for(int pass=0;pass<((stray||invalid)?1:2);pass++){
    d.p_start.set(true);tick();d.p_start.set(false);
    int requests=0,observed=0,cycles=0;bool pending=false;unsigned id=0;
    for(;cycles<4096;cycles++){
      d.p_m__bvalid.set(stray && cycles==0);
      d.p_m__rvalid.set(pending || (stray && cycles==0));d.p_m__rid.set(stray && cycles==0?7u:id);d.p_m__rlast.set(true);
      d.p_clk.set(false);d.step();
      if(d.p_obs__valid.get<bool>())observed++;
      if(d.p_done.get<bool>())break;
      pending=d.p_m__arvalid.get<bool>();
      if(pending){id=d.p_m__arid.get<unsigned>();requests++;if(invalid)break;}
      tick();
    }
    printf("%d %d %d %u\n",requests,observed,cycles,d.p_err.get<unsigned>());
  }
}
