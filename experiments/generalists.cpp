// V28 shares the v26 VM and the v27 genetic operators and lineage format.
#define ISLAND_TEST
#include "evolvability.cpp"

namespace tides {
using namespace islands;
enum Design { Complete, Residents, Stable, Private, Refill, Forget, Reference, Count };
constexpr int daysPerLife = 32, season = 8, testDays = 64;
using Patch = array<int, 8>;
using Stocks = array<Patch, 4>;

struct Census {
    array<int, N> energy{};
    int migrations = 0, disasters = 0, consumed = 0, pulses = 0, scarce = 0, secondary = 0;
};

// A bank has a separate resource pool for each terminal symbol and side.
// Harvest is simultaneous. Integer leftovers stay in the patch.
int ration(int& stock, int demand, bool privateFood, bool refill) {
    if (!demand) return 0;
    int share = min(40, stock/(privateFood ? 1 : demand));
    if (!refill && !privateFood) stock -= share*demand;
    return share;
}

int choose(Machine& m, const Day& d, int& bill, bool silent = false) {
    int a = m.event(0, 0)%9;
    if (silent) a = 0;
    bill = a != 0;
    int result = a ? d.outlet((a-1)%4, (a-1)/4, Normal) : 2;
    m.r[8] = a;
    m.r[9] = result;
    m.event(1, result);
    for (int x : d.route) m.event(2, x);
    return m.event(3, 0)&1;
}

int destination(const Day& d) {
    int target = 0;
    for (int x : d.route) target = d.outlet(x, target, Normal);
    return target;
}

// Random streams for weather and routes do not depend on population actions.
template<class Decide, class Feed>
Census ecology(int seed, int design, int tick, Decide decide, Feed feed) {
    Census c;
    mt19937 weather(uint32_t(seed)+uint32_t(tick)*7919u);
    auto routes = world(int(weather()%2000000000)+1, daysPerLife, Normal);
    Stocks stock, gardens{};
    for (auto& bank : stock) bank.fill(160);
    array<int, 4> mapping{0, 1, 2, 3};
    int offset = 0;
    for (int day = 0; day < daysPerLife; ++day) {
        if (day%season == 0) {
            offset = int(weather()%width);
            for (int k = 0; k < 4; ++k) {
                int shift = weather()%4;
                if (day && design != Stable && design != Reference)
                    mapping[k] = (k+shift)%4;
            }
        }
        array<int, 4> location{};
        for (int k = 0; k < 4; ++k) {
            auto& bank = stock[k];
            bool crash = weather()%32 == 0;
            if (crash && design != Stable && design != Reference) {
                bank.fill(0);
                gardens[k].fill(0);
                mapping[k] ^= 1;
                ++c.disasters;
            }
            for (int j = 0; j < 8; ++j) {
                int rain = 1+weather()%3;
                int growth = ((day/season+k)%2 ? 8 : 32)*rain;
                if (design == Stable) growth = 40;
                bank[j] = min(640, bank[j]+growth);
            }
            location[k] = codes[mapping[k]];
        }
        array<int, N> site{}, patch{}, hit{}, bill{};
        Stocks demand{}, visitors{};
        for (int i = 0; i < N; ++i) {
            int home = i/width;
            bool travel = design != Residents && design != Reference &&
                          (i%width+offset)%width < width/2;
            site[i] = (home+(travel ? day/season : 0))%4;
            c.migrations += site[i] != home;
            Day& d = routes[day];
            d.code = location[site[i]];
            int choice = decide(i, d, bill[i]);
            // A body with no surviving cells abstains from foraging.
            if (choice == -1) { patch[i] = -1; continue; }
            hit[i] = choice == destination(d);
            patch[i] = 2*d.route.back()+choice;
            demand[site[i]][patch[i]] += hit[i];
            visitors[site[i]][patch[i]] += !hit[i];
        }
        Stocks shares{}, bonus{}, seedsNext{};
        for (int k = 0; k < 4; ++k) for (int j = 0; j < 8; ++j) {
            int hungry = demand[k][j];
            int value = design == Reference ? 40 :
                ration(stock[k][j], hungry, design == Private, design == Refill);
            shares[k][j] = value;
            if (value < 40) c.scarce += hungry;
            bonus[k][j] = ration(gardens[k][j], visitors[k][j], false, false);
            // Successful foraging disperses seeds. A new patch on the opposite
            // bank can support later visitors even when the main route misses.
            if (design != Reference && design != Private && design != Refill)
                seedsNext[k][j ^ 1] = value*hungry/3;
        }
        for (int i = 0; i < N; ++i) {
            if (patch[i] < 0) continue;
            int meal = hit[i] ? shares[site[i]][patch[i]] : bonus[site[i]][patch[i]];
            if (!hit[i]) c.secondary += meal;
            c.energy[i] += meal-bill[i];
            c.consumed += meal;
            c.pulses += bill[i];
            // Last meal is visible to the next pulse decision, never the current one.
            if (design != Reference) feed(i, meal);
        }
        for (int k = 0; k < 4; ++k) for (int j = 0; j < 8; ++j)
            gardens[k][j] = min(640, gardens[k][j]*15/16+seedsNext[k][j]);
    }
    return c;
}

Census life(const State& s, int design, int tick) {
    vector<Machine> minds;
    for (auto& agent : s.pop) minds.emplace_back(agent.g, Normal);
    return ecology(s.seed, design, tick, [&](int i, const Day& d, int& bill) {
        auto& m = minds[i];
        if (design == Forget) {
            m.r.fill(0);
            m.links.clear();
            m.cells.clear();
        }
        return choose(m, d, bill);
    }, [&](int i, int meal) { minds[i].r[10] = meal; });
}

void grow(State& s, int design) {
    Census c = life(s, design, int(s.history.size()));
    advance(s, false, 0, c.energy.data());
}

// All mappings share the same route sequence. Restart the mind for each
// mapping. A true meal is observed only after each final action.
int garden(const Genome& g, const vector<Day>& routes, int code, bool silent, bool reset) {
    Machine m(g, Normal);
    int score = 0;
    for (auto d : routes) {
        if (reset) {
            m.r.fill(0);
            m.cells.clear();
            m.links.clear();
        }
        d.code = code;
        int bill;
        int pick = choose(m, d, bill, silent);
        int meal = 40*(pick == destination(d));
        m.r[10] = meal;
        score += meal-bill;
    }
    return score;
}

auto trials(int seed) {
    // All single links appear equally often. Rerandomize their order twice.
    array<vector<Day>, 2> panels;
    for (int p = 0; p < 2; ++p) {
        mt19937 rng(seed+300000+p*10000);
        for (int t = 0; t < testDays; ++t) panels[p].push_back({0,{t%4}});
        for (int i = testDays-1; i > 0; --i) swap(panels[p][i], panels[p][rng()%(i+1)]);
    }
    return panels;
}

void assess(const State& s, int design) {
    auto panels = trials(s.seed);
    array<int, 6> totals{};
    int worst = 0, general = 0, silent = 0, reset = 0, native = 0;
    cout << "{\"seed\":" << s.seed << ",\"design\":" << design << ",\"generation\":"
         << s.history.size() << ",\"individuals\":[";
    for (int i = 0; i < N; ++i) {
        const auto& g = s.pop[i].g;
        array<int, 12> scores{};
        for (int p = 0; p < 2; ++p) for (int k = 0; k < 6; ++k) {
            int value = garden(g, panels[p], codes[k], false, false);
            scores[p*6+k] = value;
            totals[k] += value;
            if (k == i/width) native += value;
            if (k >= 4) {
                silent += garden(g, panels[p], codes[k], true, false);
                reset += garden(g, panels[p], codes[k], false, true);
            }
        }
        int lo = *min_element(scores.begin(), scores.end());
        worst += lo;
        general += lo > 20*testDays;
        if (i) cout << ',';
        emit(scores);
    }
    auto c = life(s, Complete, 2000000);
    cout << "],\"totals\":"; emit(totals);
    cout << ",\"native\":" << native << ",\"worst\":" << worst << ",\"general\":" << general
         << ",\"silent\":" << silent << ",\"reset\":" << reset << ",\"ecosystem\":";
    emit(array<int,6>{c.consumed,c.pulses,c.migrations,c.disasters,c.scarce,c.secondary});
    cout << "}" << endl;
}
// Both designs occupy each lane once per time point. The same environmental
// stream is replayed with positions exchanged, including migration offsets.
void contest(const State& a, const State& b) {
    array<int, 2> totals{};
    for (int block = 0; block < 8; ++block) {
        for (int swap = 0; swap < 2; ++swap) {
            State mixed{a.seed, Full, {}, {}};
            for (int i = 0; i < N; ++i)
                mixed.pop.push_back(((i+swap)%2 ? b : a).pop[i]);
            auto c = life(mixed, Complete, 3000000+block);
            for (int i = 0; i < N; ++i) totals[(i+swap)%2] += c.energy[i];
        }
    }
    cout << a.seed << ',' << a.history.size() << ',' << totals[0] << ',' << totals[1] << endl;
}

void race(int shard) {
    for (int base : {181000, 182000}) for (int i = shard; i < 24; i += 4) {
        State a = initial(base+i, Full), b = a;
        for (int t = 1; t <= 1000; ++t) {
            grow(a, Complete);
            grow(b, Reference);
            if (t == 120 || t == 1000) contest(a, b);
        }
    }
}
} // namespace tides

