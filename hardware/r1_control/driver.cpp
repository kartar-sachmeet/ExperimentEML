#include "Vr1_control.h"
#include <cstdint>
#include <memory>

static std::unique_ptr<Vr1_control> c;
extern "C" void release_control() { c.reset(); }
static uint64_t cycles, stalls;
static unsigned period;
static void tick() {
    c->clk = 0; c->eval();
    c->clk = 1; c->eval();
    ++cycles;
}
extern "C" void begin_run(unsigned prompt, unsigned decisions, unsigned delay) {
    if (!c) c.reset(new Vr1_control);
    period = delay;
    cycles = stalls = 0;
    c->ready = c->start = c->exec_error = 0;
    c->rst = 1; tick();
    c->rst = 0; c->start = 1;
    c->prompt = prompt; c->decisions = decisions;
    tick(); c->start = 0;
}
extern "C" int command(uint64_t *out) {
    out[0]=c->layer; out[1]=c->step; out[2]=c->length; out[3]=c->batch_count;
    out[4]=c->head; out[5]=c->pos; out[6]=c->token; out[7]=cycles; out[8]=stalls;
    if (c->fault) return -1;
    return c->done ? 0 : c->op;
}
// Bulk calls only amortize the simulator boundary. Check every word address.
extern "C" int ack(uint64_t *words, unsigned count, int fail) {
    unsigned op=c->op;
    if (!c->valid || !count || (count>1 && !words)) return 1;
    for (unsigned i=0; i<count; ++i) {
        if (!c->valid || c->op!=op) return 2;
        if (op==8 || op==9) {
            unsigned base=op==8 ? c->length-c->batch_count : 0;
            if (c->pos!=base+i/512 || c->word_index!=i%512) return 3;
        } else if (op==21 && c->word_index!=i) return 4;
        c->data=(words && op!=9) ? words[i] : 0;
        if (period && cycles%period==0) {
            c->ready=0; tick(); ++stalls;
            if (c->op!=op || !c->valid || c->cache_valid) return 5;
        }
        c->exec_error=fail;
        c->ready=1; tick();
        if (c->cache_valid != (op==9 && !fail)) return 6;
        if (c->cache_valid) words[i]=c->cache_data;
    }
    return 0;
}
