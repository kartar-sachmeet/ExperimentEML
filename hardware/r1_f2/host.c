// Run after stage.py verifies the pinned files and the operator loads the R1 AFI.
#include <fpga_mgmt.h>
#include <fpga_dma.h>
#include <fpga_clkgen.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <time.h>
#include <sys/stat.h>

enum { CHUNK=1<<20 };
static _Alignas(4096) unsigned char tx[CHUNK], rx[CHUNK];
static pci_bar_handle_t bar=PCI_BAR_HANDLE_INIT;
static int h2c=-1, c2h=-1;

static void release(void){
    if(h2c>=0) close(h2c);
    if(c2h>=0) close(c2h);
    if(bar!=PCI_BAR_HANDLE_INIT) fpga_pci_detach(bar);
}

static void require(int ok,const char *message){
    if(!ok){fprintf(stderr,"R1 failure: %s\n",message);exit(1);}
}

static uint64_t stamp(void){
    struct timespec t;
    require(clock_gettime(CLOCK_MONOTONIC,&t)==0,"clock");
    return 1000000000ull*t.tv_sec+t.tv_nsec;
}

static uint32_t reg32(unsigned offset){
    uint32_t x;
    require(!fpga_pci_peek(bar,0x500+offset,&x),"OCL read");
    return x;
}

static void burst(unsigned char *data,size_t n,uint64_t address,int verify){
    size_t span=(n+63)&~(size_t)63;
    memset(data+n,0,span-n);
    if(verify){
        require(!fpga_dma_burst_read(c2h,rx,span,address),"DMA read");
        require(!memcmp(data,rx,span),"DMA readback mismatch");
    }else require(!fpga_dma_burst_write(h2c,data,span,address),"DMA write");
}

#define HBM_BASE (1ull<<36)
#if defined(R1_DIRECT32) && !defined(R1_HBM32)
#error "R1_DIRECT32 requires R1_HBM32"
#endif
#ifdef R1_HBM32
#ifdef R1_DIRECT32
#include "direct32.h"
struct direct_input { FILE *file; int verify; };
static uint32_t expected_beats[32];

static void direct_group(void *ctx,unsigned port,uint64_t local,unsigned bytes){
    struct direct_input *input=ctx;
    require(!(local%64) && !(bytes%64) && bytes<=CHUNK && local+bytes<=(1ull<<29),
            "invalid direct DMA range");
    require(fread(tx,1,bytes,input->file)==bytes,"file read");
    burst(tx,bytes,HBM_BASE+((uint64_t)port<<29)+local,input->verify);
    // Each decision consumes the payload in 32-byte beats.
    if(!input->verify) expected_beats[port]+=2*(bytes/32);
}
#else
#include "stripe.h"
static _Alignas(4096) unsigned char stripes[8][CHUNK/8];

static void striped_chunk(unsigned channel,uint64_t offset,size_t n,int verify){
    require(n%256==0,"incomplete HBM row");
    stripe_rows(CHUNK/8,stripes,tx,n/256);
    for(unsigned bank=0;bank<2;bank++)
        for(unsigned lane=0;lane<8;lane++)
            burst(stripes[lane],n/8,HBM_BASE+stripe_offset(channel,bank,lane,offset/256),verify);
}

#endif

// Identical bank copies cannot reveal a missing high address bit. Write
// all markers before any read, then overwrite them with the real payload.
static void check_windows(void){
    for(int verify=0;verify<=1;verify++){
        for(unsigned p=0;p<32;p++){
            memset(tx,0xa0+p,64);
            burst(tx,64,HBM_BASE+((uint64_t)p<<29),verify);
        }
    }
    puts("HBM DMA window check passed");
}

static void check_ports(void){
    require(reg32(36)==0xffffffffu,"inactive HBM port");
    uint64_t total=0;
    int matched=1;
    for(unsigned p=0;p<32;p++){
        uint32_t count=reg32(64+4*p);
        require(count!=0,"empty HBM port counter");
        printf("HBM port %u delivered %u beats\n",p,count);
        // Golden counts for the pinned two-decision fixture.
#ifdef R1_DIRECT32
        matched &= count==expected_beats[p];
#else
        matched &= count==((0xf0f00f0fu & (1u<<p)) ? 5288326u : 5275872u);
#endif
        total+=count;
    }
    require(total==169027168,"HBM port beat total");
    require(matched,"HBM port beat distribution");
}
#endif

