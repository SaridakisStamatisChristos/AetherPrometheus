// Event-driven graph evolution. Genomes contain only integer VM instructions.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <random>
#include <string>
#include <vector>

using namespace std;
using Node = array<int, 5>; // opcode, destination, operand, successor, alternate
struct Genome {
    array<int, 4> entry;
    vector<Node> nodes;
    int table = -1;
    bool retain = false;
};
enum Op { Stop, Copy, Xor, Add, Literal, Read, Write, Branch, Call, Return, Link, Lookup, Ops };
enum Arm { Normal, Novel, Clamp, Long, NoPulse, NoHeap, Static, NoCall, Reset, Arms };
constexpr int fuel = 12, sizePop = 64, generations = 180, seeds = 24;
constexpr int codes[] = {12, 3, 10, 5, 6, 9}; // bit i describes symbol i

struct Day {
    int code;
    vector<int> route;
    int outlet(int x, int port, Arm arm) const {
        int bit = (code >> x) & 1;
        return arm == Clamp && x < 2 ? bit : port ^ bit;
    }
};

// Portable stream shared with the independent Python interpreter.
vector<Day> world(int key, int length, Arm arm) {
    minstd_rand rng(key);
    vector<Day> days;
    int index = 0;
    for (int i = 0; i < length; ++i) {
        if (i == 0 || rng()%16 == 0) index = rng()%4;
        Day d{codes[arm == Novel ? 4+index%2 : index], {}};
        do {
            d.route.push_back(rng()%4);
        } while (arm == Long ? d.route.size() < 5 : rng()%3 == 0);
        days.push_back(move(d));
    }
    return days;
}

struct Machine {
    const Genome& g;
    Arm arm;
    array<int, 11> r{};
    // Sparse cells appear on first write. Links are lifetime-local overrides.
    vector<pair<int, int>> cells;
    vector<int> links;
    int writes = 0, calls = 0, edits = 0;
    Machine(const Genome& genome, Arm treatment) : g(genome), arm(treatment) {}

    int event(int kind, int value) {
        if (g.retain && kind == 2) r[10] = value;
        r[6] = value;
        r[7] = 1;
        int pc = g.entry[kind], top = 0;
        int stack[fuel];
        for (int tick = 0; tick < fuel; ++tick) {
            auto [op, a, b, next, alt] = g.nodes[pc];
            int x = r[a], y = r[b];
            int successor = links.empty() ? next : links[pc];
            switch (op) {
            case Stop: return r[0];
            case Copy: r[a] = y; break;
            case Xor: r[a] ^= y; break;
            case Add: r[a] = (x+y)&255; break;
            case Literal: r[a] = b; break;
            case Read: {
                r[a] = 0;
                if (arm != NoHeap)
                    for (auto [addr, data] : cells)
                        if (addr == y) { r[a] = data; break; }
                break;
            }
            case Write:
                if (arm != NoHeap) {
                    auto it = find_if(cells.begin(), cells.end(), [x](auto p){return p.first == x;});
                    if (it == cells.end()) cells.emplace_back(x, y);
                    else it->second = y;
                    ++writes;
                }
                break;
            case Branch: if (x == y) successor = alt; break;
            case Call:
                if (arm != NoCall) {
                    stack[top++] = successor;
                    successor = alt;
                    ++calls;
                }
                break;
            case Return:
                if (!top) return r[0];
                successor = stack[--top];
                break;
            case Lookup:
                // A mutable Boolean function of two arbitrary two-bit operands.
                r[a] = (g.table >> (4*(x&3)+(y&3)))&1;
                break;
            case Link:
                if (arm != Static) {
                    if (links.empty())
                        for (const auto& node : g.nodes) links.push_back(node[3]);
                    int& edge = links[x%links.size()];
                    int dest = y%links.size();
                    edits += edge != dest;
                    edge = dest;
                }
                break;
            }
            pc = successor;
        }
        return r[0];
    }
};

using Score = array<int, 6>;
Score play(const Genome& g, const vector<Day>& days, Arm arm) {
    Machine m(g, arm);
    int meals = 0, pulses = 0;
    for (const Day& day : days) {
        if (arm == Reset) {
            m.cells.clear();
            m.links.clear();
            m.r.fill(0);
        }
        int a = m.event(0, 0)%9;
        if (arm == NoPulse) a = 0;
        pulses += a != 0;
        int result = a ? day.outlet((a-1)%4, (a-1)/4, arm) : 2;
        if (g.retain) {
            m.r[8] = a;
            m.r[9] = result;
        }
        m.event(1, result);
        int target = 0;
        for (int x : day.route) {
            m.event(2, x);
            target = day.outlet(x, target, arm);
        }
        meals += (m.event(3, 0)&1) == target;
    }
    return {pulses, meals, 40*meals-pulses, m.writes, m.calls, m.edits};
}

