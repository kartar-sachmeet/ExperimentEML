// Offline host test. Simulate the device windows in anonymous memory.
#include <fpga_mgmt.h>
#include <fpga_dma.h>
#include <fpga_clkgen.h>
#include <assert.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

#ifdef R1_HBM32
enum { DDR=32 };
static uint64_t base[DDR+1],size[DDR+1];
#else
enum { DDR=2 };
static const uint64_t base[]={1ull<<36,(1ull<<36)+(1ull<<31),1ull<<34};
static const uint64_t size[]={1352217344,1352217344,8589941696ull};
#endif
static uint8_t *memory[DDR+1];
static uint64_t written[DDR+1],checked[DDR+1];
static int launched;

#ifdef R1_DIRECT32
// Independent totals from the pinned manifest, two decisions per run.
static uint32_t direct_count(unsigned p){
    return p<16 ? 5433524 : p<24 ? 5132020 : 5129328;
}
static uint64_t write_end[32],read_end[32];
static void compare_ports(const char *folder){
    static uint8_t block[1<<20];
    for(unsigned p=0;p<32;p++){
        char name[4096];
        int n=snprintf(name,sizeof name,"%s/port%02u.bin",folder,p);
        assert(n>0 && (size_t)n<sizeof name);
        FILE *file=fopen(name,"rb");
        assert(file);
        for(size_t off=0;off<size[p];){
            size_t len=size[p]-off;
            if(len>sizeof block)len=sizeof block;
            assert(fread(block,1,len,file)==len);
            assert(!memcmp(block,memory[p]+off,len));
            off+=len;
        }
        assert(fgetc(file)==EOF && feof(file));
        fclose(file);
    }
    puts("DIRECT32 all 32 port images match bytewise");
}
#endif

static uint64_t payload(int i){
#ifdef R1_DIRECT32
    if(i<DDR)return (uint64_t)direct_count(i)*16;
#endif
    return size[i];
}

int fpga_mgmt_init(void){
#ifdef R1_HBM32
    for(unsigned p=0;p<32;p++){
        base[p]=(1ull<<36)+((uint64_t)p<<29);
#ifdef R1_DIRECT32
        size[p]=169027168;
#else
        size[p]=169027200; // 1/8 of one file, rounded to 64 bytes
#endif
    }
    base[DDR]=1ull<<34;size[DDR]=8589941696ull;
#endif
    return 0;
}
int aws_clkgen_deassert_resets(int slot){assert(!slot);return 0;}
int fpga_pci_attach(int slot,int pf,int bar,uint32_t flags,pci_bar_handle_t *handle){
    assert(!slot && !pf && !bar && !flags);
    *handle=10; return 0;
}
int fpga_pci_detach(pci_bar_handle_t handle){assert(handle==10);return 0;}
int fpga_dma_open_queue(enum fpga_dma_driver driver,int slot,int channel,bool read_queue){
    assert(driver==FPGA_DMA_XDMA && !slot && !channel);
    return open("/dev/null",read_queue?O_RDONLY:O_WRONLY);
}

static int window(size_t address,size_t bytes){
    assert(address%64==0 && bytes%64==0 && bytes);
    for(int i=0;i<=DDR;i++)if(address>=base[i] && address+bytes<=base[i]+size[i])return i;
    abort();
}

int fpga_dma_burst_write(int fd,uint8_t *buf,size_t bytes,size_t address){
    int i=window(address,bytes);
    assert(fd>=0);
    if(!memory[i]){
        memory[i]=mmap(NULL,size[i],PROT_READ|PROT_WRITE,MAP_ANONYMOUS|MAP_PRIVATE,-1,0);
        assert(memory[i]!=MAP_FAILED);
    }
#ifdef R1_HBM32
    if(i<DDR && !written[i] && bytes==64){
        assert(address==base[i]);
        memcpy(memory[i],buf,64);
        return 0;
    }
    if(i<DDR && !written[i]) memset(memory[i],0,64);
#endif
    size_t offset=address-base[i];
#ifdef R1_DIRECT32
    if(i<DDR){
        assert(offset>=write_end[i] && (bytes==43072 || bytes==250944));
        write_end[i]=offset+bytes;
    }else
#endif
    assert(offset==written[i]);
    // Keep zero-filled sparse blocks unallocated.
    if(buf[0] || memcmp(buf,buf+1,bytes-1))memcpy(memory[i]+offset,buf,bytes);
    written[i]+=bytes;
    if(i==DDR && written[i]==size[i]) for(int j=1;j<=24;j++)assert(!buf[bytes-j]);
    return 0;
}
int fpga_dma_burst_read(int fd,uint8_t *buf,size_t bytes,size_t address){
    int i=window(address,bytes);
#ifdef R1_HBM32
    if(i<DDR && !written[i] && bytes==64){
        assert(fd>=0 && address==base[i]);
        memcpy(buf,memory[getenv("R1_ALIAS") ? i&15 : i],64);
        return 0;
    }
#endif
    for(int j=0;j<=DDR;j++)assert(written[j]==payload(j));
    assert(fd>=0);
    size_t offset=address-base[i];
#ifdef R1_DIRECT32
    if(i<DDR){
        assert(offset>=read_end[i] && (bytes==43072 || bytes==250944));
        read_end[i]=offset+bytes;
    }else
#endif
    assert(offset==checked[i]);
    memcpy(buf,memory[i]+offset,bytes);
    checked[i]+=bytes;
    if(getenv("R1_CORRUPT"))buf[0]^=1;
    return 0;
}
int fpga_pci_peek(pci_bar_handle_t handle,uint64_t address,uint32_t *out){
    assert(handle==10);
#ifdef R1_HBM32
    // Use the pinned replay counts.
    if(address==0x520){
#ifdef R1_DIRECT32
        *out=getenv("R1_OTHER_LAYOUT") ? 0x48424d32 : 0x44333231;
#else
        *out=getenv("R1_OTHER_LAYOUT") ? 0x44333231 : 0x48424d32;
#endif
        return 0;
    }
    if(address==0x524){assert(launched);*out=UINT32_MAX;return 0;}
    if(address>=0x540 && address<0x5c0){
        assert(launched && address%4==0);
        unsigned p=(address-0x540)/4;
#ifdef R1_DIRECT32
        *out=direct_count(p);
        if(getenv("R1_SHIFT"))*out+=(p==0)-(p==1);
#else
        *out=((p<16)==(p%8<4)) ? 5288326 : 5275872;
#endif
        return 0;
    }
#endif
    switch(address){
#ifndef R1_HBM32
        case 0x520:*out=0;break;
#endif
        case 0x51c:*out=getenv("R1_WRONG")?0:0x52313634;break;
        case 0x500:*out=launched?47:3;break;
        case 0x504:*out=692;break;
        case 0x508:*out=151649;break;
        case 0x50c:*out=123;break; // synthetic cycle count
        case 0x510:case 0x518:*out=0;break;
        case 0x514:*out=169027168;break;
        default:abort();
    }
    return 0;
}
int fpga_pci_poke(pci_bar_handle_t handle,uint64_t address,uint32_t value){
    assert(handle==10 && address==0x500 && value==1 && !launched);
    for(int i=0;i<=DDR;i++)assert(checked[i]==payload(i));
#ifdef R1_DIRECT32
    if(getenv("R1_DIRECT_REFERENCE"))compare_ports(getenv("R1_DIRECT_REFERENCE"));
#endif
    launched=1;return 0;
}