enum input { CHANNEL0, CHANNEL1, CONSTANTS };
static void transfer(const char *name,enum input input,uint64_t bytes,int verify){
    FILE *file=fopen(name,"rb");
    struct stat st;
    require(file && !fstat(fileno(file),&st) && (uint64_t)st.st_size==bytes,"file size");
#ifdef R1_DIRECT32
    if(input!=CONSTANTS){
        struct direct_input stream={file,verify};
        require(direct_channel(input,direct_group,&stream)==bytes,"direct channel size");
        require(!fclose(file),"file close");
        return;
    }
#endif
    for(uint64_t i=0;i<bytes;i+=CHUNK){
        size_t n=bytes-i>CHUNK?CHUNK:bytes-i;
        require(fread(tx,1,n,file)==n,"file read");
#if defined(R1_HBM32) && !defined(R1_DIRECT32)
        if(input!=CONSTANTS){
            striped_chunk(input,i,n,verify);
            continue;
        }
#endif
        uint64_t base=input==CONSTANTS ? 1ull<<34 : HBM_BASE+((uint64_t)input<<31);
        burst(tx,n,base+i,verify);
    }
    require(!fclose(file),"file close");
}

static int run(char **files,uint64_t channel_bytes,uint64_t constant_bytes){
    require(!fpga_mgmt_init(),"SDK initialization");
    atexit(release);
    require(!fpga_pci_attach(0,0,0,0,&bar),"OCL attach");
    require(reg32(28)==0x52313634,"wrong image");
#ifdef R1_DIRECT32
    require(reg32(32)==0x44333231,"wrong DIRECT32 image");
#elif defined(R1_HBM32)
    require(reg32(32)==0x48424d32,"wrong HBM32 image");
#else
    require(reg32(32)==0,"legacy host requires a legacy image");
#endif
    require(!aws_clkgen_deassert_resets(0),"clock reset release");
    for(int i=0;i<5000 && reg32(0)<3;i++) usleep(1000);
    require(reg32(0)==3,"not ready or already launched");
    h2c=fpga_dma_open_queue(FPGA_DMA_XDMA,0,0,false);
    c2h=fpga_dma_open_queue(FPGA_DMA_XDMA,0,0,true);
    require(h2c>=0 && c2h>=0,"XDMA queue");
#ifdef R1_HBM32
    check_windows();
#endif
    uint64_t stage=stamp(),uploaded=0;
    // Separate passes detect aliasing between memory windows.
    for(int verify=0;verify<=1;verify++){
        transfer(files[0],CHANNEL0,channel_bytes,verify);
        transfer(files[1],CHANNEL1,channel_bytes,verify);
        transfer(files[2],CONSTANTS,constant_bytes,verify);
        if(!verify) uploaded=stamp();
    }
    uint64_t verified=stamp();
    require(reg32(0)==3,"not ready after staging");
    uint64_t begin=stamp();
    require(!fpga_pci_poke(bar,0x500,1),"launch");
    unsigned denied=0;
    for(;;){
        unsigned status=reg32(0);
        denied |= status & 0x80;
        require(!(status & 0x50),"core or AXI fault");
        require(!denied || (status & 4),"denied before launch");
        if(status&8){
            uint64_t end=stamp();
            require((status&~0x80u)==47 && reg32(4)==692 && reg32(8)==151649,"self-test");
            require(reg32(20)==169027168 && !reg32(24),"weight traffic");
#ifdef R1_HBM32
            check_ports();
#endif
            unsigned long long cycles=((uint64_t)reg32(16)<<32)|reg32(12);
            require(cycles>0,"empty timing counter");
            printf("R1 status 0x%x tokens 692 151649 weight_beats 169027168 cycles %llu\n",status,cycles);
            printf("upload_ms %.6f verify_ms %.6f launch_to_done_ms %.6f\n",
                (uploaded-stage)/1e6,(verified-uploaded)/1e6,(end-begin)/1e6);
            fflush(stdout);
            require(!denied,"command denied during completed run");
            puts("R1 PASS");
            return 0;
        }
        require(stamp()-begin<180000000000ull,"timeout");
        usleep(1000);
    }
}

int main(int argc,char **argv){
    require(argc==5 && !strcmp(argv[1],"--run-slot-0"),"expected --run-slot-0 channel0 channel1 constants");
    return run(argv+2,1352217344,8589941672ull);
}
