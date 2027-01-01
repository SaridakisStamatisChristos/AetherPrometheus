namespace commons {
template<class IO> void archive37(Society& w,IO& io) {
    archive36(w,io);
    int arm=w.arm37;
    io(arm,w.shock,w.choices,w.groups,w.formed,w.dissolved,w.biggest,w.settled,w.activeRoads);
    require(arm==w.arm37);
    auto& m=w.stat;
    io(m.builds,m.joint,m.loads,m.puts,m.takes,m.shared,m.remote,m.blocked,m.claims,
       m.swaps,m.eaten,m.lost,m.legacy,m.qualified,m.specialists,m.revivals,m.oldUses,m.returns);
    for (auto& r:m.roles) io(r);
    auto cargo=[&](Parcel& p){io(p.food,p.origin,p.owner);};
    if constexpr(IO::reading) w.people.clear();
    for (auto& pair:w.live) {
        auto& u=w.people[pair.first];
        for (auto& v:u.rule) io(v);
        io(u.home,u.turn);
        cargo(u.cargo);
        for (auto& v:u.work) io(v);
    }
    for (int p=0;p<area;++p) {
        auto& s=w.stores[p];
        auto& win=w.windows[p];
        int n=s.goods.size(),v=win.visits.size();
        io(w.streak[p],w.peakStreak[p],s.level,s.first,s.last,s.lock,s.expires,n,win.shares,v);
        require(n>=0 && n<=16 && v>=0 && v<=w.created);
        if constexpr(IO::reading) {
            s.goods.resize(n);
            win.visits.clear();
            while (v--) { int id,count; io(id,count); win.visits[id]=count; }
        } else for (auto& pair:win.visits) io(pair.first,pair.second);
        for (auto& box:s.goods) cargo(box);
    }
    for (auto edges:{&w.links,&w.roads}) {
        int n=edges->size();
        io(n);
        if constexpr(IO::reading) {
            edges->clear();
            while (n-->0) { int x,y; io(x,y); edges->emplace(x,y); }
        } else for (auto& pair:*edges) io(pair.first,pair.second);
    }
    int num=w.previous.size();
    io(num);
    require(num>=0 && num<=w.created);
    if constexpr(IO::reading) w.previous.resize(num);
    for (auto& group:w.previous) {
        int n=group.size();
        io(n);
        if constexpr(IO::reading) {
            group.clear();
            while (n-->0) { int id; io(id); group.insert(id); }
        } else for (int id:group) io(id);
    }
}
void write37(Society& w,const string& path) {
    Save a;
    archive37(w,a);
    auto data=a.stream.str();
    ofstream out(path+".tmp",ios::binary);
    out.exceptions(ios::badbit|ios::failbit);
    out<<"COMMONS37 "<<checksum34(data)<<'\n'<<data;
    out.close();
    filesystem::rename(path+".tmp",path);
}
void read37(Society& w,const string& path) {
    ifstream in(path,ios::binary);
    string tag;
    uint64_t expected;
    require(bool(in>>tag>>expected) && tag=="COMMONS37" && in.get()=='\n');
    string data((istreambuf_iterator<char>(in)),{});
    require(checksum34(data)==expected);
    Load a{istringstream(data)};
    archive37(w,a);
    a.stream>>ws;
    require(a.stream.eof());
}

void fork37(int seed) {
    Society original(seed,OpenWorld);
    original.advance37(204800);
    Save saved;
    archive37(original,saved);
    for (int treatment=0;treatment<7;++treatment) {
        Society w(seed,OpenWorld);
        Load state{istringstream(saved.stream.str())};
        archive37(w,state);
        w.shock=treatment;
        for (int t:{2048,2060,2080,2096,2112,2176,2304,2560,3072}) {
            w.advance37(t*scale);
            w.census(cout);
        }
    }
}
void frame37(const Society& w) {
    cout<<w.now/scale<<','<<w.live.size()<<','<<w.groups<<','<<w.settled<<','<<w.stat.shared
        <<','<<w.stat.revivals;
    for (int p=0;p<area;++p) {
        const auto& s=w.stores[p];
        cout<<','<<s.level<<':'<<s.goods.size()<<':'<<w.h.occupants[p]<<':'<<w.streak[p]
            <<':'<<w.floor[p].id<<':'<<(s.expires>w.now);
    }
    cout<<'\n';
}
}
