// Computational development in the v28 ecology. No transfer score enters selection.
#define TIDES_TEST
#include "generalists.cpp"

namespace growth {
using namespace tides;
enum Design { Develop, Fixed, Single, NoContact, OneType, NoMeal, Free, Flexible, Neutral, Designs };
constexpr int types = 3, loci = 7, scale = 32; // 32 ticks per quarter energy
enum Locus { Signal, Update, Divide, Connect, Switch, Decay, Pulse };
using Gene = array<int, loci>;
using DNA = array<Gene, types>;
using Population = array<DNA, N>;
constexpr Gene limits = {65536, 65536, 16, 16, 16, 8, 9};

struct Cell {
    int type = 0, bit = 0, source = -1, age = 0, last = 0;
    bool touched = false;
};
struct Metrics {
    int births = 0, switches = 0, links = 0, cuts = 0, messages = 0;
    int cells = 0, edges = 0, costs = 0;
    array<int, 8> values() const {
        return {births, switches, links, cuts, messages, cells, edges, costs};
    }
};

int rule(int table, int x) { return (table >> x)&1; }

struct Body {
    const DNA& genes;
    int design;
    array<Cell, 4> cell{};
    int alive = 1, previous = -1, choice = 0;
    Metrics stats;

    Body(const DNA& g, int d) : genes(g), design(d) {
        if (d == Fixed || d == Flexible) alive = 15;
        if (d == Fixed)
            for (int i = 0; i < 4; ++i) cell[i].source = (i+3)%4;
    }

    int choose(const Day& day, int& bill, bool silence = false) {
        int pulse = silence ? 0 : genes[cell[0].type][Pulse];
        bill = pulse != 0;
        int signal = pulse ? day.outlet((pulse-1)%4, (pulse-1)/4, Normal) : 0;
        int input = signal;
        for (int x : day.route) {
            // Unoccupied receptor sites share the founding cell until division.
            if (!(alive & (1<<x)) && design != Single &&
                rule(genes[cell[0].type][Divide], 2*cell[0].bit+input)) {
                alive |= 1<<x;
                cell[x].type = cell[0].type;
                cell[x].bit = cell[0].bit;
                ++stats.births;
            }
            int site = (alive & (1<<x)) ? x : 0;
            auto& c = cell[site];
            const auto& gene = genes[c.type];
            int neighbor = c.source < 0 ? 0 : cell[c.source].bit;
            if (neighbor) {
                ++stats.messages;
                c.age = 0;
            }
            input = rule(gene[Signal], c.bit+2*input+4*neighbor+8*signal);
            c.touched = true;
            c.last = input;
            if (design != Fixed && design != NoContact && previous >= 0 &&
                previous != site && previous != c.source &&
                rule(gene[Connect], 2*cell[previous].last+input)) {
                c.source = previous;
                c.age = 0;
                ++stats.links;
            }
            previous = site;
        }
        return choice = input;
    }

