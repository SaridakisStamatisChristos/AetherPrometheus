// Spatial graph development on a 3x3 lattice. All updates read the previous
// neighborhood before committing. The genome never contains site identifiers.
#define TIDES_TEST
#include "generalists.cpp"

namespace morph {
using namespace tides;
enum Design { FullBody, Solitary, NoField, NoEdges, NoFlow, Uniform, NoSensing,
              NoRemodel, Neutral, Designs, SilentLinks };
enum Field { Receptor, Fire, Memory, Divide, Change, Death, Contact, Direction,
             Daughter, Motor, Probe, Fields };
constexpr int kinds = 4, initialEnergy = 256, unit = 128;
using Gene = array<int, Fields>;
using DNA = array<Gene, kinds>;
constexpr Gene limits{16, 65536, 65536, 16, 16, 256, 16, 4, 4, 2, 9};
constexpr int center = 4, sites = 9;
constexpr int neighbor[sites][4] = {
    {-1,1,3,-1}, {-1,2,4,0}, {-1,-1,5,1},
    {0,4,6,-1}, {1,5,7,3}, {2,-1,8,4},
    {3,7,-1,-1}, {4,8,-1,6}, {5,-1,-1,7}
};
int bit(int mask, int index) { return (mask >> index)&1; }
int low(int mask) { return __builtin_ctz(unsigned(mask)); }
int countBits(int mask) { return __builtin_popcount(unsigned(mask)); }
struct Cell {
    int type = 0, energy = 0, memory = 0, field = 0, links = 0;
};
struct Body {
    const DNA& dna;
    int mode;
    array<Cell, sites> cell{};
    bool muted = false;
    int alive = 1<<center, fired = 0, choice = 0, inlet = center;
    int births = 0, deaths = 0, formed = 0, pruned = 0, switched = 0;
    int transported = 0, costs = 0, harvested = 0, signals = 0;

    Body(const DNA& genome, int design) : dna(genome), mode(design) {
        cell[center].energy = initialEnergy;
    }

    int energy() const {
        int total = 0;
        for (int mask = alive; mask; mask &= mask-1) total += cell[low(mask)].energy;
        return total;
    }

    // One hop per symbol. The extracellular field is distinct from activity
    // transmitted through directed, contact-dependent connections.
    void sense(int symbol, int pulse) {
        int next = 0;
        array<int, sites> field{};
        for (int mask = alive; mask; mask &= mask-1) {
            int i = low(mask);
            const auto& c = cell[i];
            const auto& g = dna[c.type];
            int concentration = 2*c.field;
            bool exposed = false;
            for (int j : neighbor[i]) {
                if (j < 0 || !bit(alive, j)) exposed = true;
                else concentration += cell[j].field;
            }
            int stimulus = exposed && mode != NoSensing && bit(g[Receptor], symbol);
            int synaptic = !muted && mode != SilentLinks && (fired & c.links) != 0;
            signals += synaptic;
            int local = synaptic || concentration >= 6;
            int index = stimulus + 2*c.memory + 4*local + 8*(bit(fired,i)^pulse);
            int spike = bit(g[Fire], index);
            next |= spike<<i;
            if (mode != NoField) field[i] = (concentration+12*spike)/8;
        }
        for (int mask = alive; mask; mask &= mask-1) cell[low(mask)].field = field[low(mask)];
        fired = next;
    }

    int decide(const Day& d, int& bill) {
        bill = 0;
        if (!alive) return -1;
        // The most energetic live cell initiates the optional pulse.
        int leader = low(alive);
        for (int mask = alive; mask; mask &= mask-1) {
            int i = low(mask);
            if (cell[i].energy > cell[leader].energy) leader = i;
        }
        int a = dna[cell[leader].type][Probe];
        if (cell[leader].energy <= 32 || mode == NoSensing) a = 0;
        if (a) {
            bill = 1;
            cell[leader].energy -= 32;
            costs += 32;
        }
        int pulse = a ? d.outlet((a-1)%4,(a-1)/4,Normal) : 0;
        return vote(d,pulse);
    }

    int vote(const Day& d, int pulse) {
        for (int x : d.route) sense(x, pulse);
        int votes = 0;
        for (int mask = alive; mask; mask &= mask-1) {
            int i = low(mask);
            votes += (bit(fired,i)^dna[cell[i].type][Motor]) ? 1 : -1;
        }
        choice = votes > 0;
        inlet = low(alive);
        for (int mask = alive; mask; mask &= mask-1) {
            int i = low(mask);
            if (choice ? i%3 > inlet%3 : i%3 < inlet%3) inlet = i;
        }
        return choice;
    }

    void transfer() {
        if (mode == NoFlow) return;
        array<int, sites> delta{};
        for (int mask = alive; mask; mask &= mask-1) {
            int i = low(mask);
            for (int j : neighbor[i]) if (j > i && bit(alive,j)) {
                int flow = (cell[i].energy-cell[j].energy)/5;
                delta[i] -= flow;
                delta[j] += flow;
                transported += abs(flow);
            }
        }
        for (int mask = alive; mask; mask &= mask-1) cell[low(mask)].energy += delta[low(mask)];
    }

