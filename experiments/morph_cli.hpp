#ifndef MORPH_TEST
namespace morph {
void checkpoint(const Run& r, const string& path) {
    ofstream out(path+".tmp");
    out.exceptions(ios::failbit | ios::badbit);
    out << "BODY30 " << r.seed << ' ' << r.mode << ' ' << r.age << '\n';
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
    require(bool(in >> tag >> seed >> design >> r.age) && tag == "BODY30" &&
            seed == r.seed && design == r.mode && r.age >= 0);
    for (auto& dna : r.pop) for (auto& gene : dna)
        for (int k = 0; k < Fields; ++k)
            require(bool(in >> gene[k]) && gene[k] >= 0 && gene[k] < limits[k]);
    require(bool(in >> tag) && tag == "END" && !(in >> tag));
}

// Replay one body in a population. After each meal record living sites,
// expression, stored energy, activity, field and incoming edges.
void trace(const Run& r, int slot) {
    vector<Body> bodies;
    bodies.reserve(N);
    for (const auto& dna : r.pop) bodies.emplace_back(dna,r.mode);
    ecology(r.seed,Complete,2000000,
        [&](int i,const Day& d,int& bill){return bodies[i].decide(d,bill);},
        [&](int i,int meal){
            auto& b = bodies[i];
            b.feed(meal);
            if (i != slot) return;
            cout << '[' << meal << ',' << b.choice << ',' << b.costs;
            for (int mask=b.alive;mask;mask&=mask-1) {
                int j = low(mask);
                auto c = b.cell[j];
                cout << ',';
                emit(array<int,6>{j,c.type,c.energy,bit(b.fired,j),c.field,c.links});
            }
            cout << "]\n";
        });
}

// Read logged genomes. Each intervention starts from a fresh zygote.
void assay() {
    int seed;
    while (cin >> seed) {
        DNA dna;
        for (auto& g : dna) for (int k=0;k<Fields;++k)
            require(bool(cin >> g[k]) && g[k]>=0 && g[k]<limits[k]);
        auto panels = trials(seed);
        for (int mode : vector<int>{FullBody,Solitary,NoField,NoEdges,NoFlow,
                                    Uniform,NoSensing,NoRemodel,SilentLinks}) {
            array<int,12> scores{};
            for (int p=0;p<2;++p) for (int k=0;k<6;++k)
                scores[p*6+k] = test(dna,mode,panels[p],codes[k]);
            emit(scores);
            cout << '\n';
        }
    }
    require(cin.eof());
}
} // namespace morph

int main(int argc, char** argv) try {
    using namespace morph;
    if (argc == 2 && string(argv[1]) == "assay") { assay(); return 0; }
    require(argc >= 4);
    int design = number(argv[2], 0, Designs-1);
    if (string(argv[1]) == "batch" && argc == 4) {
        int shard = number(argv[3], 0, 3);

        for (int base : {201000,202000}) for (int i=shard;i<24;i+=4) {
            Run r(base+i,design);
            int stop = design == FullBody || design == Solitary || design == Neutral ? 1000 : 120;
            assess(r);
            for (int t=1;t<=stop;++t) {
                advance(r);
                if (t==120 || t==1000) assess(r);
            }
        }
    } else if (string(argv[1]) == "trace" && argc == 6) {
        Run r(number(argv[3], 1, 1000000), design);
        int stop = number(argv[4],0,100000000);
        while (r.age < stop) advance(r);
        trace(r, number(argv[5], 0, N-1));
    } else if (string(argv[1]) == "run" && argc == 6) {
        Run r(number(argv[3], 1, 1000000), design);
        int stop = number(argv[4], 0, 100000000);
        string file(argv[5]);
        if (filesystem::exists(file)) resume(r, file);
        require(stop >= r.age);
        while (r.age < stop) {
            advance(r);
            if (r.age%100 == 0) checkpoint(r, file);
        }
        checkpoint(r, file);
        assess(r);
    } else throw runtime_error("expected assay, batch DESIGN SHARD, trace DESIGN SEED STOP SLOT or run DESIGN SEED STOP FILE");
    return 0;
} catch (const exception& e) {
    cerr << e.what() << '\n';
    return 1;
}
#endif
