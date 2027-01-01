// A hereditary circuit machine. Only the four input terminals and two
// address lines are fixed. No truth-table score enters the event loop.
#define FRONTIER_TEST
#include "frontier.cpp"

namespace invention {
using namespace frontier;
constexpr int ports=6, capacity=48;
enum Experiment { Compose, Wires, Vertical, Disconnected, Scramble, OneGate, TwoGates, Experiments };
struct Gate { int a,b; };
struct Circuit {
    vector<Gate> gates;
    int x=4,y=4;
    int evaluate(int mask) const {
        int value[ports+capacity]={mask&1,(mask>>1)&1,(mask>>2)&1,(mask>>3)&1,0,1};
        int k=ports;
        for (auto g:gates) value[k++]=1-(value[g.a]&value[g.b]);
        return value[x]+2*value[y];
    }
    uint32_t signature() const {
        uint32_t key=0;
        for (int m=0;m<16;++m) key|=uint32_t(evaluate(m))<<(2*m);
        return key;
    }
    bool valid() const {
        int k=ports;
        for (auto g:gates) {
            if (min(g.a,g.b)<0 || max(g.a,g.b)>=k) return false;
            ++k;
        }
        return gates.size()<=capacity && min(x,y)>=0 && max(x,y)<k;
    }
    // Substitute an existing terminal or splice a new gate before a sink.
    int& sink(int i) {
        if (i<2) return i ? y : x;
        return i%2 ? gates[i/2-1].b : gates[i/2-1].a;
    }
    void edit(mt19937& rng,int limit) {
        int n=gates.size(),kind=rng()%10;
        int target=rng()%(2*n+2);
        int k=target<2 ? n : target/2-1;
        if (kind<4 && n<limit) {
            int old=sink(target);
            Gate g{old,int(rng()%(ports+k))};
            for (int i=0;i<2*n+2;++i) if (sink(i)>=ports+k) ++sink(i);
            sink(target)=ports+k;
            gates.insert(gates.begin()+k,g);
        } else if (kind==4 && n) {
            int j=rng()%n,repl=gates[j].a;
            for (int i=0;i<2*n+2;++i) {
                int& z=sink(i);
                if (z==ports+j) z=repl;
                else if (z>ports+j) --z;
            }
            gates.erase(gates.begin()+j);
        } else sink(target)=rng()%(ports+k);
    }
    // Copy only the donor subgraph needed by one output. Preserve aliases.
    int import(const Circuit& donor,int index,array<int,ports+capacity>& mapping) {
        if (index<ports) return index;
        if (mapping[index]>=0) return mapping[index];
        auto g=donor.gates[index-ports];
        int a=import(donor,g.a,mapping);
        int b=import(donor,g.b,mapping);
        gates.push_back({a,b});
        return mapping[index]=ports+int(gates.size())-1;
    }
    bool splice(const Circuit& donor,mt19937& rng,int limit) {
        size_t previous=gates.size();
        array<int,ports+capacity> mapping;
        mapping.fill(-1);
        int z=import(donor,rng()%2 ? donor.x : donor.y,mapping);
        if (int(gates.size())>limit || gates.size()==previous) {
            gates.resize(previous);
            return false;
        }
        sink(rng()%2)=z;
        return true;
    }
};

struct Tool {
    Circuit code;
    uint32_t key=0;
    int origin=0,streak=0;
};
struct Lab : Universe {
    int experiment;
    mt19937 editing,noise;
    map<int,Tool> tools;
    long long attempts=0,transfers=0,imports=0,changed=0;
    int intervention=0;
    Circuit transplant;
    ostream* ancestry=nullptr;
    Lab(int s,int e):Universe(s,frontier::Full),experiment(e),editing(s+13000000),noise(s+14000000) {
        for (auto& pair:live) {
            Tool& t=tools[pair.first];
            t.code.x=editing()%ports;
            t.code.y=editing()%ports;
            t.key=t.code.signature();
            t.origin=pair.first;
        }
    }
    void newborn(lives::Individual& a) override {
        Universe::newborn(a);
        auto& parent=tools.at(a.id);
        auto& t=tools[created];
        t=parent;
        int limit=experiment==Wires ? 0 : experiment==OneGate ? 1 : experiment==TwoGates ? 2 : capacity;
        int donor=0;
        if (editing()%16<unsigned(brains.at(a.id).rate)) {
            if (experiment!=Vertical && editing()%5==0) {
                const auto& group=sites[a.pos];
                int id=group[editing()%group.size()];
                if (id!=a.id && id!=created && t.code.splice(tools.at(id).code,editing,limit)) {
                    donor=id;
                    ++imports;
                }
            }
            if (!donor) t.code.edit(editing,limit);
            require(t.code.valid());
            t.key=t.code.signature();
        }
        if (t.key!=parent.key) {
            t.origin=created;
            t.streak=0;
            ++changed;
        } else ++t.streak;
        if (ancestry) *ancestry<<now<<','<<created<<','<<a.id<<','<<donor<<','<<t.key
                               <<','<<t.origin<<','<<t.streak<<','<<t.code.gates.size()<<'\n';
    }
    void remains(lives::Individual& a) override {
        tools.erase(a.id);
        Universe::remains(a);
    }
    virtual int route(lives::Individual& a,int mask) { return tools.at(a.id).code.evaluate(mask); }
    void encounter(lives::Individual& a,int command,int moved) override {
        Universe::encounter(a,command,moved);
        if (experiment==Disconnected || intervention==1) return;
        int& reserve=a.body.cell[a.strongest()].energy;
        if (reserve<=4) return;
        int p=a.pos,r=a.genes.affinity>=2 ? 0 : 1;
        if (h.food[r][p]>=4) return;
        int mask=0;
        for (int d=0;d<4;++d) mask|=(h.food[r][step(p,d)]>0)<<d;
        if (experiment==Scramble || intervention==2) mask=noise()%16;
        int dir=route(a,mask);
        if (intervention==3) dir=transplant.evaluate(mask);
        int q=step(p,dir);
        reserve-=4;
        spent+=4;
        ++attempts;
        int amount=min(3,h.food[r][q]);
        h.food[r][q]-=amount;
        h.food[r][p]+=amount;
        transfers+=amount;
    }
    void sample(ostream& out) const {
        long long energy=0;
        for (auto& pair:live) energy+=pair.second->body.energy();
        require(tools.size()==live.size() && energy+land::total(remainsAt)==N*initialEnergy+earned-spent);
        out<<seed<<','<<experiment<<','<<now/scale<<','<<live.size()<<','<<created-N<<','<<deaths
           <<','<<actions<<','<<attempts<<','<<transfers<<','<<imports<<','<<changed;
        map<uint32_t,pair<int,int>> counts;
        for (auto& pair:tools) {
            const auto& t=pair.second;
            auto& count=counts[t.key];
            ++count.first;
            count.second=max(count.second,t.streak);
        }
        for (auto& pair:counts) out<<','<<pair.first<<':'<<pair.second.first<<':'<<pair.second.second;
        out<<'\n';
    }
    void circuits(ostream& out) const {
        for (auto& [id,t]:tools) {
            out<<seed<<','<<id<<','<<t.origin<<','<<t.streak<<','<<t.key<<','<<t.code.x<<','<<t.code.y;
            for (auto g:t.code.gates) out<<','<<g.a<<','<<g.b;
            out<<'\n';
        }
    }
};
} // namespace invention
#include "invention_cli.hpp"