    void feed(int meal) {
        if (!alive) return;
        harvested += 32*meal;
        cell[inlet].energy += 32*meal;
        transfer();
        int dead = 0, children = 0;
        // In collisions, the first parent in row-major order reserves the site.
        // Newborns are invisible until the following day.
        for (int mask = alive; mask; mask &= mask-1) {
            int i = low(mask);
            auto& c = cell[i];
            const auto& g = dna[c.type];
            int spike = bit(fired,i);
            int fed = (i == inlet && meal > 0);
            int key = spike+2*fed;
            int newLinks = 0;
            if (mode != NoEdges) {
                for (int j : neighbor[i]) if (j >= 0 && bit(alive,j)) {
                    int pair = 2*spike+bit(fired,j);
                    if (mode == NoRemodel || bit(g[Contact],pair)) newLinks |= 1<<j;
                }
            }
            formed += countBits(newLinks & ~c.links);
            pruned += countBits(c.links & ~newLinks);
            c.links = newLinks;
            int expense = min(c.energy, 3+spike+countBits(c.links));
            c.energy -= expense;
            costs += expense;
            c.memory = bit(g[Memory], c.memory+2*spike+4*fed+8*(c.field>=2));
            if (!c.energy || (c.energy < 96 && bit(g[Death],key+4*c.memory))) {
                costs += c.energy;
                dead |= 1<<i;
                continue;
            }
            if (mode != Uniform && bit(g[Change],key)) {
                c.type = (c.type+1)%kinds;
                ++switched;
            }
            if (mode != Solitary && c.energy >= 160 && bit(g[Divide],key)) {
                int j = neighbor[i][(g[Direction]+spike+2*c.memory)%4];
                if (j >= 0 && !bit(alive|children,j)) {
                    children |= 1<<j;
                    c.energy -= 32;
                    costs += 32;
                    cell[j] = Cell{mode == Uniform ? 0 : g[Daughter], c.energy/2};
                    c.energy -= cell[j].energy;
                }
            }
        }
        deaths += countBits(dead);
        births += countBits(children);
        alive = (alive & ~dead) | children;
        fired &= alive;
        for (int mask = dead; mask; mask &= mask-1) cell[low(mask)] = {};
        if (dead) for (int mask = alive; mask; mask &= mask-1) {
            auto& links = cell[low(mask)].links;
            pruned += countBits(links & dead);
            links &= alive;
        }
    }
};

struct Run {
    int seed, mode, age = 0;
    array<DNA,N> pop{};
    Run(int s, int m) : seed(s), mode(m) {
        mt19937 rng(seed);
        for (auto& dna : pop) for (auto& g : dna)
            for (int k = 0; k < Fields; ++k) g[k] = rng()%limits[k];
    }
};

vector<Body> seasonRun(const Run& r, int tick, int mode) {
    vector<Body> bodies;
    bodies.reserve(N);
    for (const auto& dna : r.pop) bodies.emplace_back(dna, mode);
    ecology(r.seed, Complete, tick,
        [&](int i, const Day& d, int& bill){return bodies[i].decide(d,bill);},
        [&](int i, int meal){bodies[i].feed(meal);});
    return bodies;
}

void reproduce(Run& r, const array<int,N>& scores) {
    mt19937 rng(r.seed+uint32_t(r.age)*1000003u+7000000u);
    array<DNA,N> next;
    for (int i=0;i<N;++i) {
        auto local = [&](){return i/width*width+int(rng()%width);};
        int parent = local();
        for (int j=0;j<2;++j) {
            int p = local();
            if (r.mode != Neutral && scores[p] > scores[parent]) parent = p;
        }
        next[i] = r.pop[parent];
        int donor = local(), segment = rng()%kinds;
        if (rng()%4 == 0) next[i][segment] = r.pop[donor][segment];
        if (rng()%10 < 7) {
            int t = rng()%kinds, k = rng()%Fields;
            if (k <= Contact) next[i][t][k] ^= 1 << (rng()%__builtin_ctz(unsigned(limits[k])));
            else next[i][t][k] = rng()%limits[k];
        }
    }
    r.pop.swap(next);
    ++r.age;
}

void advance(Run& r) {
    auto bodies = seasonRun(r,r.age,r.mode);
    array<int,N> scores{};
    for (int i=0;i<N;++i) scores[i] = bodies[i].energy();
    reproduce(r,scores);
}

int test(const DNA& dna, int mode, const vector<Day>& routes, int code) {
    Body b(dna, mode);
    for (auto d : routes) {
        d.code = code;
        int bill;
        int pick = b.decide(d,bill);
        if (pick < 0) break;
        b.feed(40*(pick == destination(d)));
    }
    return b.energy()-initialEnergy;
}

void assess(const Run& r) {
    auto bodies = seasonRun(r,2000000,r.mode);
    auto panels = trials(r.seed);
    cout << "{\"seed\":" << r.seed << ",\"mode\":" << r.mode << ",\"age\":" << r.age << ",\"agents\":[";
    for (int i=0;i<N;++i) {
        if (i) cout << ',';
        const auto& b = bodies[i];
        cout << '[';
        for (const auto& g : r.pop[i]) {emit(g); cout << ',';}
        emit(array<int,11>{b.harvested,b.costs,b.energy()-initialEnergy,b.births,b.deaths,
            b.switched,b.formed,b.pruned,b.signals,b.transported,countBits(b.alive)});
        cout << ',';
        array<int,12> scores{};
        for (int p=0;p<2;++p) for (int k=0;k<6;++k)
            scores[p*6+k] = test(r.pop[i],r.mode,panels[p],codes[k]);
        emit(scores);
        cout << ']';
    }
    cout << "],\"orders\":[";
    for (int p=0;p<2;++p) {
        if (p) cout << ',';
        vector<int> xs;
        for (auto& d : panels[p]) xs.push_back(d.route[0]);
        emit(xs);
    }
    cout << "]}" << endl;
}
} // namespace morph
#include "morph_cli.hpp"
