// Variable recurrent controllers coupled to v33's asynchronous bodies.
#define SOCIAL_TEST
#include "relations.cpp"
#include <sstream>
#include <filesystem>
#include <fstream>

namespace frontier {
using namespace social;
enum Design34 { Full, FixedLength, StaticWeights, Deaf, NoWorks, NoWires,
                FixedRate, Quiet, Designs34 };
constexpr int maxNodes=64, channels=4;
struct Node {
    int sensor, wire, weight, bias, plastic, motor;
    int activity=0, learned=0;
};
struct Brain {
    vector<Node> nodes;
    int rate=4, innovation=0, previous=256, output=0;
};
struct Patch {
    int structure=0, builder=0;
    array<int,channels> signal{}, sender{};
};
struct Innovation {
    int born, parent, length, carriers=1, descendants=0, kind;
};
struct Counters {
    long long insertions=0,deletions=0,point=0,updates=0,broadcasts=0,heard=0,
        builds=0,converted=0,legacy=0,steers=0,retained=0,signalEffects=0,learnEffects=0;
};
struct Universe : CommunityWorld {
    int design,serial=0;
    mt19937 genesis;
    map<int,Brain> brains;
    map<int,Innovation> innovations;
    array<Patch,area> terrain{};
    Counters stats;
    ostream* ledger=nullptr;