    // One daily update after settlement. No controller sees the current meal
    // before committing. Only stimulated cells change state or type.
    int feed(int meal) {
        int upkeep = 0;
        for (int i = 0; i < 4; ++i) if (alive & (1<<i)) {
            auto& c = cell[i];
            const auto& gene = genes[c.type];
            ++stats.cells;
            upkeep += 2;
            if (c.source >= 0) {
                ++stats.edges;
                ++upkeep;
                if (design != Fixed && ++c.age > 1+gene[Decay]) {
                    c.source = -1;
                    ++stats.cuts;
                }
            }
            if (c.touched) {
                int food = design == NoMeal ? 0 : int(meal > 0);
                c.bit = rule(gene[Update], c.bit+2*c.last+4*choice+8*food);
                if (design != Fixed && design != OneType &&
                    rule(gene[Switch], 2*c.bit+food)) {
                    c.type = (c.type+1)%types;
                    ++stats.switches;
                }
                c.touched = false;
            }
        }
        if (design == Free) upkeep = 0;
        stats.costs += upkeep;
        return upkeep;
    }
};

struct Run {
    int seed, design, generation = 0;
    Population pop{};
    Run(int s, int d) : seed(s), design(d) {
        mt19937 rng(seed);
        for (auto& dna : pop) for (auto& gene : dna)
            for (int k = 0; k < loci; ++k) gene[k] = rng()%limits[k];
    }
};

struct Season {
    array<int, N> scores{};
    array<int, 8> metrics{};
};

Season compete(const Run& r, int tick, int design) {
    vector<Body> bodies;
    bodies.reserve(N);
    for (const auto& dna : r.pop) bodies.emplace_back(dna, design);
    Census c = ecology(r.seed, Complete, tick,
        [&](int i, const Day& d, int& bill) { return bodies[i].choose(d, bill); },
        [&](int i, int food) { bodies[i].feed(food); });
    Season result;
    for (int i = 0; i < N; ++i) {
        const auto& stats = bodies[i].stats;
        result.scores[i] = scale*c.energy[i]-stats.costs;
        auto values = stats.values();
        for (int j = 0; j < 8; ++j) result.metrics[j] += values[j];
    }
    return result;
}

struct Inheritance {
    int primary, donor, segment, gene = -1, locus = -1;
};
using Pedigree = array<Inheritance, N>;

void advance(Run& r, Pedigree* log = nullptr) {
    auto seasonResult = compete(r, r.generation, r.design);
    mt19937 rng(r.seed+uint32_t(r.generation)*1000003u+7000000u);
    Population next;
    for (int i = 0; i < N; ++i) {
        auto local = [&]() { return i/width*width+int(rng()%width); };
        int p = local();
        for (int j = 0; j < 2; ++j) {
            int q = local();
            if (r.design != Neutral && seasonResult.scores[q] > seasonResult.scores[p]) p = q;
        }
        DNA& child = next[i];
        child = r.pop[p];
        int donor = local(), segment = rng()%types;
        bool cross = rng()%4 == 0;
        if (cross) child[segment] = r.pop[donor][segment];
        if (log) (*log)[i] = {p, cross ? donor : -1, cross ? segment : -1};
        if (rng()%10 < 7) {
            int t = rng()%types, k = rng()%loci;
            if (log) {
                (*log)[i].gene = t;
                (*log)[i].locus = k;
            }
            int& value = child[t][k];
            if (k <= Switch) value ^= 1 << (rng()%(k <= Update ? 16 : 4));
            else value = rng()%limits[k];
        }
    }
    r.pop = next;
    ++r.generation;
}

int evaluate(const DNA& dna, int design, const vector<Day>& routes, int code,
             bool silence = false, bool wipe = false) {
    Body b(dna, design);
    int score = 0;
    for (auto d : routes) {
        if (wipe) for (auto& c : b.cell) c.bit = 0;
        d.code = code;
        int bill;
        int pick = b.choose(d, bill, silence);
        int meal = 40*(pick == destination(d));
        score += (meal-bill)*scale-b.feed(meal);
    }
    return score;
}

// Secondary diagnostics for everyone who passes the original v28 screen.
// Use identical orders across all founders, descendants and treatment arms.
struct Challenge {
    array<vector<Day>, 8> orders;
    vector<Day> triples;
    Challenge() {
        mt19937 rng(291720);
        for (auto& panel : orders) {
            for (int i = 0; i < testDays; ++i) panel.push_back({0,{i%4}});
            for (int i = testDays-1; i > 0; --i) swap(panel[i], panel[rng()%(i+1)]);
        }
        for (int i = 0; i < 64; ++i)
            triples.push_back({0,{i/16, i/4%4, i%4}});
        for (int i = 63; i > 0; --i) swap(triples[i], triples[rng()%(i+1)]);
    }
};

array<int, 7> stress(const DNA& dna, int design) {
    static const Challenge test;
    int balanced = 100000, other = 100000, multi = 100000;
    int inverted = 100000, noFood = 100000, early = 0, late = 0;
    for (int code = 0; code < 16; ++code) {
        bool familiarFormat = count_if(codes, codes+6, [code](int x){return x == code;});
        for (const auto& order : test.orders) {
            int value = evaluate(dna, design, order, code);
            if (familiarFormat) balanced = min(balanced, value);
            else other = min(other, value);
        }
        if (!familiarFormat) continue;
        multi = min(multi, evaluate(dna, design, test.triples, code));
        Body b(dna, design), blind(dna, design);
        int score = 0, denied = 0;
        for (int t = 0; t < testDays; ++t) {
            auto d = test.orders[0][t];
            d.code = t < 32 ? code : 15-code;
            int bill;
            int pick = b.choose(d, bill);
            int meal = 40*(pick == destination(d));
            int net = scale*(meal-bill)-b.feed(meal);
            if (t >= 32) score += net;
            if (t >= 32 && t < 40) early += net;
            if (t >= 56) late += net;
            d.code = code;
            pick = blind.choose(d, bill);
            denied += scale*(40*(pick == destination(d))-bill)-blind.feed(0);
        }
        inverted = min(inverted, score);
        noFood = min(noFood, denied);
    }
    return {balanced, other, multi, inverted, noFood, early, late};
}

void assess(const Run& r) {
    auto panels = trials(r.seed);
    int design = r.design == Free ? Develop : r.design;
    auto seasonResult = compete(r, 2000000, design);
    int ecosystem = 0;
    for (int x : seasonResult.scores) ecosystem += x;
    cout << "{\"seed\":" << r.seed << ",\"design\":" << r.design
         << ",\"generation\":" << r.generation << ",\"ecology\":" << ecosystem
         << ",\"metrics\":";
    emit(seasonResult.metrics);
    cout << ",\"agents\":[";
    for (int i = 0; i < N; ++i) {
        auto& dna = r.pop[i];
        if (i) cout << ',';
        cout << '[';
        for (auto gene : dna) { emit(gene); cout << ','; }
        array<int, 12> scores{};
        int silent = 0, wipe = 0;
        for (int p = 0; p < 2; ++p) for (int k = 0; k < 6; ++k) {
            scores[6*p+k] = evaluate(dna, design, panels[p], codes[k]);
            if (k >= 4) {
                silent += evaluate(dna, design, panels[p], codes[k], true);
                wipe += evaluate(dna, design, panels[p], codes[k], false, true);
            }
        }
        emit(scores);
        cout << ',' << silent << ',' << wipe << ',';
        if (*min_element(scores.begin(), scores.end()) > 20*scale*testDays) emit(stress(dna, design));
        else cout << "null";
        cout << ']';
    }
    cout << "],\"orders\":[";
    for (int p = 0; p < 2; ++p) {
        vector<int> order;
        for (const auto& day : panels[p]) order.push_back(day.route.front());
        if (p) cout << ',';
        emit(order);
    }
    cout << "]}" << endl;
}
} // namespace growth
#include "development_cli.hpp"
