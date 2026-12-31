#define TIDES_TEST
#include "generalists.cpp"

int main() {
    using namespace tides;
    int stock = 91;
    assert(ration(stock, 0, false, false) == 0 && stock == 91);
    assert(ration(stock, 4, false, false) == 22 && stock == 3);
    stock = 80;
    assert(ration(stock, 8, true, false) == 40 && stock == 80);
    assert(ration(stock, 8, false, true) == 10 && stock == 80);
    for (int seed : {181000, 182000}) {
        auto s = initial(seed, Full);
        for (auto& panel : trials(seed)) {
            array<int, 4> count{};
            for (auto& day : panel) {
                ++count[day.route[0]];
                cout << day.route[0];
            }
            cout << '\n';
            for (int n : count) assert(n == 16);
        }
        for (int design = 0; design < Count; ++design) {
            auto c = life(s, design, 7);
            assert(c.energy == life(s, design, 7).energy);
            int net = 0;
            for (auto x : c.energy) {
                assert(x >= -32 && x <= 1280);
                net += x;
            }
            assert(net == c.consumed-c.pulses);
            assert(c.migrations == ((design == Residents || design == Reference) ? 0 : 768));
            if (design == Stable || design == Reference) assert(c.disasters == 0);
            if (design == Private || design == Refill || design == Reference) assert(!c.secondary);
            if (design == Complete) assert(c.secondary > 0 && c.scarce > 0);
        }
    }
}
