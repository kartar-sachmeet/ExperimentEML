#ifndef R1_DIRECT32_H
#define R1_DIRECT32_H

#include <stdint.h>

// Source order of the stage.py pinned channels. A partial wave ends at
// the last real group, with no padding before the next matrix.
typedef void (*direct_emit)(void *ctx, unsigned port, uint64_t local, unsigned bytes);

static inline uint64_t direct_channel(unsigned channel, direct_emit emit, void *ctx){
    static const unsigned layer_rows[] = {1536,256,256,1536,8960,8960,1536};
    uint64_t offset=0;
    for(unsigned matrix=0;matrix<=28*7;matrix++){
        unsigned rows=matrix==28*7 ? 151936 : layer_rows[matrix%7];
        unsigned bytes=matrix%7==6 ? 250944 : 43072; // down projection has depth 8960
        for(unsigned first=0;first<rows;first+=512){
            uint64_t local=offset>>3;
            for(unsigned g=0;g<16 && first+32*g<rows;g++){
                emit(ctx,2*g+channel,local,bytes);
                offset+=bytes;
            }
        }
    }
    return offset;
}
#endif
