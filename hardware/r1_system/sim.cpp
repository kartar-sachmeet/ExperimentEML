// Memory and sink only. No command generation or arithmetic in the host.
#include "Vr1_system.h"
#include "memory.hpp"
int main(int argc,char** argv){
    bool capped=argc==7 && std::string(argv[6])=="--fixed-64";
    bool first_layer=argc==7 && std::string(argv[6])=="--first-layer";
    check(argc==6 || capped || first_layer,"image constants output prompt decisions [--fixed-64|--first-layer]");
    std::string folder=argv[1];
    Vr1_system b;
    constexpr int ports=sizeof(b.araddr)/sizeof(b.araddr[0]);
    static_assert(ports<=32);
    check(!capped || ports<=8,"fixed model supports up to eight ports");
    std::vector<Image> w;
    for(int j=0;j<(ports==32 ? ports : 2);j++){
        char name[32];
        snprintf(name,sizeof name,ports==32?"/port%02d.bin":"/channel%d.bin",j);
        w.emplace_back(folder+name);
    }
    U histogram[33]={}, per_port[32]={};
    Image rom(argv[2]);
    FILE* f=fopen(argv[3],"wb");check(f,"output");

    b.prompt=std::stoul(argv[4]); b.decisions=std::stoul(argv[5]);
    check(!first_layer || (b.prompt==1 && b.decisions==2),"first layer requires smoke fixture");
    b.base=0;b.rst=1;b.clk=0;b.start=0;
    b.eval(); b.clk=1;b.eval();b.clk=0;b.eval();
    b.rst=0;b.start=1;

    std::deque<Burst> queue[ports];
    unsigned held=0,peak=0;
    U deferred=0,blocked=0,backpressure=0,state[256]={};
    U by_op[32][3]={}; // Total, arithmetic ISSUE and RESPONSE clocks.
    U bank=0,attention=0,commands=0;
    std::vector<unsigned char> cache((b.prompt+b.decisions)*28*4096);
    Burst store{},read{};
    bool resp=false;
    U beats=0,stores=0,reads=0,emits=0;
    std::vector<U> layer(8*1536);
    for(U t=0;t<2000000000;t++){
        b.rom_ready=t%19!=0;b.rom_error=0;b.emit_ready=t%7!=0;
#ifdef R1_PROMPT_WORD
        // Reference for another one-token prompt: word 0 holds only the prompt.
        U word=b.rom_addr==0 ? U(R1_PROMPT_WORD) : U(b.rom_addr);
#else
        U word=U(b.rom_addr);
#endif
        if(b.rom_valid) memcpy(&b.rom_data,rom.get(word*8,8),8);
        b.arready=unsigned((1ull<<ports)-1);b.rvalid=0;b.rlast=0;
        // Each physical stripe serves one 32-byte beat per clock. Hold
        // stalled responses across slots until the receiver accepts them.
        unsigned slot=3u<<(2*(t%(ports/2)));
        unsigned grants=held | (slot & ~((held&0x55 ? 0x55u:0u) | (held&0xaa ? 0xaau:0u)));
        unsigned waiting=0;
        for(int j=0;j<ports;j++){
            b.rresp[j]=0;
            if(queue[j].empty()) continue;
            if(capped && !(grants>>j&1)){waiting++;continue;}
            auto &r=queue[j].front();
            b.rid[j]=r.id;b.rvalid|=1u<<j;
            if(r.left==1)b.rlast|=1u<<j;
            memcpy(&b.rdata[j][0],w[ports==32?j:j%2].get(ports==32 ? r.addr&0x1fffffff : r.addr,32),32);
        }
        b.awready=!store.left&&!resp;b.wready=store.left && t%11!=0;
        b.bvalid=resp;b.bresp=0;b.bid=store.id;
        b.kv_arready=!read.left;b.kv_rvalid=read.left!=0;b.kv_rresp=0;
        b.kv_rlast=read.left==1;b.kv_rid=read.id;
        if(read.left)memcpy(&b.kv_rdata[0],cache.data()+read.addr,32);
        b.eval();
        held=b.rvalid & ~b.rready;
        unsigned accepted=__builtin_popcount(b.rvalid & b.rready);
        if(!b.done)histogram[accepted]++;
        if(accepted>peak)peak=accepted;
        check(!capped || peak<=2,"weight bandwidth");
        deferred+=waiting;
        blocked+=waiting!=0;
        backpressure+=held!=0;
        if(!b.done)state[b.debug_state]++;
        if(!b.done){
            check(b.op<32,"opcode");
            by_op[b.op][0]++;
            if(b.debug_state==5 || b.debug_state==6) by_op[b.op][b.debug_state-4]++;
        }
        bank+=b.debug_state==18 || b.debug_state==19;
        commands+=b.debug_state==18;
        attention+=b.op==10;
        if(b.fault || t%5000000==4999999){
            fprintf(stderr,"cycle %lu step %u layer %u op %u state %u fault %u\n",t,b.step,b.layer,b.op,b.debug_state,b.fault);
            check(!b.fault,"RTL fault");
        }
        if(b.done){
            printf("cycles %lu weight_beats %lu kv_written %lu kv_read %lu\n",t,beats,stores,reads);
            for(auto &q:queue) check(q.empty(),"weight drain");
            check(emits==b.decisions && !store.left && !read.left && !resp,"drain");
            check(!ferror(f) && fclose(f)==0,"trace close");
            printf("memory %u %u %u %lu %lu %lu drained\n",ports,capped,peak,blocked,deferred,backpressure);
            if(ports==32){
                for(int j=0;j<ports;j++)printf("port %d beats %lu\n",j,per_port[j]);
                for(int j=0;j<=ports;j++)if(histogram[j])printf("concurrency %d cycles %lu\n",j,histogram[j]);
            }
            for(int i=0;i<32;i++)if(by_op[i][0])
                printf("opcode %d %lu %lu %lu\n",i,by_op[i][0],by_op[i][1],by_op[i][2]);
            for(int i=0;i<256;i++)if(state[i])printf("state %d %lu\n",i,state[i]);
            return 0;
        }
        if(b.bvalid && b.bready)resp=false;
        if(b.awvalid && b.awready){
            check(b.awlen==127 && b.awsize==5 && b.awaddr+4096<=cache.size(),"AW");
            store={b.awaddr,128,b.awid};
        }
        if(b.wvalid && b.wready){
            check(b.wlast==(store.left==1)&& b.wstrb==0xffffffff,"W");
            memcpy(cache.data()+store.addr,&b.wdata[0],32);
            store.addr+=32;stores++;if(!--store.left)resp=true;
        }
        if(b.kv_rvalid && b.kv_rready){read.addr+=32;read.left--;reads++;}
        if(b.kv_arready && b.kv_arvalid){
            check((b.kv_arlen==127 || b.kv_arlen==0) && b.kv_arsize==5 && b.kv_araddr+(b.kv_arlen+1)*32<=cache.size(),"AR");
            read={b.kv_araddr,b.kv_arlen+1u,b.kv_arid};
        }
        for(int j=0;j<ports;j++){
            if((b.rvalid & b.rready)>>j&1){
                auto &r=queue[j].front();beats++;per_port[j]++;r.addr+=32;
                if(!--r.left)queue[j].pop_front();
            }
            if((b.arready & b.arvalid)>>j&1){
                if(ports==32)check((b.araddr[j]>>29)==unsigned(j) && !(b.araddr[j]&31)
                    && b.arsize[j]==5 && b.arburst[j]==1 && b.arlen[j]<16
                    && (b.araddr[j]&4095)+32*(b.arlen[j]+1)<=4096,"physical HBM burst");
                queue[j].push_back({b.araddr[j],b.arlen[j]+1u,b.arid[j]});
            }
        }
        if(b.debug_we && b.op==18 && b.debug_addr%32768<1536)
            layer.at(b.debug_addr/32768*1536+b.debug_addr%32768)=b.debug_word;
        if(b.valid && b.ready && b.op==18){
            size_t words=size_t(b.batch_count)*1536;
            check(fwrite(layer.data(),8,words,f)==words && !fflush(f),"layer write");
            printf("layer %u %u %lu\n",b.step,b.layer,t);fflush(stdout);
            if(first_layer){
                check(!b.step && !b.layer && !ferror(f) && !fclose(f),"first layer");
                for(auto &q:queue)check(q.empty(),"first layer queues");
                printf("first_layer cycles %lu bank %lu commands %lu peak %u full %lu beats %lu\n",
                    t,bank,commands,peak,histogram[ports],beats);
                for(int i=0;i<32;i++)if(by_op[i][0])
                    printf("opcode %d %lu %lu %lu\n",i,by_op[i][0],by_op[i][1],by_op[i][2]);
                return 0;
            }
        }
        if(b.valid && b.ready && b.op==21) check(fwrite(&b.data,8,1,f)==1,"logit write");
        if(b.emit_valid && b.emit_ready){printf("at %lu bank %lu commands %lu attention %lu beats %lu reads %lu\n",t,bank,commands,attention,beats,reads);printf("token %u\n",b.emit_token);fflush(stdout);emits++;}
        b.clk=1;b.eval();b.start=0;b.clk=0;
    }
    throw std::runtime_error("watchdog");
}
