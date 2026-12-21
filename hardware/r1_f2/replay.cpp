// Memory-only stand-in for the F2 shell. Test the actual remapped addresses.
#include "Vr1_f2_smoke.h"
#include "../r1_system/memory.hpp"
int main(int argc, char **argv) {
    check(argc==3,"image constants");
    std::string folder=argv[1];
    Image weights[2]={folder+"/channel0.bin",folder+"/channel1.bin"};
    Image rom(argv[2]);
    Vr1_f2_smoke b;
    std::deque<Burst> queue[4];
    std::vector<unsigned char> kv(2*28*4096);
    Burst write{},read{};
    bool resp=false;
    U target=0, due=0, lines=0, beats=0, reads=0, stores=0;
    auto tick=[&](){ b.clk=1;b.eval();b.clk=0;b.eval(); };
    b.rst=1;b.start=0;tick();b.rst=0;
    for(U t=0;t<500000000;t++){
        b.start=t==0;
        b.const_ready=!due && t%7!=0;
        b.const_rvalid=due && t>=due;b.const_last=1;b.const_resp=0;
        if(b.const_rvalid){
            // Last line in the staged image is zero-padded.
            check(target<rom.size,"constant address");
            auto n=std::min<U>(64,rom.size-target);
            memset(&b.const_data[0],0,64);
            memcpy(&b.const_data[0],rom.get(target,n),n);
        }
        b.arready=t%13 ? 15 : 0;
        b.rvalid=0;b.rlast=0;
        for(unsigned j=0;j<4;j++) {
            if(queue[j].empty())continue;
            const auto &r=queue[j].front();
            b.rvalid|=1<<j;
            b.rlast|=(r.left==1)<<j;
            b.rid[j]=r.id;b.rresp[j]=0;
            memcpy(&b.rdata[j][0],weights[j%2].get(r.addr,32),32);
        }
        b.awready=!write.left && !resp;b.wready=write.left && t%11!=0;
        b.bvalid=resp;b.bresp=0;b.bid=write.id;
        b.kv_arready=!read.left;b.kv_rvalid=read.left!=0;b.kv_rresp=0;
        b.kv_rlast=read.left==1;b.kv_rid=read.id;
        if(read.left)memcpy(&b.kv_rdata[0],kv.data()+read.addr,32);
        b.eval();
        check(!b.fault,"core fault");
        if(t%10000000==0)fprintf(stderr,"cycle %lu lines %lu beats %lu\n",t,lines,beats);
        if(b.done){
            for(auto &q:queue)check(q.empty(),"weight drain");
            check(!due && !resp && !read.left && !write.left,"DDR drain");
            check(b.passed && b.cycles==t && b.weight_beats==beats,"self-test");
            check(stores==7168 && reads==10752,"cache traffic");
            printf("PASS cycles %lu tokens %u %u beats %lu constant_lines %lu KV %lu %lu\n",
                t,b.first_token,b.second_token,beats,lines,stores,reads);
            return 0;
        }
        if(b.const_valid && b.const_ready){
            check(!(b.const_addr&63) && b.const_addr>=(1ull<<34),"ROM window");
            target=b.const_addr-(1ull<<34);due=t+17;lines++;
        }
        if(b.const_rvalid && b.const_rready)due=0;
        if(b.bvalid && b.bready)resp=false;
        if(b.awvalid && b.awready){
            check(b.awlen==127 && b.awsize==5 && b.awaddr+4096<=kv.size(),"AW");
            write={b.awaddr,128,b.awid};
        }
        if(b.wvalid && b.wready){
            check(b.wlast==(write.left==1) && b.wstrb==0xffffffff,"W");
            memcpy(kv.data()+write.addr,&b.wdata[0],32);
            write.addr+=32;stores++;if(!--write.left)resp=true;
        }
        if(b.kv_rvalid && b.kv_rready){read.addr+=32;read.left--;reads++;}
        if(b.kv_arready && b.kv_arvalid){
            check((b.kv_arlen==127 || b.kv_arlen==0) && b.kv_arsize==5 &&
                  b.kv_araddr+(b.kv_arlen+1)*32<=kv.size(),"AR");
            read={b.kv_araddr,b.kv_arlen+1u,b.kv_arid};
        }
        for(unsigned j=0;j<4;j++){
            if((b.rvalid & b.rready)>>j&1){
                auto &r=queue[j].front();beats++;r.addr+=32;
                if(!--r.left)queue[j].pop_front();
            }
            if((b.arready & b.arvalid)>>j&1){
                U addr=b.hbm_addr[j], n=b.arlen[j]+1u;
                check(addr>>31==j%2 && !(addr&31) && b.arsize[j]==5 &&
                      b.arburst[j]==1 && (addr&4095)+32*n<=4096,"HBM burst");
                queue[j].push_back({addr&0x7fffffffull,unsigned(n),b.arid[j]});
            }
        }
        tick();
    }
    throw std::runtime_error("watchdog");
}
