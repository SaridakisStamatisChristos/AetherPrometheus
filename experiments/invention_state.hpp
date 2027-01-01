namespace invention {
template<class IO> void archive35(Lab& w,IO& io) {
    archive34(w,io);
    int e=w.experiment;
    io(e,w.editing,w.noise,w.attempts,w.transfers,w.imports,w.changed);
    require(e==w.experiment);
    if constexpr(IO::reading) w.tools.clear();
    for (auto& pair:w.live) {
        auto& t=w.tools[pair.first];
        auto& g=t.code;
        int n=g.gates.size();
        io(t.key,t.origin,t.streak,g.x,g.y,n);
        require(n>=0 && n<=capacity);
        if constexpr(IO::reading) g.gates.resize(n);
        for (auto& z:g.gates) io(z.a,z.b);
        require(g.valid() && t.key==g.signature());
    }
}

void write35(Lab& w,const string& path) {
    Save a;
    archive35(w,a);
    auto data=a.stream.str();
    ofstream out(path+".tmp",ios::binary);
    out.exceptions(ios::badbit|ios::failbit);
    out<<"INVENT35 "<<checksum34(data)<<'\n'<<data;
    out.close();
    filesystem::rename(path+".tmp",path);
}
void read35(Lab& w,const string& path) {
    ifstream in(path,ios::binary);
    string tag;
    uint64_t expected;
    require(bool(in>>tag>>expected) && tag=="INVENT35" && in.get()=='\n');
    string data((istreambuf_iterator<char>(in)),{});
    require(checksum34(data)==expected);
    Load a{istringstream(data)};
    archive35(w,a);
    a.stream>>ws;
    require(a.stream.eof());
}

// Freeze the interface intervention for everyone, including newborns.
// All other social and developmental mechanisms continue to operate.
void trials35(Lab& original,const Circuit& champion) {
    Save a;
    archive35(original,a);
    string state=a.stream.str();
    for (int climate=0;climate<2;++climate) {
        for (int m=-4;m<36;++m) {
            Lab w(original.seed,Compose);
            Load b{istringstream(state)};
            archive35(w,b);
            mt19937 terrain(w.seed+19000000+climate*1000000);
            w.h.rain.seed(terrain());
            for (int p=0;p<area;++p) {
                w.terrain[p]={};
                w.h.wear[p]=terrain()%12;
                for (auto& stock:w.h.food)
                    stock[p]=climate ? (terrain()%8==0 ? 32 : 0) : terrain()%7;
            }
            w.intervention=m==-4 ? 0 : m==-3 ? 1 : m==-2 ? 2 : 3;
            if (m==-1) w.transplant=champion;
            if (m>=0) {
                w.transplant.x=m/6;
                w.transplant.y=m%6;
            }
            w.until(w.now+64*scale);
            cout<<w.seed<<','<<climate<<','<<m<<','<<w.live.size()<<','<<w.created-original.created
                <<','<<w.actions-original.actions<<','<<w.attempts-original.attempts
                <<','<<w.transfers-original.transfers<<','<<w.earned-original.earned<<'\n';
        }
    }
}
} // namespace invention
