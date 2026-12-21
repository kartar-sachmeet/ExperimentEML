// Independent scoreboard for 512-bit lines split into one or two beats.
#include "Vr1_line_queue.h"
#include <cassert>
#include <deque>
#include <random>

struct Beat { unsigned data, id, resp, last; };
int main() {
    Vr1_line_queue q;
    std::deque<Beat> expected;
    std::mt19937 rng(42);
    unsigned full=0, count=0;
    for(unsigned i=0;i<50150;i++){
        q.clk=0;
        q.rst=i==0 || i==25000;
        q.pop=i>50000 || (i>100 && rng()%3);
        q.push=i<=50000 && rng()%2;
        q.pair_line=rng()%2;
        q.last=rng()%2;
        q.tag=rng()%8;
        q.response=rng()%4;
        for(unsigned j=0;j<16;j++) q.data[j]=16*i+j;
        q.eval();
        if(q.rst) expected.clear();
        assert(bool(q.present)==!expected.empty());
        if(q.present){
            auto b=expected.front();
            assert(q.rid==b.id && q.rresp==b.resp && q.rlast==b.last);
            for(unsigned j=0;j<8;j++) assert(q.word[j]==b.data+j);
            if(q.pop){ expected.pop_front(); count++; }
        }
        if(!q.accept && !q.rst) full++;
        if(q.push && q.accept){
            expected.push_back({16*i,q.tag,q.response,unsigned(q.last && !q.pair_line)});
            if(q.pair_line) expected.push_back({16*i+8,q.tag,q.response,q.last});
        }
        q.clk=1; q.eval();
    }
    assert(expected.empty() && full && count>10000);
    printf("PASS %u beats, %u full cycles\n", count, full);
}
