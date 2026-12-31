#define CHECKS
#include "abstraction.cpp"

int main() {
    // Two entries reuse one routine. Calling it binds a value at register 1's address.
    Genome g{{0, 1, 2, 3}, {
        {Call, 0, 0, 4, 5}, {Call, 0, 0, 4, 5}, {Read, 0, 1, 4, 0},
        {Link, 2, 3, 4, 0}, {Stop, 0, 0, 4, 4}, {Write, 1, 6, 6, 0},
        {Return, 0, 0, 4, 0}, {Literal, 0, 7, 4, 0}
    }};
    Machine m(g, Normal);
    m.r[1] = 12;
    m.event(0, 91);
    m.r[1] = 17;
    m.event(1, 86);
    assert(m.calls == 2 && m.cells.size() == 2);
    assert(m.event(2, 0) == 86);
    m.r[1] = 12;
    assert(m.event(2, 0) == 91);
    m.r[2] = 2;
    m.r[3] = 7;
    m.event(3, 0);
    assert(m.edits == 1 && m.event(2, 0) == 7);
    Machine child(g, Normal);
    assert(child.cells.empty() && child.links.empty() && child.event(2, 0) == 0);
    for (Arm arm : {NoCall, NoHeap, Static}) {
        Machine mutant(g, arm);
        mutant.event(0, 5);
        mutant.event(3, 0);
        if (arm == Static) assert(mutant.links.empty());
        else assert(mutant.cells.empty());
    }
    Genome loop{{0, 0, 0, 0}, {{Call, 0, 0, 0, 0}}};
    Machine recursive(loop, Normal);
    recursive.event(0, 0);
    assert(recursive.calls == fuel);
    for (int mode = 0; mode < 5; ++mode) {
        Evolution e{mt19937(26), mode};
        Genome p = e.founder();
        for (int i = 0; i < 1000; ++i) {
            auto original = p.nodes;
            auto next = e.mutate(p, mode == 1);
            assert(p.nodes == original);
            p = move(next);
            int n = p.nodes.size();
            assert(n > 0 && (mode != 1 || n == 12));
            for (int x : p.entry) assert(0 <= x && x < n);
            for (auto node : p.nodes)
                for (int k : {3, 4}) assert(0 <= node[k] && node[k] < n);
        }
    }
    for (int a = 0; a < Arms; ++a) {
        auto days = world(26, 512, Arm(a));
        for (const auto& day : days) {
            assert(!day.route.empty());
            if (a == Long) assert(day.route.size() == 5);
            assert((a == Novel) == (day.code == 6 || day.code == 9));
            for (int x = 0; x < 4; ++x)
                assert((day.outlet(x, 0, Arm(a)) == day.outlet(x, 1, Arm(a))) ==
                       (a == Clamp && x < 2));
        }
    }
    cout << "Graph contracts passed\n";
}
