#define MORPH_TEST
#include "morphogenesis.cpp"

int main() {
    using namespace morph;
    DNA dna{};
    dna[0][Divide] = 15;
    dna[0][Contact] = 15;
    dna[0][Daughter] = 1;
    dna[1][Contact] = 15;
    Body b(dna, FullBody);
    b.feed(0);
    assert(b.alive == 18 && b.energy() == 221 && b.cell[1].type == 1);
    assert(!b.formed);
    b.feed(40);
    assert(b.formed == 2 && b.transported == 256);
    b.fired = 2;
    b.sense(0,0);
    assert(b.signals == 1 && b.fired == 0);
    dna[0][Contact] = 0;
    b.feed(0);
    assert(b.pruned == 1 && b.cell[4].links == 0);
    assert(b.energy() == initialEnergy+b.harvested-b.costs);

    // Activity reaches the next neighbor only on the next symbol.
    DNA wire{};
    wire[0][Fire] = 0xf0f0;
    Body w(wire, FullBody);
    w.alive = 7;
    w.fired = 1;
    w.cell[1].links = 1;
    w.cell[2].links = 2;
    w.sense(0,0);
    assert(w.fired == 2);
    w.sense(0,0);
    assert(w.fired == 4);
    w.cell[0].field = 3;
    w.cell[1].field = 2;
    w.sense(0,0);
    assert(w.fired == 3);

    Body empty(wire,FullBody);
    empty.cell[4].energy = 3;
    empty.feed(0);
    int fee;
    assert(empty.deaths == 1 && empty.decide({12,{0}},fee) == -1 && fee == 0);
    empty.feed(40);
    assert(!empty.energy());

    for (int mode=0;mode<Designs;++mode) {
        Run r(201003,mode);
        for (int t=0;t<5;++t) {
            auto original = r.pop;
            for (auto& a : seasonRun(r,t,mode)) {
                assert(a.energy() == initialEnergy + a.harvested - a.costs);
                for (auto& c : a.cell) {
                    assert(!(c.links & ~a.alive) && c.energy >= 0);
                }
            }
            assert(original == r.pop);
            advance(r);
        }
    }
}