#ifndef TIDES_TEST
int main(int argc, char** argv) try {
    using namespace tides;
    require(argc >= 3);
    int design = number(argv[2], 0, Count-1);
    string cmd(argv[1]);
    if (cmd == "race" && argc == 3) {
        require(design < 4);
        race(design);
    } else if (cmd == "batch" && argc == 4) {
        int shard = number(argv[3], 0, 3);
        for (int base : {181000, 182000}) for (int i = shard; i < 24; i += 4) {
            State s = initial(base+i, Full);
            for (int t = 1; t <= 1000; ++t) {
                grow(s, design);
                if (t == 120 || t == 1000) assess(s, design);
                if (design != Complete && design != Reference && t == 120) break;
            }
        }
    } else if (cmd == "run" && argc == 6) {
        int seed = number(argv[3], 1, 1000000), stop = number(argv[4], 0, 100000000);
        string file(argv[5]), format = "TIDES28-"+to_string(design);
        State s = filesystem::exists(file) ? loadState(file, format) : initial(seed, Full);
        require(s.seed == seed && s.mode == Full && int(s.history.size()) <= stop);
        while (int(s.history.size()) < stop) {
            grow(s, design);
            if (s.history.size()%100 == 0) save(s, file, format);
        }
        save(s, file, format);
        assess(s, design);
    } else throw runtime_error("expected race SHARD, batch DESIGN SHARD or run DESIGN SEED STOP FILE");
    return 0;
} catch (const exception& e) {
    cerr << e.what() << '\n';
    return 1;
}
#endif
