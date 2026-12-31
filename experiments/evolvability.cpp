// Reuse v26's graph interpreter, physics, and random founders unchanged.
#define CHECKS
#include "abstraction.cpp"
#include <cstdio>
#include <fstream>
#include <set>
#include <stdexcept>

namespace islands {
constexpr int N = sizePop, width = 16, forkAt = 120, horizon = 40;
enum Mode { Full, FixedRate, NoCopy, Asexual, Pooled, Drift, Moving, Modes };

struct Individual {
    Genome g;
    int rate = 70, original = -1, copy = -1;
};
struct Birth {
    int mother, donor, event, rate, parentEnergy;
};
using Cohort = array<Birth, N>;
struct State {
    int seed, mode;
    vector<Individual> pop;
    vector<Cohort> history;
};

State initial(int seed, int mode) {
    Evolution e{mt19937(seed), 4};
    State s{seed, mode, {}, {}};
    for (int i = 0; i < N; ++i) s.pop.push_back({e.founder()});
    return s;
}

vector<Day> habitat(int seed, int generation, int island, bool reverse, bool moving,
                    int length = 32) {
    // All islands share routes. Only the local symbol meanings differ.
    int key = seed*1000+generation;
    if (generation >= 1000) {
        // Keep long campaigns out of neighboring seeds’ first 1000 keys.
        key = 1010000000 + (uint64_t(generation-1000)*2048 + seed) % 1100000000;
    }
    auto days = world(key, length, Normal);
    for (Day& d : days) {
        if (!moving) d.code = codes[island];
        if (reverse) d.code ^= 15;
    }
    return days;
}

// Track the latest intact pair. Structural deletion and crossover invalidate
// the tracked pair rather than attributing changes to the wrong node.
int edit(Individual& child, Evolution& e, bool allowCopy) {
    auto& g = child.g;
    int n = g.nodes.size(), i = e.draw(n), op = e.draw(10);
    if (op < 2) {
        int edge = 3+e.draw(2), src = g.nodes[i][edge];
        Node added = e.node(n+1);
        bool duplicate = allowCopy && op == 0;
        if (duplicate) {
            added = g.nodes[src];
            child.original = src;
            child.copy = n;
        }
        g.nodes.push_back(added);
        g.nodes[i][edge] = n;
        return duplicate ? 2 : 3;
    }
    if (op == 2 && n > 1) {
        child.original = child.copy = -1;
        g.nodes.erase(g.nodes.begin()+i);
        auto fix = [&](int& v) { if (v == i) v = e.draw(n-1); else if (v > i) --v; };
        for (auto& v : g.entry) fix(v);
        for (auto& row : g.nodes) { fix(row[3]); fix(row[4]); }
        return 4;
    }
    if (op == 3) {
        int k = e.draw(4);
        g.entry[k] = e.draw(n);
    } else if (op == 4) {
        g.table ^= 1 << e.draw(16);
    } else {
        int k = e.draw(5);
        g.nodes[i][k] = e.node(n)[k];
    }
    return 1;
}

void advance(State& s, bool reverse = false, int offset = 0, const int* external = nullptr) {
    int t = int(s.history.size()) + offset;
    // Independent per-generation streams make a checkpoint sufficient for replay.
    Evolution selection{mt19937(uint32_t(s.seed)+uint32_t(t)*1000003u), 4};
    Evolution variation{mt19937(uint32_t(s.seed)+uint32_t(t)*1000033u+500000u), 4};
    int score[N];
    if (external) copy_n(external, N, score);
    else for (int k = 0; k < 4; ++k) {
        auto days = habitat(s.seed, t >= 900 ? t+1 : t, k, reverse, s.mode == Moving);
        for (int i = k*width; i < (k+1)*width; ++i)
            score[i] = play(s.pop[i].g, days, Normal)[2];
    }
    vector<Individual> children;
    Cohort births;
    for (int i = 0; i < N; ++i) {
        auto drawParent = [&]() {
            return s.mode == Pooled ? selection.draw(N) : i/width*width+selection.draw(width);
        };
        int p = drawParent();
        for (int j = 0; j < 2; ++j) {
            int q = drawParent();
            // The first sampled candidate wins ties, allowing neutral drift.
            if (s.mode != Drift && score[q] > score[p]) p = q;
        }
        Individual c = s.pop[p];
        int donor = drawParent(), n = c.g.nodes.size();
        bool mate = selection.draw(4) == 0;
        int cut = selection.draw(n);
        if (mate && s.mode != Asexual && donor != p && cut > 0 &&
            int(s.pop[donor].g.nodes.size()) == n) {
            const auto& other = s.pop[donor].g.nodes;
            copy(other.begin()+cut, other.end(), c.g.nodes.begin()+cut);
            c.original = c.copy = -1;
        } else donor = -1;
        int change = selection.draw(10), delta = selection.draw(2) ? 5 : -5;
        if (change == 0 && s.mode != FixedRate) c.rate = clamp(c.rate+delta, 0, 100);
        int event = selection.draw(100) < c.rate ? edit(c, variation, s.mode != NoCopy) : 0;
        births[i] = {p, donor, event, c.rate, score[p]};
        children.push_back(move(c));
    }
    s.history.push_back(births);
    s.pop.swap(children);
}

set<int> ancestors(const State& s, int depth, int slot = -1, bool donors = true) {
    set<int> live;
    for (int i = 0; i < N; ++i) if (slot == -1 || i == slot) live.insert(i);
    for (int t = int(s.history.size())-1; t >= depth; --t) {
        set<int> prev;
        for (int i : live) {
            auto b = s.history[t][i];
            prev.insert(b.mother);
            if (donors && b.donor >= 0) prev.insert(b.donor);
        }
        live.swap(prev);
    }
    return live;
}

// Evaluation key is outside the training stream. Keep identical test routes
// across both continuation branches and all mechanisms.
array<int, 6> evaluate(const State& s) {
    array<int, 6> totals{};
    auto novel = world(s.seed+2000000, 128, Novel);
    for (int k = 0; k < 4; ++k) {
        auto home = habitat(s.seed, 900, k, false, false, 128);
        auto away = habitat(s.seed, 900, k, true, false, 128);
        for (int i = k*width; i < (k+1)*width; ++i) {
            const auto& c = s.pop[i];
            auto h = play(c.g, home, Normal);
            totals[0] += h[2];
            totals[1] += play(c.g, away, Normal)[2];
            totals[2] += play(c.g, novel, Novel)[2];
            totals[3] += c.rate;
            if (c.copy >= 0 && c.g.nodes[c.copy] != c.g.nodes[c.original]) {
                ++totals[4];
                auto reverted = c.g;
                reverted.nodes[c.copy] = reverted.nodes[c.original];
                totals[5] += play(reverted, home, Normal)[2] != h[2];
            }
        }
    }
    return totals;
}

void assay(const State& s) {
    auto before = evaluate(s);
    State stay = s, flip = s, fresh = initial(s.seed, s.mode);
    for (int i = 0; i < horizon; ++i) {
        advance(stay);
        advance(flip, true);
        advance(fresh, true, int(s.history.size()));
    }
    int cross = 0, dup = 0;
    for (const auto& cohort : s.history) for (auto b : cohort) {
        cross += b.donor >= 0;
        dup += b.event == 2;
    }
    cout << "{\"seed\":" << s.seed << ",\"mode\":" << s.mode
         << ",\"generation\":" << s.history.size() << ",\"before\":";
    emit(before);
    cout << ",\"stay\":"; emit(evaluate(stay));
    cout << ",\"flip\":"; emit(evaluate(flip));
    cout << ",\"fresh\":"; emit(evaluate(fresh));
    cout << ",\"cross\":" << cross << ",\"dup\":" << dup
         << ",\"founders\":" << ancestors(s, 0).size()
         << ",\"primary\":" << ancestors(s, 0, -1, false).size()
         << ",\"recent\":" << ancestors(s, max(0, int(s.history.size())-20)).size()
         << "}" << endl;
}

void batch(int mode, int stop = forkAt, int shard = 0, int stride = 1) {
    for (int base : {171000, 172000}) for (int i = shard; i < seeds; i += stride) {
        State s = initial(base+i, mode);
        for (int t = 0; t < stop; ++t) advance(s);
        assay(s);
    }
}
} // namespace islands
#include "islands_cli.hpp"