struct Evolution {
    mt19937 rng;
    int design;
    int draw(int n) { return rng()%n; }
    Node node(int n) { return {draw(design >= 3 ? Ops : Lookup), draw(6), draw(design >= 3 ? 11 : 8), draw(n), draw(n)}; }
    Genome founder() {
        Genome g;
        if (design >= 3) g.table = draw(65536);
        g.retain = design == 4;
        for (auto& i : g.entry) i = draw(12);
        for (int i = 0; i < 12; ++i) g.nodes.push_back(node(12));
        return g;
    }
    Genome mutate(Genome g, bool fixed) {
        int n = g.nodes.size(), i = draw(n), op = draw(12);
        if (design >= 3 && op == 11) {
            g.table ^= 1 << draw(16);
        } else if (!fixed && op < 2) {
            int edge = 3+draw(2);
            Node inserted = op ? g.nodes[g.nodes[i][edge]] : node(n+1);
            g.nodes.push_back(inserted);
            g.nodes[i][edge] = n;
        } else if (!fixed && op == 2 && n > 1) {
            g.nodes.erase(g.nodes.begin()+i);
            auto repair = [&](int& v) { if (v == i) v = draw(n-1); else if (v > i) --v; };
            for (auto& e : g.entry) repair(e);
            for (auto& row : g.nodes) { repair(row[3]); repair(row[4]); }
        } else if (op == 3) {
            int k = draw(4);
            g.entry[k] = draw(n);
        } else {
            int k = draw(5);
            g.nodes[i][k] = node(n)[k];
        }
        return g;
    }
    vector<Genome> evolve(int seed, int mode) {
        vector<Genome> pop;
        for (int i = 0; i < sizePop; ++i) pop.push_back(founder());
        for (int gen = 0; gen < generations; ++gen) {
            auto days = world(seed*1000+gen, 64, Normal);
            array<int, sizePop> scores;
            for (int i = 0; i < sizePop; ++i)
                scores[i] = play(pop[i], days, mode == 2 ? Static : Normal)[2];
            vector<Genome> children;
            for (int i = 0; i < sizePop; ++i) {
                int best = draw(sizePop);
                for (int j = 0; j < 2; ++j) {
                    int other = draw(sizePop);
                    if (scores[other] > scores[best]) best = other;
                }
                if (draw(10) < 7) children.push_back(mutate(pop[best], mode == 1));
                else children.push_back(pop[best]);
            }
            pop.swap(children);
        }
        return pop;
    }
};

template<class T> void emit(const T& row) {
    cout << '[';
    bool comma = false;
    for (auto x : row) { if (comma) cout << ','; cout << x; comma = true; }
    cout << ']';
}

#ifndef CHECKS
int main(int argc, char** argv) {
    if (argc != 2) return 1;
    int mode = stoi(argv[1]);
    if (mode < 0 || mode > 4) return 1;
    for (int base : {161000, 162000}) for (int seed = base; seed < base+seeds; ++seed) {
        int key = seed + (mode >= 3 ? 2000 : 0);
        Evolution e{mt19937(key), mode};
        auto pop = e.evolve(key, mode);
        cout << "{\"seed\":" << key << ",\"mode\":" << mode << ",\"pop\":[";
        for (int i = 0; i < sizePop; ++i) {
            if (i) cout << ',';
            cout << '[';
            emit(pop[i].entry);
            if (mode >= 3) cout << ",[" << pop[i].table << "]";
            for (const auto& row : pop[i].nodes) { cout << ','; emit(row); }
            cout << ']';
        }
        cout << "],\"scores\":[";
        for (int a = 0; a < Arms; ++a) {
            Arm arm = Arm(a);
            auto days = world(key+1000000, 256, arm);
            Score total{};
            for (const auto& g : pop) {
                auto s = play(g, days, arm);
                for (int j = 0; j < 6; ++j) total[j] += s[j];
            }
            if (a) cout << ',';
            emit(total);
        }
        cout << "]}" << endl;
    }
}
#endif
