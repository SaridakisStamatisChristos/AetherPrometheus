// Canonical text archive for trusted local simulation checkpoints.
namespace frontier {
struct Save {
    static constexpr bool reading=false;
    ostringstream stream;
    template<class... T> void operator()(T&... v) { ((stream<<v<<' '),...); }
};
struct Load {
    static constexpr bool reading=true;
    istringstream stream;
    template<class... T> void operator()(T&... v) { require(bool((stream>>...>>v))); }
};

template<class IO> void archive34(Universe& w,IO& io) {
    int seed=w.seed,design=w.design;
    io(seed,design,w.now,w.day,w.last,w.created,w.deaths,w.deepest,w.peak,w.changes,
       w.actions,w.moves,w.contacts,w.earned,w.spent,w.serial);
    require(seed==w.seed && design==w.design && w.now>=0 && w.now<=100000000);
    io(w.placement,w.clock,w.variation,w.h.rain,w.socialRng,w.partners,w.combat,w.genesis);
    for (auto& pair:w.diet) io(pair[0],pair[1]);
    auto& c=w.c;
    io(c.meetings,c.kin,c.matched,c.relatedMatch,c.repeats,c.gifts,c.kinGifts,c.raids,
       c.blocked,c.stolen,c.kills,c.trades,c.tradeGain,c.following,c.copiedSteps,
       c.scavenged,c.deposited,c.decayed,c.mutual);
    auto& s=w.stats;
    io(s.insertions,s.deletions,s.point,s.updates,s.broadcasts,s.heard,s.builds,
       s.converted,s.legacy,s.steers,s.retained,s.signalEffects,s.learnEffects);
    for (int p=0;p<area;++p) {
        auto& x=w.terrain[p];
        io(w.h.food[0][p],w.h.food[1][p],w.h.wear[p],w.h.occupants[p],
           w.remainsAt[p],x.structure,x.builder);
        for (int j=0;j<4;++j) io(x.signal[j],x.sender[j]);
        int n=w.sites[p].size();
        io(n);
        require(n>=0 && n<=w.created && n==w.h.occupants[p]);
        if constexpr(IO::reading) w.sites[p].resize(n);
        for (int& v:w.sites[p]) io(v);
    }
    int count=w.live.size();
    io(count);
    require(count==w.created-w.deaths && count>=0);
    vector<int> ids;
    if constexpr(IO::reading) {
        w.live.clear();
        w.plans.clear();
        w.brains.clear();
        w.innovations.clear();
        w.queue={};
        ids.resize(count);
    } else for (auto& entry:w.live) ids.push_back(entry.first);
    for (int& id:ids) {
        io(id);
        if constexpr(IO::reading) {
            require(id>0 && id<=w.created && !w.live.count(id));
            w.live[id]=make_unique<lives::Individual>(Traits{},id,0,0,0,0,Open);
        }
        auto& a=*w.live.at(id);
        auto& t=a.genes;
        io(a.root,a.depth,a.born,a.pos,t.affinity,t.threshold,t.gates);
        require(a.pos>=0 && a.pos<area && t.affinity>=0 && t.affinity<=4);
        for (auto& gene:t.dna) for (int& v:gene) io(v);
        auto& b=a.body;
        io(b.alive,b.fired,b.choice,b.inlet,b.births,b.deaths,b.formed,b.pruned,
           b.switched,b.transported,b.costs,b.harvested,b.signals);
        require(b.alive>0 && b.alive<512);
        for (auto& cell:b.cell) io(cell.type,cell.energy,cell.memory,cell.field,cell.links);
        auto& g=w.plans[id];
        io(g.tag,g.force,g.guard,g.follow,g.recycle,g.parent,g.lastPartner,g.heading);
        for (auto& rule:g.rules) io(rule);
        auto& brain=w.brains[id];
        int n=brain.nodes.size();
        io(n,brain.rate,brain.innovation,brain.previous,brain.output);
        require(n>=1 && n<=maxNodes);
        if constexpr(IO::reading) brain.nodes.resize(n);
        for (auto& v:brain.nodes) io(v.sensor,v.wire,v.weight,v.bias,v.plastic,v.motor,v.activity,v.learned);
    }
    int size=w.innovations.size();
    io(size);
    require(size>=0 && size<=count);
    vector<int> keys;
    if constexpr(IO::reading) keys.resize(size);
    else for (auto& entry:w.innovations) keys.push_back(entry.first);
    for (int& key:keys) {
        io(key);
        auto& i=w.innovations[key];
        io(i.born,i.parent,i.length,i.carriers,i.descendants,i.kind);
    }
    auto pending=w.queue;
    int events=pending.size();
    io(events);
    require(events>=count && events<=w.created);
    for (int j=0;j<events;++j) {
        Event e{};
        if constexpr(!IO::reading) { e=pending.top(); pending.pop(); }
        io(e.first,e.second);
        if constexpr(IO::reading) w.queue.push(e);
    }
}

uint64_t checksum34(const string& content) {
    uint64_t value=14695981039346656037ULL;
    for (unsigned char ch:content) value=(value^ch)*1099511628211ULL;
    return value;
}
void checkpoint34(Universe& w,const string& path) {
    Save a;
    archive34(w,a);
    auto data=a.stream.str();
    ofstream out(path+".tmp",ios::binary);
    out.exceptions(ios::badbit|ios::failbit);
    out<<"FRONTIER34 "<<checksum34(data)<<'\n'<<data;
    out.close();
    filesystem::rename(path+".tmp",path);
}
void resume34(Universe& w,const string& path) {
    ifstream in(path,ios::binary);
    string tag;
    uint64_t expected;
    require(bool(in>>tag>>expected) && tag=="FRONTIER34" && in.get()=='\n');
    string data((istreambuf_iterator<char>(in)),{});
    require(checksum34(data)==expected);
    Load a{istringstream(data)};
    archive34(w,a);
    a.stream>>ws;
    require(a.stream.eof());
}
} // namespace frontier