    Node randomNode() {
        return {int(genesis()%16),int(genesis()%maxNodes),int(genesis()%7)-3,
                int(genesis()%7)-3,int(genesis()%3)-1,int(genesis()%12)};
    }
    Universe(int s,int d):CommunityWorld(s,Community),design(d),genesis(s+11000000) {
        for (auto& entry:live) {
            auto& b=brains[entry.first];
            for (int k=0;k<6;++k) b.nodes.push_back(randomNode());
        }
    }
    void weather() override {
        CommunityWorld::weather();
        for (int p=0;p<area;++p) {
            auto& x=terrain[p];
            for (auto& v:x.signal) if (v) --v;
            if (!x.structure || design==NoWorks) continue;
            // A built patch redirects existing food. No free energy.
            int r=x.structure>0 ? 0 : 1;
            if (h.food[1-r][p] && h.food[r][p]<32) {
                --h.food[1-r][p];
                ++h.food[r][p];
                ++stats.converted;
                stats.legacy+=!live.count(x.builder);
            }
            if (day%8==0) x.structure+=r ? 1 : -1;
        }
    }
    void mutate(Brain& b,int parent) {
        if (int(genesis()%16)>=(design==FixedRate ? 4 : b.rate)) return;
        auto& v=b.nodes;
        int k=genesis()%v.size(),op=genesis()%8;
        if (design!=FixedLength && ((op<2 && v.size()<maxNodes) || (op==2 && v.size()>1))) {
            if (op==2) {
                v.erase(v.begin()+k);
                ++stats.deletions;
            } else {
                Node next=op ? v[k] : randomNode();
                v.insert(v.begin()+k,next);
                ++stats.insertions;
            }
            int prior=b.innovation;
            b.innovation=++serial;
            innovations.emplace(serial,Innovation{now,prior,int(v.size()),1,0,op});
            if (ledger) *ledger<<now<<','<<serial<<','<<prior<<','<<parent<<','<<created
                              <<','<<op<<','<<v.size()<<'\n';
        } else {
            auto& n=v[k];
            Node z=randomNode();
            switch (genesis()%7) {
                case 0:n.sensor=z.sensor;break;
                case 1:n.wire=z.wire;break;
                case 2:n.weight=z.weight;break;
                case 3:n.bias=z.bias;break;
                case 4:n.plastic=z.plastic;break;
                case 5:n.motor=z.motor;break;
                default:if (design!=FixedRate) b.rate=1+genesis()%12;
            }
            ++stats.point;
        }
    }
    void newborn(lives::Individual& a) override {
        CommunityWorld::newborn(a);
        auto& b=brains[created];
        b=brains.at(a.id);
        int old=b.innovation;
        b.previous=initialEnergy;
        b.output=0;
        for (auto& n:b.nodes) n.learned=n.activity=0;
        mutate(b,a.id);
        if (old && old==b.innovation) {
            auto& i=innovations.at(old);
            ++i.carriers;
            if (++i.descendants==10) ++stats.retained;
        }
    }
    void remains(lives::Individual& a) override {
        int id=brains.at(a.id).innovation;
        if (id && !--innovations.at(id).carriers) innovations.erase(id);
        brains.erase(a.id);
        CommunityWorld::remains(a);
    }
    int orient(lives::Individual& a,int command) override {
        int base=CommunityWorld::orient(a,command);
        auto& b=brains.at(a.id);
        auto& v=b.nodes;
        int p=a.pos,energy=a.body.energy();
        auto& x=terrain[p];
        array<int,16> in{};
        in[0]=1;
        in[1]=energy>256;
        in[2]=h.occupants[p]>1;
        in[3]=h.wear[p]>7;
        in[4]=h.food[0][p]>h.food[1][p];
        in[5]=a.body.choice;
        in[6]=x.structure>0;
        in[7]=x.structure<0;
        for (int j=0;j<4;++j) {
            int q=step(p,j);
            in[8+j]=h.food[0][q]+h.food[1][q]>h.food[0][p]+h.food[1][p];
            in[12+j]=design!=Deaf && x.signal[j] && x.sender[j]!=a.id;
        }
        array<int,maxNodes> next{};
        int normal=0,muted=0,fixed=0;
        bool received=false;
        for (size_t i=0;i<v.size();++i) {
            auto& n=v[i];
            int source=design!=NoWires && v[n.wire%v.size()].activity;
            int input=3*in[n.sensor];
            int z=n.bias+source*n.weight;
            int value=z+source*n.learned;
            int mask=1<<n.motor;
            if (input+value>0) { normal|=mask; next[i]=1; }
            if ((n.sensor<12 ? input : 0)+value>0) muted|=mask;
            if (input+z>0) fixed|=mask;
            received|=n.sensor>=12 && input;
            if (design!=StaticWeights && source && n.activity && energy!=b.previous) {
                int change=n.plastic*(energy>b.previous ? 1 : -1);
                int w=clamp(n.learned+change,-4,4);
                stats.updates+=w!=n.learned;
                n.learned=w;
            }
        }
        stats.heard+=received;
        stats.signalEffects+=normal!=muted;
        stats.learnEffects+=normal!=fixed;
        for (size_t i=0;i<v.size();++i) v[i].activity=next[i];
        b.previous=energy;
        b.output=normal;
        if (normal&15) {
            int direction=low(normal&15);
            int result=1+direction+4*bit(normal,4);
            stats.steers+=result!=base;
            if (result!=base) copied=-1;
            return result;
        }
        return bit(normal,11) ? 0 : base;
    }
    void encounter(lives::Individual& a,int command,int moved) override {
        CommunityWorld::encounter(a,command,moved);
        auto& b=brains.at(a.id);
        auto& x=terrain[a.pos];
        int& e=a.body.cell[a.strongest()].energy;
        auto pay=[&](int cost) {
            if (e<=cost) return false;
            e-=cost;
            spent+=cost;
            return true;
        };
        if (design!=Quiet) for (int j=0;j<4;++j) if (bit(b.output,5+j) && pay(2)) {
            x.sender[j]=a.id;
            x.signal[j]=4;
            ++stats.broadcasts;
        }
        int dir=bit(b.output,9)-bit(b.output,10);
        if (dir && design!=NoWorks && abs(x.structure+dir)<=12 && pay(12)) {
            x.structure+=dir;
            x.builder=a.id;
            ++stats.builds;
        }
    }
    void census34(ostream& out) const {
        long long energy=0,nodes=0,rate=0,plastic=0;
        int a=0,b=0,built=0,largest=0;
        set<int> lengths;
        for (auto& [id,ptr]:live) {
            const auto& g=brains.at(id);
            energy+=ptr->body.energy();
            nodes+=g.nodes.size();
            lengths.insert(g.nodes.size());
            rate+=g.rate;
            a+=ptr->genes.affinity==4;
            b+=ptr->genes.affinity==0;
            for (auto& n:g.nodes) plastic+=n.learned!=0;
        }
        for (auto& pair:innovations) largest=max(largest,pair.second.carriers);
        for (auto& x:terrain) built+=x.structure!=0;
        require(live.size()==brains.size() && energy+land::total(remainsAt)==N*initialEnergy+earned-spent);
        out<<seed<<','<<design<<','<<now/scale<<','<<live.size()<<','<<created-N<<','<<deaths
           <<','<<deepest<<','<<actions<<','<<nodes<<','<<lengths.size()<<','<<rate<<','<<plastic
           <<','<<stats.insertions<<','<<stats.deletions<<','<<stats.point<<','<<stats.retained
           <<','<<innovations.size()<<','<<largest<<','<<stats.updates<<','<<stats.broadcasts
           <<','<<stats.heard<<','<<stats.signalEffects<<','<<stats.learnEffects<<','<<stats.builds
           <<','<<stats.converted<<','<<stats.legacy<<','<<built<<','<<stats.steers<<','<<a<<','<<b
           <<','<<c.kills<<','<<c.gifts<<','<<c.trades<<'\n';
    }
};
} // namespace frontier
#include "frontier_cli.hpp"
