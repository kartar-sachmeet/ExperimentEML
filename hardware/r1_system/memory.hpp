#pragma once
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>
#include <cstring>
#include <cstdio>
#include <deque>
#include <vector>
#include <stdexcept>
#include <string>
using U=uint64_t;
inline void check(bool ok,const char* what){if(!ok) throw std::runtime_error(what);}
struct Image {
    size_t size;
    const unsigned char* bytes;
    Image(std::string file){
        int fd=open(file.c_str(),O_RDONLY);
        struct stat st{};
        check(fd>=0 && !fstat(fd,&st),"image");
        size=st.st_size;
        bytes=(const unsigned char*)mmap(nullptr,size,PROT_READ,MAP_PRIVATE,fd,0);
        close(fd); check(bytes!=MAP_FAILED,"mmap");
    }
    const void* get(U a,U n){check(a<=size && n<=size-a,"image bounds");return bytes+a;}
};
struct Burst {U addr; unsigned left,id;};
