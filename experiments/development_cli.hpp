#ifndef DEVELOPMENT_TEST
namespace growth {
void checkpoint(const Run& r, const string& path) {
    ofstream out(path+".tmp");
    out.exceptions(ios::failbit | ios::badbit);
    out << "GROW29 " << r.seed << ' ' << r.design << ' ' << r.generation << '\n';
    for (auto dna : r.pop) {
        for (auto gene : dna) for (int v : gene) out << v << ' ';
        out << '\n';
    }
    out << "END\n";
    out.close();
    filesystem::rename(path+".tmp", path);
}

void resume(Run& r, const string& file) {
    ifstream in(file);
    string tag;
    int seed, design;
    require(bool(in >> tag >> seed >> design >> r.generation) && tag == "GROW29" &&
            seed == r.seed && design == r.design && r.generation >= 0);
    for (auto& dna : r.pop) for (auto& gene : dna)
        for (int k = 0; k < loci; ++k)
            require(bool(in >> gene[k]) && gene[k] >= 0 && gene[k] < limits[k]);
    require(bool(in >> tag) && tag == "END" && !(in >> tag));
}
// Deterministic reconstruction follows each inherited segment independently.
// Output per generation is [generation, [slot, parent, edited locus, gene] x 3].
void trace(Run& r, int stop, int slot) {
    vector<Pedigree> log(stop);
    vector<Population> past{r.pop};
    for (int t = 0; t < stop; ++t) {
        advance(r, &log[t]);
        past.push_back(r.pop);
    }
    array<int, types> slots{slot, slot, slot};
    for (int t = stop; t >= 0; --t) {
        cout << '[' << t;
        for (int j = 0; j < types; ++j) {
            int parent = -1, locus = -1, i = slots[j];
            if (t) {
                auto source = log[t-1][i];
                parent = source.segment == j ? source.donor : source.primary;
                if (source.gene == j) locus = source.locus;
            }
            cout << ",[" << i << ',' << parent << ',' << locus << ',';
            emit(past[t][i][j]);
            cout << ']';
            slots[j] = parent;
        }
        cout << "]\n";
    }
}
} // namespace growth

int main(int argc, char** argv) try {
    using namespace growth;
    require(argc >= 4);
    int design = number(argv[2], 0, Designs-1);
    if (string(argv[1]) == "batch" && argc == 4) {
        int shard = number(argv[3], 0, 3);
        for (int base : {191000,192000}) for (int i=shard; i<24; i+=4) {
            Run r(base+i, design);
            int stop = design == Develop || design == Fixed || design == Flexible ||
                       design == Neutral ? 1000 : 120;
            assess(r);
            for (int t = 1; t <= stop; ++t) {
                advance(r);
                if (t == 120 || t == 1000) assess(r);
            }
        }
    } else if (string(argv[1]) == "trace" && argc == 6) {
        Run r(number(argv[3], 1, 1000000), design);
        trace(r, number(argv[4], 0, 10000), number(argv[5], 0, N-1));
    } else if (string(argv[1]) == "run" && argc == 6) {
        Run r(number(argv[3], 1, 1000000), design);
        int stop = number(argv[4], 0, 100000000);
        string file(argv[5]);
        if (filesystem::exists(file)) resume(r, file);
        require(stop >= r.generation);
        while (r.generation < stop) {
            advance(r);
            if (r.generation%100 == 0) checkpoint(r, file);
        }
        checkpoint(r, file);
        assess(r);
    } else throw runtime_error("expected batch DESIGN SHARD, trace DESIGN SEED STOP SLOT or run DESIGN SEED STOP FILE");
    return 0;
} catch (const exception& e) {
    cerr << e.what() << '\n';
    return 1;
}
#endif
