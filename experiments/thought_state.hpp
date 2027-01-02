namespace thought {
template<class IO> void archive40(World40& w,IO& io) {
    archive39(w,io);
    int d=w.arm40;
    io(d,w.ideas);
    require(d==w.arm40);
    for (auto& x:w.metrics) io(x);
    for (auto& b:w.boards) {
        for (auto& k:b.key) io(k.mask,k.author);
        io(b.productions);
        for (auto& v:b.rules) io(v);
        for (auto& v:b.frequency) io(v);
        auto& n=b.note;
        io(n.writer,n.time,n.source,n.truth,n.length);
        for (auto& v:n.text) io(v);
    }
    if constexpr(IO::reading) w.thinkers.clear();
    for (auto& pair:w.live) {
        auto& g=w.thinkers[pair.first];
        io(g.target,g.radius,g.habits,g.count,g.last,g.place,g.category,g.proposal,g.prediction,g.recurrent);
        io(g.raw,g.grammar);
        for (auto& v:g.advantage) io(v);
        for (auto& c:g.categories) {
            io(c.center);
            for (auto& f:c.future) {
                io(f.examples,f.estimate);
                for (auto& vote:f.votes) io(vote);
            }
        }
    }
}
void write40(World40& w,const string& path) {
    Save a;
    archive40(w,a);
    auto data=a.stream.str();
    ofstream out(path+".tmp",ios::binary);
    out.exceptions(ios::badbit|ios::failbit);
    out<<"THOUGHT40 "<<checksum34(data)<<'\n'<<data;
    out.close();
    filesystem::rename(path+".tmp",path);
}
void read40(World40& w,const string& path) {
    ifstream in(path,ios::binary);
    string tag;
    uint64_t expected;
    require(bool(in>>tag>>expected) && tag=="THOUGHT40" && in.get()=='\n');
    string data((istreambuf_iterator<char>(in)),{});
    require(checksum34(data)==expected);
    Load a{istringstream(data)};
    archive40(w,a);
    a.stream>>ws;
    require(a.stream.eof());
}

void fork40(int seed) {
    World40 original(seed,Full40);
    original.advance37(204800);
    Save saved;
    archive40(original,saved);
    for (int k=0;k<4;++k) {
        World40 w(seed,Full40);
        Load state{istringstream(saved.stream.str())};
        archive40(w,state);
        if (k==1) w.boards={};
        if (k==2) for (auto& pair:w.thinkers)
            for (auto& c:pair.second.categories) swap(c.future[0],c.future[1]);
        if (k==3) for (auto& b:w.boards) rotate(b.key.begin(),b.key.begin()+1,b.key.end());
        for (int t:{2048,2052,2064,2112,2176,2560,4096}) {
            w.advance37(t*scale);
            cout<<k<<',';
            w.census40(cout);
        }
    }
}
}
