// A signal can influence a transaction only through the listener's learned
// prediction. The speaker sees its own hand, the listener sees it on reveal.
#define POLITY_TEST
#include "polity.cpp"

namespace lexicon {
using namespace polity;
enum Treatment { Open39, Classic, Silent, Frozen, Noise, Single, Ephemeral, Private, Count39 };
struct Utterance {
    int word=-1,origin=0,depth=0;
};
struct Trace39 {
    Utterance phrase;
    int hand=0,writer=0,time=0;
};
using Counts=array<int,4>;
struct Listener {
    array<Utterance,4> usage{},alternative{};
    array<Counts,16> heard{};
    array<Counts,8> context{};
    int talk=0,copy=0,query=0,response=0;
};
int predict(const Counts& counts,int prior=-1) {
    int best=*max_element(counts.begin(),counts.end());
    if (!best || (prior>=0 && counts[prior]==best)) return prior;
    return int(find(counts.begin(),counts.end(),best)-counts.begin());
}
struct World39 : World38 {
    int treatment;
    mt19937 voice;
    map<int,Listener> minds;
    array<Trace39,area> traces{};
    array<long long,20> stats{};
    array<Counts,64> distribution{};
    ostream* speech=nullptr;
    World39(int s,int d):World38(s,Enabled),treatment(d),voice(s+39000000) {
        for (auto& pair:live) {
            auto& g=minds[pair.first];
            g.talk=voice()%16; g.copy=voice()%16;
            g.query=voice()%16; g.response=voice()%16;
        }
    }
    void newborn(lives::Individual& a) override {
        World38::newborn(a);
        auto& g=minds[created];
        auto& h=minds.at(a.id);
        g.talk=h.talk; g.copy=h.copy; g.query=h.query; g.response=h.response;
        if (voice()%4==0) {
            int* traits[]={&g.talk,&g.copy,&g.query,&g.response};
            *traits[voice()%4]^=1<<(voice()%4);
        }
    }
    void remains(lives::Individual& a) override {
        minds.erase(a.id);
        World38::remains(a);
    }
    void learn(Listener& l,int hand,Utterance u,int coin) {
        if (treatment==Frozen) return;
        ++l.heard[u.word][hand];
        auto& current=l.usage[hand];
        if (treatment!=Private && bit(l.copy,hand) && current.word!=u.word && coin%3==0) {
            l.alternative[hand]=current;
            ++u.depth;
            current=u;
            ++stats[11];
        }
    }
    bool signal38(int id,int j,bool consent,bool fallback) override {
        if (treatment==Classic) return fallback;
        ++stats[0];
        auto& a=agents.at(id);
        auto& b=agents.at(j);
        auto& l=minds.at(id);
        auto& s=minds.at(j);
        int p=live.at(id)->pos;
        auto& trace=traces[p];
        int hand=int(consent)+2*(b.token.id!=0);
        bool same=a.mark==b.mark,good=a.previous==j && a.opinion>0;
        int key=same+2*good+4*(a.token.id!=0);
        // Fixed draw schedule across communication treatments.
        int coin=voice()%3,read=voice()%4,novel=voice()%16,noise=voice()%16;
        int second=voice()%16,write=voice()%8,imitate=voice()%3;
        if (treatment!=Ephemeral && treatment!=Silent && treatment!=Frozen &&
            !read && trace.writer && trace.writer!=id && now-trace.time<=6400) {
            learn(l,trace.hand,trace.phrase,coin);
            ++stats[12];
            stats[13]+=!live.count(trace.writer);
        }
        int prior=predict(l.context[key]);
        int guess=prior,first=prior,word=-1,reply=-1;
        auto& u=s.usage[hand];
        if (treatment!=Silent && bit(s.talk,hand)) {
            if (u.word<0) {
                u={novel,j,0};
                ++stats[1];
            }
            word=treatment==Noise?noise:u.word;
            first=guess=predict(l.heard[word],prior);
            auto& alt=s.alternative[hand];
            if (treatment!=Single && bit(l.query,key%4) &&
                (guess!=prior || accumulate(l.heard[word].begin(),l.heard[word].end(),0)<2)) {
                ++stats[5];
                if (alt.word>=0) {
                    reply=treatment==Noise?second:alt.word;
                    auto joint=l.heard[word];
                    for (int k=0;k<4;++k) joint[k]+=l.heard[reply][k];
                    guess=predict(joint,prior);
                    ++stats[6];
                    stats[7]+=first!=hand && guess==hand;
                    stats[8]+=first==hand && guess!=hand;
                }
            }
            ++stats[2];
            stats[3]+=prior==hand;
            stats[4]+=guess==hand;
            stats[14]+=u.depth>=2 && !live.count(u.origin);
            stats[15]+=u.depth>0;
            stats[16]=max(stats[16],(long long)u.depth);
            int region=(p%12>=6)+2*(p>=72);
            ++distribution[region*16+word][hand];
        }
        auto response=[&](int h){return h>=0 && bit(l.response,h);};
        bool answer=response(guess);
        bool flip=vote(a.rule,same,good,answer)!=vote(a.rule,same,good,response(prior));
        stats[9]+=flip;
        stats[10]+=word>=0 && prior>=0;
        stats[17]+=word>=0 && guess>=0;
        stats[18]+=word>=0 && first==hand;
        stats[19]+=word>=0 && guess!=prior;
        if (speech) *speech<<now<<','<<p<<','<<j<<','<<id<<','<<key<<','<<word<<','<<reply
            <<','<<prior<<','<<first<<','<<guess<<','<<hand<<','<<flip<<','<<u.origin<<','<<u.depth<<'\n';
        // Reveal after fixing the answer. Neither partner gets a score.
        ++l.context[key][hand];
        if (word>=0) {
            Utterance heard{word,u.origin,u.depth};
            learn(l,hand,heard,imitate);
            if (!write && treatment!=Ephemeral) trace={heard,hand,j,now};
        }
        return answer;
    }
    void census39(ostream& out) const {
        ostringstream check;
        census38(check);
        require(minds.size()==live.size());
        out<<seed<<','<<treatment<<','<<now/scale<<','<<live.size()<<','<<created-N
           <<','<<m.trades<<','<<m.loans<<','<<stat.shared;
        for (auto x:stats) out<<','<<x;
        for (auto& row:distribution) for (int v:row) out<<','<<v;
        out<<'\n';
    }
};
}
#include "lexicon_cli.hpp"
