namespace lexicon {
template<class IO> void archive39(World39& w,IO& io) {
    archive38(w,io);
    int d=w.treatment;
    io(d,w.voice);
    require(d==w.treatment);
    for (auto& x:w.stats) io(x);
    auto table=[&](auto& a){for (auto& row:a) for (auto& x:row) io(x);};
    table(w.distribution);
    auto phrase=[&](Utterance& u){io(u.word,u.origin,u.depth);};
    for (auto& t:w.traces) {
        phrase(t.phrase);
        io(t.hand,t.writer,t.time);
    }
    if constexpr(IO::reading) w.minds.clear();
    for (auto& pair:w.live) {
        auto& g=w.minds[pair.first];
        io(g.talk,g.copy,g.query,g.response);
        for (auto& u:g.usage) phrase(u);
        for (auto& u:g.alternative) phrase(u);
        table(g.heard);
        table(g.context);
    }
}
void write39(World39& w,const string& path) {
    Save a;
    archive39(w,a);
    auto data=a.stream.str();
    ofstream out(path+".tmp",ios::binary);
    out.exceptions(ios::badbit|ios::failbit);
    out<<"LEXICON39 "<<checksum34(data)<<'\n'<<data;
    out.close();
    filesystem::rename(path+".tmp",path);
}
void read39(World39& w,const string& path) {
    ifstream in(path,ios::binary);
    string tag;
    uint64_t expected;
    require(bool(in>>tag>>expected) && tag=="LEXICON39" && in.get()=='\n');
    string data((istreambuf_iterator<char>(in)),{});
    require(checksum34(data)==expected);
    Load a{istringstream(data)};
    archive39(w,a);
    a.stream>>ws;
    require(a.stream.eof());
}

void fork39(int seed) {
    World39 original(seed,Open39);
    original.advance37(204800);
    Save saved;
    archive39(original,saved);
    for (int k=0;k<4;++k) {
        World39 w(seed,Open39);
        Load state{istringstream(saved.stream.str())};
        archive39(w,state);
        for (auto& pair:w.minds) {
            auto& l=pair.second;
            if (k==1) l.heard={};
            if (k==2) rotate(l.heard.begin(),l.heard.begin()+1,l.heard.end());
            if (k==3) {
                l.usage={};
                l.alternative={};
            }
        }
        for (int t:{2048,2052,2064,2112,2176,2560,4096}) {
            w.advance37(t*scale);
            cout<<k<<',';
            w.census39(cout);
        }
    }
}
}
