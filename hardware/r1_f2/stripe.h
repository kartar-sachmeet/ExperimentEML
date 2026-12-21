#ifndef R1_STRIPE_H
#define R1_STRIPE_H

#include <stdint.h>
#include <string.h>

// A row of eight consecutive 32-byte words contributes one word per port.
// Source chunks start on row boundaries and contain only whole rows.
static inline void stripe_rows(size_t stride,unsigned char ports[8][stride],const unsigned char *src,size_t rows){
    for(size_t row=0;row<rows;row++)
        for(unsigned lane=0;lane<8;lane++)
            memcpy(ports[lane]+32*row,src+32*(8*row+lane),32);
}

static inline uint64_t stripe_offset(unsigned channel,unsigned bank,unsigned lane,uint64_t row){
    uint64_t port=8*(channel+2*bank)+lane;
    return (port<<29)+32*row;
}

#endif
