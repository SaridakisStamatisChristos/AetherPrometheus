#define DEVELOPMENT_TEST
#include "development.cpp"

int main() {
    using namespace growth;
    DNA dna{};
    for (auto& gene : dna) {
        gene[Divide] = 15;
        gene[Signal] = 65535;
        gene[Update] = 65535;
        gene[Connect] = gene[Switch] = 15;
    }
    const auto inherited = dna;
    Body b(dna, Develop);
    int fee;
    assert(b.alive == 1 && b.choose({12, {1, 2}}, fee) == 1 && !fee);
    assert(b.alive == 7 && b.cell[2].source == 1);
    assert(b.feed(40) == 7);
    assert(b.cell[1].type == 1 && b.cell[2].bit == 1 && !b.cell[0].bit);
    b.choose({12, {2}}, fee);
    assert(b.stats.messages == 1);
    b.feed(0);
    b.choose({12, {0}}, fee);
    b.feed(0);
    assert(b.stats.cuts == 1 && b.cell[2].source == -1);
    Body newborn(dna, Develop);
    assert(dna == inherited && newborn.alive == 1 && !newborn.cell[2].bit);
    for (int d = 0; d < Designs; ++d) {
        Body test(dna, d);
        test.choose({12, {0, 1, 2, 3}}, fee);
        int cost = test.feed(40);
        assert(cost == (d == Free ? 0 : 2*test.stats.cells+test.stats.edges));
        if (d == Single) assert(test.alive == 1);
        if (d == NoContact) assert(!test.stats.edges);
        if (d == Fixed || d == OneType) assert(!test.stats.switches);
        if (d == Fixed || d == Flexible) assert(!test.stats.births);
    }
    // A meal affects the next decision only. A no-feedback clone stays low.
    DNA feedback{};
    feedback[0][Update] = 0xff00;
    feedback[0][Signal] = 0xaaaa;
    Body a(feedback, Develop), control(feedback, NoMeal);
    Day day{12, {0}};
    assert(a.choose(day, fee) == control.choose(day, fee));
    a.feed(40);
    control.feed(40);
    assert(a.choose(day, fee) == 1 && control.choose(day, fee) == 0);
    cout << "Development contracts passed\n";
}
