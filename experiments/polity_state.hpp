namespace polity {
template<class IO> void archive38(World38& w,IO& io) {
    archive37(w,io);
    int mode=w.mode;
    io(mode,w.civic);
    require(mode==w.mode);
    auto& m=w.m;
    io(m.writes,m.adoptions,m.legacy,m.changes,m.joint,m.permits,m.refusals,
       m.appeals,m.overrides,m.recall,m.loans,m.repaid,m.unpaid,m.issued,m.trades,
       m.third,m.retired,m.messages,m.falsehoods,m.reportEffect,m.reputationEffect,
       m.alliances,m.maxHops);
    for (auto& r:w.records) io(r.author,r.mark,r.rule,r.start,r.last,r.second);
    if constexpr(IO::reading) w.agents.clear();
    for (auto& entry:w.live) {
        auto& g=w.agents[entry.first];
        io(g.rule,g.mark,g.write,g.read,g.say,g.accept,g.creditor,g.since,
           g.previous,g.opinion,g.token.id,g.token.kind,g.token.hops,g.token.issuer);
    }
}
void write38(World38& w,const string& path) {
    Save a;
    archive38(w,a);
    auto data=a.stream.str();
    ofstream out(path+".tmp",ios::binary);
    out.exceptions(ios::badbit|ios::failbit);
    out<<"POLITY38 "<<checksum34(data)<<'\n'<<data;
    out.close();
    filesystem::rename(path+".tmp",path);
}
void read38(World38& w,const string& path) {
    ifstream in(path,ios::binary);
    string tag;
    uint64_t expected;
    require(bool(in>>tag>>expected) && tag=="POLITY38" && in.get()=='\n');
    string data((istreambuf_iterator<char>(in)),{});
    require(checksum34(data)==expected);
    Load a{istringstream(data)};
    archive38(w,a);
    a.stream>>ws;
    require(a.stream.eof());
}

void fork38(int seed) {
    World38 original(seed,Enabled);
    original.advance37(204800);
    Save saved;
    archive38(original,saved);
    for (int k=0;k<4;++k) {
        World38 w(seed,Enabled);
        Load state{istringstream(saved.stream.str())};
        archive38(w,state);
        mt19937 intervention(seed+3800);
        if (k==1) w.records={};
        if (k==2) for (int i=area-1;i>0;--i)
            swap(w.records[i],w.records[intervention()%(i+1)]);
        if (k==3) for (auto& r:w.records) if (r.author) r.rule^=255;
        for (int t:{2048,2176,2304,2560,3072,4096}) {
            w.advance37(t*scale);
            cout<<k<<',';
            w.census38(cout);
        }
    }
}
}
