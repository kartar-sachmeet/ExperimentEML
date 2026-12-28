// Memory and sink only for r1_dual. One set of 32 HBM ports serves both
// contexts. Each context has its own ROM port, KV memory, emit sink and trace
// file in the sim.cpp format. Contexts see different ROM and emit stalls.
#include "Vr1_dual.h"
#include "../../r1_system/memory.hpp"
int main(int argc,char** argv){
    check(argc==5,"ports constants output_dir decisions");
    std::string folder=argv[1], out=argv[3];
    Vr1_dual b;
    constexpr int ports=sizeof(b.araddr)/sizeof(b.araddr[0]);
    static_assert(ports==32);
    std::vector<Image> w;
    for(int j=0;j<ports;j++){
        char name[32];
        snprintf(name,sizeof name,"/port%02d.bin",j);
        w.emplace_back(folder+name);
    }
    Image rom(argv[2]);
    U histogram[33]={}, per_port[32]={};
    b.prompt=1; b.decisions=std::stoul(argv[4]);
    const U base[2]={0,1ull<<33};
    FILE* f[2];
    std::vector<unsigned char> cache[2];
    std::vector<U> layer[2];
    Burst store[2]{},read[2]{};
    bool resp[2]={};
    U stores[2]={},reads[2]={},emits[2]={},waits[2]={},state[2][256]={};
    for(int c=0;c<2;c++){
        f[c]=fopen((out+"/out"+std::to_string(c)+".bin").c_str(),"wb"); check(f[c],"output");
        cache[c].resize((b.prompt+b.decisions)*28*4096);
        layer[c].resize(1536);
        b.prompt_base[c]=c; b.base[c]=base[c];
    }
    b.rst=1;b.clk=0;b.start=0;
    b.eval(); b.clk=1;b.eval();b.clk=0;b.eval();
    b.rst=0;b.start=1;
    std::deque<Burst> queue[ports];
    unsigned peak=0;
    U beats=0,starts=0;
    for(U t=0;t<2000000000;t++){
        const unsigned rom_gap[2]={19,17}, emit_gap[2]={7,5};
        b.rom_ready=b.rom_error=b.emit_ready=0;
        for(int c=0;c<2;c++){
            b.rom_ready|=unsigned(t%rom_gap[c]!=0)<<c;
            b.emit_ready|=unsigned(t%emit_gap[c]!=0)<<c;
            if(b.rom_valid>>c&1) memcpy(&b.rom_data[c],rom.get(U(b.rom_addr[c])*8,8),8);
        }
        b.arready=~0u;b.rvalid=0;b.rlast=0;
        for(int j=0;j<ports;j++){
            b.rresp[j]=0;
            if(queue[j].empty()) continue;
            auto &r=queue[j].front();
            b.rid[j]=r.id;b.rvalid|=1u<<j;
            if(r.left==1)b.rlast|=1u<<j;
            memcpy(&b.rdata[j][0],w[j].get(r.addr&0x1fffffff,32),32);
        }
        b.awready=b.wready=b.bvalid=b.kv_arready=b.kv_rvalid=b.kv_rlast=0;
        for(int c=0;c<2;c++){
            b.awready|=unsigned(!store[c].left&&!resp[c])<<c;
            b.wready|=unsigned(store[c].left && t%(11+2*c)!=0)<<c;
            b.bvalid|=unsigned(resp[c])<<c; b.bresp[c]=0; b.bid[c]=store[c].id;
            b.kv_arready|=unsigned(!read[c].left)<<c;
            b.kv_rvalid|=unsigned(read[c].left!=0)<<c; b.kv_rresp[c]=0;
            b.kv_rlast|=unsigned(read[c].left==1)<<c; b.kv_rid[c]=read[c].id;
            if(read[c].left)memcpy(&b.kv_rdata[c][0],cache[c].data()+read[c].addr,32);
        }
        b.eval();
        unsigned accepted=__builtin_popcount(b.rvalid & b.rready);
        if(!b.done)histogram[accepted]++;
        if(accepted>peak)peak=accepted;
        starts+=b.bank_start;
        for(int c=0;c<2;c++) if(!b.done){
            state[c][b.debug_state[c]]++;
            waits[c]+=b.debug_state[c]==18 && !b.bank_start;
        }
        if(b.fault || t%5000000==4999999){
            fprintf(stderr,"cycle %lu steps %u %u layers %u %u ops %u %u states %u %u fault %u lockstep %u\n",
                    t,b.step[0],b.step[1],b.layer[0],b.layer[1],b.op[0],b.op[1],
                    b.debug_state[0],b.debug_state[1],b.fault,b.lockstep_fault);
            check(!b.fault,"RTL fault");
        }
        if(b.done){
            printf("cycles %lu weight_beats %lu bank_starts %lu\n",t,beats,starts);
            for(auto &q:queue) check(q.empty(),"weight drain");
            for(int c=0;c<2;c++){
                check(emits[c]==b.decisions && !store[c].left && !read[c].left && !resp[c],"drain");
                check(!ferror(f[c]) && fclose(f[c])==0,"trace close");
                printf("ctx %d kv_written %lu kv_read %lu bank_wait %lu\n",c,stores[c],reads[c],waits[c]);
                for(int i=0;i<256;i++)if(state[c][i])printf("ctx %d state %d %lu\n",c,i,state[c][i]);
            }
            printf("memory %u %u drained\n",ports,peak);
            for(int j=0;j<ports;j++)printf("port %d beats %lu\n",j,per_port[j]);
            for(int j=0;j<=ports;j++)if(histogram[j])printf("concurrency %d cycles %lu\n",j,histogram[j]);
            return 0;
        }
        for(int c=0;c<2;c++){
            if((b.bvalid&b.bready)>>c&1)resp[c]=false;
            if((b.awvalid&b.awready)>>c&1){
                // Each context writes only inside its own KV aperture.
                U a=b.awaddr[c]-base[c];
                check(b.awaddr[c]>=base[c] && b.awlen[c]==127 && b.awsize[c]==5 && a+4096<=cache[c].size(),"AW");
                store[c]={a,128,b.awid[c]};
            }
            if((b.wvalid&b.wready)>>c&1){
                check(bool(b.wlast>>c&1)==(store[c].left==1) && b.wstrb[c]==0xffffffff,"W");
                memcpy(cache[c].data()+store[c].addr,&b.wdata[c][0],32);
                store[c].addr+=32;stores[c]++;if(!--store[c].left)resp[c]=true;
            }
            if((b.kv_rvalid&b.kv_rready)>>c&1){read[c].addr+=32;read[c].left--;reads[c]++;}
            if((b.kv_arready&b.kv_arvalid)>>c&1){
                U a=b.kv_araddr[c]-base[c], n=b.kv_arlen[c]+1u;
                check(b.kv_araddr[c]>=base[c] && (n==128 || n==1) && b.kv_arsize[c]==5 &&
                      a+n*32<=cache[c].size(),"AR");
                read[c]={a,unsigned(n),b.kv_arid[c]};
            }
        }
        for(int j=0;j<ports;j++){
            if((b.rvalid & b.rready)>>j&1){
                auto &r=queue[j].front();beats++;per_port[j]++;r.addr+=32;
                if(!--r.left)queue[j].pop_front();
            }
            if((b.arready & b.arvalid)>>j&1){
                check((b.araddr[j]>>29)==unsigned(j) && !(b.araddr[j]&31)
                    && b.arsize[j]==5 && b.arburst[j]==1 && b.arlen[j]<16
                    && (b.araddr[j]&4095)+32*(b.arlen[j]+1)<=4096,"physical HBM burst");
                queue[j].push_back({b.araddr[j],b.arlen[j]+1u,b.arid[j]});
            }
        }
        for(int c=0;c<2;c++){
            if((b.debug_we>>c&1) && b.op[c]==18 && b.debug_addr[c]%32768<1536)
                layer[c].at(b.debug_addr[c]%32768)=b.debug_word[c];
            if((b.valid&b.ready)>>c&1 && b.op[c]==18){
                check(b.batch_count[c]==1 && fwrite(layer[c].data(),8,1536,f[c])==1536 && !fflush(f[c]),"layer write");
                printf("ctx %d layer %u %u %lu\n",c,b.step[c],b.layer[c],t);fflush(stdout);
            }
            if((b.valid&b.ready)>>c&1 && b.op[c]==21) check(fwrite(&b.data[c],8,1,f[c])==1,"logit write");
            if((b.emit_valid&b.emit_ready)>>c&1){
                printf("ctx %d at %lu beats %lu\nctx %d token %u\n",c,t,beats,c,b.emit_token[c]);
                fflush(stdout); emits[c]++;
            }
        }
        b.clk=1;b.eval();b.start=0;b.clk=0;
    }
    throw std::runtime_error("watchdog");
}
