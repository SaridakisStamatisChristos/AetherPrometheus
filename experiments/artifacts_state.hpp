namespace craft {
template<class IO> void relicState(IO& io,Relic& r) {
    auto& g=r.code;
    int n=g.gates.size();
    io(r.id,r.maker,r.root,r.born,r.last,r.uses,r.depth,r.chain,r.key,g.x,g.y,n);
    require(n>=0 && n<=capacity);
    if constexpr(IO::reading) g.gates.resize(n);
    for (auto& gate:g.gates) io(gate.a,gate.b);
    require(g.valid() && (!r.id || g.signature()==r.key));
}

template<class IO> void archive36(Workshop& w,IO& io) {
    archive35(w,io);
    int regime=w.regime;
    io(regime,w.serial,w.craftRng);
    require(regime==w.regime);
    auto& m=w.counts;
    io(m.produced,m.copies,m.edits,m.merges,m.drops,m.uses,m.post,m.foreign,
       m.rediscovered,m.old,m.better,m.worse,m.improved,m.cumulative,m.adopted,
       m.novel,m.imported,m.maxDepth,m.maxAge);
    for (auto& item:w.floor) relicState(io,item);
    if constexpr(IO::reading) w.skill.clear();
    for (auto& entry:w.live) {
        auto& user=w.skill[entry.first];
        for (auto& v:user.rules) io(v);
        io(user.success);
        relicState(io,user.bag);
    }
}

void write36(Workshop& w,const string& path) {
    Save a;
    archive36(w,a);
    auto data=a.stream.str();
    ofstream out(path+".tmp",ios::binary);
    out.exceptions(ios::badbit|ios::failbit);
    out<<"RELIC36 "<<checksum34(data)<<'\n'<<data;
    out.close();
    filesystem::rename(path+".tmp",path);
}
void read36(Workshop& w,const string& path) {
    ifstream in(path,ios::binary);
    string tag;
    uint64_t expected;
    require(bool(in>>tag>>expected) && tag=="RELIC36" && in.get()=='\n');
    string data((istreambuf_iterator<char>(in)),{});
    require(checksum34(data)==expected);
    Load a{istringstream(data)};
    archive36(w,a);
    a.stream>>ws;
    require(a.stream.eof());
}

// Only manufactured objects cross the boundary. All other state, including
// the recipient's personal circuits and behavior rules, starts fresh.
void transplant36(const Workshop& source) {
    for (int test=0;test<3;++test) {
        Workshop w(source.seed+10000,WireGenes);
        if (test) {
            w.floor=source.floor;
            for (auto& r:w.floor) if (r.id) {
                r.id=-r.id;
                r.maker=-r.maker;
                r.root=-r.root;
                r.born-=source.now;
                r.last-=source.now;
                if (test==2) {
                    // Swap adjacent sensor labels while retaining the artifact's
                    // size and input dependence via a direction permutation.
                    auto rotate=[](int& pin){ if (pin<4) pin^=1; };
                    rotate(r.code.x);
                    rotate(r.code.y);
                    for (auto& g:r.code.gates) { rotate(g.a); rotate(g.b); }
                    r.key=r.code.signature();
                    r.chain=0;
                }
            }
        }
        for (int t:{64,256,1024}) {
            w.until(t*scale);
            cout<<source.seed<<','<<source.regime<<','<<test<<',';
            w.report(cout);
        }
    }
}

void museum(const Workshop& w) {
    cout<<w.now/scale<<','<<w.live.size();
    for (const auto& r:w.floor) {
        cout<<','<<r.id;
        if (r.id) cout<<':'<<r.maker<<':'<<r.born<<':'<<r.key<<':'<<r.depth<<':'
                      <<r.chain<<':'<<r.uses<<':'<<w.live.count(r.maker);
    }
    cout<<'\n';
}
}
