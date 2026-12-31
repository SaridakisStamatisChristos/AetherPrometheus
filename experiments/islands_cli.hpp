// Checkpoint format includes the living population and all pedigree edges.
// All random streams are reconstructed from seed and generation.
#include <filesystem>
#include <limits>
#include <sstream>

namespace islands {
void require(bool ok) {
    if (!ok) throw runtime_error("invalid arguments or checkpoint");
}

int number(const string& token, int low, int high) {
    size_t end = 0;
    int x = stoi(token, &end);
    require(end == token.size() && low <= x && x <= high);
    return x;
}

void save(const State& s, const string& path, const string& format = "ISLANDS27") {
    string tmp = path+".tmp";
    ofstream out(tmp);
    out.exceptions(ios::failbit | ios::badbit);
    out << format << ' ' << s.seed << ' ' << s.mode << ' ' << s.history.size() << '\n';
    for (const auto& c : s.pop) {
        out << c.rate << ' ' << c.original << ' ' << c.copy << ' ' << c.g.table
            << ' ' << c.g.nodes.size();
        for (auto v : c.g.entry) out << ' ' << v;
        for (auto row : c.g.nodes) for (auto v : row) out << ' ' << v;
        out << '\n';
    }
    for (const auto& cohort : s.history) {
        for (auto b : cohort)
            out << b.mother << ' ' << b.donor << ' ' << b.event << ' ' << b.rate
                << ' ' << b.parentEnergy << ' ';
        out << '\n';
    }
    out << "END\n";
    out.close();
    filesystem::rename(tmp, path);
}

State loadState(const string& path, const string& format = "ISLANDS27") {
    ifstream in(path);
    auto get = [&](int lo, int hi) {
        int x;
        require(bool(in >> x) && lo <= x && x <= hi);
        return x;
    };
    string tag;
    require(bool(in >> tag) && tag == format);
    State s{get(1, 1000000), get(0, Modes-1), {}, {}};
    int steps = get(0, 100000000);
    for (int i = 0; i < N; ++i) {
        Individual c;
        c.rate = get(0, 100);
        c.original = get(-1, steps+11);
        c.copy = get(-1, steps+11);
        c.g.table = get(0, 65535);
        c.g.retain = true;
        int n = get(1, steps+12);
        require((c.original == -1 && c.copy == -1) ||
                (c.original >= 0 && c.original < c.copy && c.copy < n));
        for (auto& v : c.g.entry) v = get(0, n-1);
        for (int j = 0; j < n; ++j)
            c.g.nodes.push_back({get(0, Ops-1), get(0, 5), get(0, 10), get(0, n-1), get(0, n-1)});
        s.pop.push_back(move(c));
    }
    for (int t = 0; t < steps; ++t) {
        Cohort cohort;
        for (int i = 0; i < N; ++i) {
            auto& b = cohort[i];
            b = {get(0, N-1), get(-1, N-1), get(0, 4), get(0, 100), get(-32, 1280)};
            require(s.mode == Pooled || (b.mother/width == i/width &&
                    (b.donor == -1 || b.donor/width == i/width)));
            require(b.donor == -1 || (b.donor != b.mother && s.mode != Asexual));
            require(s.mode != FixedRate || b.rate == 70);
            require(s.mode != NoCopy || b.event != 2);
            if (t == steps-1) require(b.rate == s.pop[i].rate);
        }
        s.history.push_back(cohort);
    }
    require(bool(in >> tag) && tag == "END" && !(in >> tag));
    return s;
}

void lineage(const State& s, int slot) {
    set<int> live{slot};
    cout << "generation,slot,primary,donor,edit,rate,primary_quarter_energy\n";
    for (int t = int(s.history.size()); t > 0; --t) {
        set<int> previous;
        for (int i : live) {
            auto b = s.history[t-1][i];
            cout << t << ',' << i << ',' << b.mother << ',' << b.donor << ','
                 << b.event << ',' << b.rate << ',' << b.parentEnergy << '\n';
            previous.insert(b.mother);
            if (b.donor >= 0) previous.insert(b.donor);
        }
        live.swap(previous);
    }
}
} // namespace islands

#ifndef ISLAND_TEST
int main(int argc, char** argv) try {
    using namespace islands;
    require(argc >= 3);
    string cmd(argv[1]);
    if (cmd == "batch" && argc == 3) {
        batch(number(argv[2], 0, Modes-1));
    } else if (cmd == "extended" && argc == 3) {
        batch(Full, 1000, number(argv[2], 0, 3), 4);
    } else if (cmd == "run" && argc == 6) {
        int seed = number(argv[2], 1, 1000000);
        int mode = number(argv[3], 0, Modes-1);
        int stop = number(argv[4], 0, 100000000);
        string file(argv[5]);
        State s = filesystem::exists(file) ? loadState(file) : initial(seed, mode);
        require(seed == s.seed && mode == s.mode && int(s.history.size()) <= stop);
        while (int(s.history.size()) < stop) {
            advance(s);
            if (s.history.size()%100 == 0) save(s, file);
        }
        save(s, file);
    } else if (cmd == "lineage" && argc == 4) {
        lineage(loadState(argv[2]), number(argv[3], 0, N-1));
    } else if (cmd == "assay" && argc == 3) {
        assay(loadState(argv[2]));
    } else {
        throw runtime_error("expected batch MODE, extended SHARD, run SEED MODE STOP FILE, lineage FILE SLOT or assay FILE");
    }
    return 0;
} catch (const exception& e) {
    cerr << e.what() << '\n';
    return 1;
}
#endif
