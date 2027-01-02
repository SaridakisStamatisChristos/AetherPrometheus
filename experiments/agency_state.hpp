namespace agency {
template<class IO> void archive41(World41& w,IO& io) {
    archive40(w,io);
    int d=w.mode41;
    io(d,w.agencyRng);
    require(d==w.mode41);
    for (auto& x:w.scores) io(x);
    for (auto& x:w.horizons) io(x);
    if constexpr(IO::reading) w.actors.clear();
    for (auto& pair:w.live) {
        auto& g=w.actors[pair.first];
        io(g.goal,g.mirror,g.via,g.start,g.steps,g.range,g.best,g.stuck,g.passed,g.shadow,
           g.prior,g.expected,g.partner,g.joined,g.last,g.energy,g.heading,g.cursor,g.remember,g.traits);
        io(g.firstVisit);
        for (auto& mask:g.footprint) io(mask);
        for (auto& e:g.memories) io(e.patch,e.view,e.gain,e.visits);
        for (auto& x:g.weights) io(x);
        for (auto& x:g.ability) io(x);
        auto& t=g.trial;
        io(t.scene,t.first,t.stage,t.value,t.verdict);
    }
}
void write41(World41& w,const string& path) {
    Save a;
    archive41(w,a);
    auto data=a.stream.str();
    ofstream out(path+".tmp",ios::binary);
    out.exceptions(ios::badbit|ios::failbit);
    out<<"AGENCY41 "<<checksum34(data)<<'\n'<<data;
    out.close();
    filesystem::rename(path+".tmp",path);
}
void read41(World41& w,const string& path) {
    ifstream in(path,ios::binary);
    string tag;
    uint64_t expected;
    require(bool(in>>tag>>expected) && tag=="AGENCY41" && in.get()=='\n');
    string data((istreambuf_iterator<char>(in)),{});
    require(checksum34(data)==expected);
    Load a{istringstream(data)};
    archive41(w,a);
    a.stream>>ws;
    require(a.stream.eof());
}

void fork41(int seed) {
    World41 original(seed,Active41);
    original.advance37(204800);
    Save saved;
    archive41(original,saved);
    for (int k=0;k<4;++k) {
        World41 w(seed,Active41);
        Load state{istringstream(saved.stream.str())};
        archive41(w,state);
        for (auto& pair:w.actors) {
            auto& g=pair.second;
            if (k==1) { g.memories={}; g.weights={}; }
            if (k==2) for (auto& v:g.ability) v=-v;
            if (k==3) { g.trial={}; g.via=-1; }
        }
        for (int t:{2048,2052,2064,2112,2176,2560,4096}) {
            w.advance37(t*scale);
            cout<<k<<',';
            w.census41(cout);
        }
    }
}
// Follow only the first termination of an intention already in progress.
// All actors get the same intervention. Individuals in a world are dependent.
void paired41(int seed) {
    World41 original(seed,Active41);
    for (int time:{512,1024,1536,2048}) {
        original.advance37(time*scale);
        Save saved;
        archive41(original,saved);
        for (int k=0;k<2;++k) {
            World41 branch(seed,Active41);
            Load state{istringstream(saved.stream.str())};
            archive41(branch,state);
            ostringstream events41;
            branch.history41=&events41;
            branch.suppressSteering=k;
            branch.advance37((time+32)*scale);
            map<int,int> outcomes;
            istringstream log(events41.str());
            string line;
            while (getline(log,line)) {
                replace(line.begin(),line.end(),',',' ');
                istringstream row(line);
                int t,id,p,goal,reason;
                char code;
                require(bool(row>>t>>code>>id>>p));
                if (code=='E') {
                    require(bool(row>>goal>>reason));
                    outcomes.emplace(id,reason);
                }
            }
            for (auto& pair:original.actors) {
                auto& g=pair.second;
                int id=pair.first,p=original.live.at(id)->pos;
                if (g.goal<0 || g.goal==p) continue;
                cout<<seed<<','<<time<<','<<k<<','<<id<<','<<p<<','<<g.goal<<','<<g.steps
                    <<','<<g.expected<<','<<g.joined<<','<<outcomes[id]<<','<<branch.live.count(id)<<'\n';
            }
        }
    }
}
}
