// Run against a freshly elaborated shell using BAR0 only.
#define main fixture_main
#include "test_f2_v2_axi_cxxrtl.cc"
#undef main
#include <stdexcept>

static void require(bool ok, const char *message) {
    if (!ok) throw std::runtime_error(message);
}

int main() {
    AxiDriver bus;
    bus.reset();
    auto &t = bus.top;
    for (bool data_first : {false, true}) {
        bus.write_reg(0x18, 0xaabbccdd);
        t.p_s__axi__bready.set(false);
        t.p_s__axi__awvalid.set(!data_first);
        t.p_s__axi__wvalid.set(data_first);
        t.p_s__axi__awaddr.set(0x18u);
        t.p_s__axi__wdata.set(0x11223344u);
        t.p_s__axi__wstrb.set(5u);
        bus.tick();
        t.p_s__axi__awvalid.set(false);
        t.p_s__axi__wvalid.set(false);
        for (int i=0;i<4;++i) {bus.tick(); require(!t.p_s__axi__bvalid.get<bool>(), "early B");}
        t.p_s__axi__awaddr.set(data_first ? 0x18u : 0x48u);
        t.p_s__axi__wstrb.set(data_first ? 15u : 5u);
        t.p_s__axi__wdata.set(data_first ? 0u : 0x11223344u);
        t.p_s__axi__awvalid.set(data_first);
        t.p_s__axi__wvalid.set(!data_first);
        bus.tick();
        t.p_s__axi__awvalid.set(false); t.p_s__axi__wvalid.set(false);
        for (int i=0;i<5;++i) {
            require(t.p_s__axi__bvalid.get<bool>() && !t.p_s__axi__bresp.get<unsigned>(), "B stall");
            bus.tick();
        }
        t.p_s__axi__bready.set(true); bus.tick();
        t.p_s__axi__rready.set(false);
        t.p_s__axi__araddr.set(0x18u); t.p_s__axi__arvalid.set(true); bus.tick();
        t.p_s__axi__arvalid.set(false);
        bus.write_reg(0x18, 0);
        for (int i=0;i<5;++i) {
            require(t.p_s__axi__rvalid.get<bool>() && t.p_s__axi__rdata.get<unsigned>()==0xaa22cc44 &&
                    !t.p_s__axi__rresp.get<unsigned>(), "R stall or lost write strobe");
            bus.tick();
        }
        t.p_s__axi__rready.set(true); bus.tick();
    }
    unsigned clusters = (bus.read_reg(4)>>16)&255;
    unsigned lanes = (bus.read_reg(4)>>8)&255;
    unsigned streams = clusters*16*lanes;
    bus.write_stream_inputs(0,0,0,{1.0},2.0);
    bus.write_reg(0x24,0);
    t.p_s__axi__rready.set(false);
    t.p_s__axi__araddr.set(0x2cu); t.p_s__axi__arvalid.set(true);
    bus.tick(); t.p_s__axi__arvalid.set(false);
    bus.write_reg(0x24,1);
    require(t.p_s__axi__rvalid.get<bool>() &&
            t.p_s__axi__rdata.get<unsigned>()==f32_to_u32(2.0f), "slot read selector changed");
    t.p_s__axi__rready.set(true); bus.tick();
    // Explicitly initialize both operands. All lanes trap at exactly PC zero.
    for (unsigned c=0; c<clusters; ++c)
        for (unsigned ctx=0;ctx<16;++ctx)
            for (unsigned lane=0;lane<lanes;++lane)
                bus.write_stream_inputs(c,ctx,lane,{1},0);
    bus.write_reg(0x14,0); bus.write_reg(0x1c,(2u<<18)|(1u<<9));
    bus.write_reg(0x10,1);
    unsigned emitted=0, drained=0;
    auto check_head = [&](bool pop) {
        unsigned offset=drained%streams;
        unsigned batch=drained/streams;
        unsigned hi=((uint32_t(0xffff+batch)&65535)<<16) | ((offset/(lanes*16))<<8) | ((offset/lanes)%16);
        unsigned lo=((offset%lanes)<<24)|(1u<<21);
        require(bus.read_reg(0x40)==hi && bus.read_reg(0x3c)==lo,"head tuple");
        if (pop) {bus.write_reg(0x44,1); ++drained;}
    };
    unsigned batches=streams>512 ? 2 : 6;
    for (unsigned i=0;i<batches;++i) {
        if (streams<=512 && 512-(emitted-drained)<streams) {
            require(bus.read_reg(4)&128,"admission stall");
            require(bus.write_reg(0,9)==2,"admission BRESP");
            while (512-(emitted-drained)<streams) check_head(true);
        }
        bus.write_reg(0x48,(65535+i)&65535);
        require(bus.write_reg(0,9)==0,"start rejected");
        bus.write_reg(0x48,(i+7)&65535);
        for (unsigned k=0;k<10000 && !(bus.read_reg(0x38)&1023);++k) bus.tick();
        check_head(false);
        for (unsigned k=0;k<3000;++k) bus.tick();
        if (streams>512) {
            require(bus.read_reg(0x38)==(0x80000000u|512),"large batch full");
            require(bus.read_reg(4)&1,"grant must wait");
            for (unsigned n=512;n<streams;++n) check_head(true);
        }
        for (unsigned k=0;k<1000 && (bus.read_reg(4)&1);++k) bus.tick();
        require(bus.read_reg(0x58)==((1u<<clusters)-1),"full cluster fault mask");
        require((bus.read_reg(4)&0x47)==6,"done, trap, no overflow");
        emitted+=streams;
        require((bus.read_reg(0x38)&1023)==emitted-drained,"replay count");
        if (streams>512) while (drained<emitted) check_head(true);
    }
    while (drained<emitted) check_head(true);
    bus.write_reg(0x14,0); bus.write_reg(0x1c,(2u<<18)|1u);
    bus.run_batch(42);
    require(!(bus.read_reg(4)&0x5d) && bus.read_reg(0x58)==0,"stale batch fault");
    std::cout << "verified " << drained << " replay records\n";
}
