// Fixed-point event time. No cohort replacement or population target.
#define LAND_TEST
#include "landscape.cpp"
#include <queue>
#include <map>
#include <memory>
#include <set>

namespace lives {
using namespace morph;
using land::area;
using land::step;
using land::Grid;
constexpr int scale=100, birthFee=64, endTime=4096;
enum Arm32 { Open, Sterile, Clone, Disperse, Generalist, FixedBody, Still, Famine, Arms32 };

struct Traits {
    DNA dna;
    int affinity, threshold, gates;
    void mutate(mt19937& rng) {
        if (rng()%5) return;
        int k=rng()%(Fields+3);
        if (k==Fields) affinity=(affinity+1+rng()%4)%5;
        else if (k==Fields+1) threshold=(threshold+1+rng()%8)%9;
        else if (k==Fields+2) gates^=1<<(rng()%4);
        else {
            auto& v=dna[rng()%kinds][k];
            v=(v+1+rng()%(limits[k]-1))%limits[k];
        }
    }
};

struct Individual {
    Traits genes;
    Body body;
    int id, root, depth, born, pos;
    Individual(Traits g,int n,int family,int level,int t,int p,int arm):
        genes(g),body(genes.dna,arm==FixedBody ? Solitary : FullBody),
        id(n),root(family),depth(level),born(t),pos(p) {}
    Individual(const Individual&)=delete; // Body borrows the resident genome.
    int strongest() const {
        int best=low(body.alive);
        for (int mask=body.alive;mask;mask&=mask-1) {
            int i=low(mask);
            if (body.cell[i].energy>body.cell[best].energy) best=i;
        }
        return best;
    }
};

struct Habitat {
    Grid food[2]{}, wear{}, occupants{};
    mt19937 rain;
    explicit Habitat(int seed): rain(seed+9000000) {
        for (int p=0;p<area;++p) food[0][p]=food[1][p]=12;
    }
    void grow(int day,int arm,int flip=0) {
        if (arm==Famine) return;
        for (int p=0;p<area;++p) {
            unsigned r=rain();
            int x=p%12/3,y=p/12/3;
            if (wear[p] && int(r%16)<2+4*((3*x+y)%4)) --wear[p];
            if (int((r>>8)%16)<wear[p]) continue;
            int resource=(x+y+flip+int((r>>16)%8==0))%2;
            auto& stock=food[resource][p];
            stock=min(32,stock+1+int((day/8+x+y)%2==0));
        }
    }
};

using Event=pair<int,int>;
struct Ecosystem {
    int seed,arm,now=0,day=0,last=0;
    int created=0,deaths=0,deepest=0,peak=0,changes=0;
    long long actions=0,moves=0,contacts=0,earned=0,spent=0;
    long long diet[5][2]{};
    Habitat h;
    mt19937 placement,clock,variation;
    map<int,unique_ptr<Individual>> live;
    priority_queue<Event,vector<Event>,greater<Event>> queue;
    ostream* history;
    Day cue{0,{0,0}};

    Ecosystem(int s,int a,ostream* log=nullptr):
        seed(s),arm(a),h(s),placement(s+2000000),clock(s+3000000),
        variation(s+4000000),history(log) {
        Run founders(s,FullBody);
        mt19937 traits(s+5000000);
        for (auto& dna:founders.pop) {
            Traits g{dna,int(traits()%5),int(traits()%9),1+int(traits()%15)};
            add(g,placement()%area,nullptr);
        }
    }
    void add(Traits g,int pos,const Individual* parent) {
        if (arm==Generalist) g.affinity=2;
        int id=++created;
        int depth=parent ? parent->depth+1 : 0;
        int family=parent ? parent->root : id;
        live[id]=make_unique<Individual>(g,id,family,depth,now,pos,arm);
        ++h.occupants[pos];
        peak=max(peak,int(live.size()));
        deepest=max(deepest,depth);
        queue.emplace(now+80+clock()%41,id);
        if (history) {
            *history<<now<<",B,"<<id<<','<<(parent ? parent->id : 0)<<','<<family
                    <<','<<depth<<','<<pos<<','<<(parent ? parent->pos : -1)
                    <<','<<g.affinity<<','<<g.threshold<<','<<g.gates;
            for (auto& gene:g.dna) for (int v:gene) *history<<','<<v;
            *history<<'\n';
        }
    }
    void bud(Individual& a,int meal) {
        auto& b=a.body;
        auto& g=a.genes;
        int key=b.choice+2*(meal>0);
        if (arm==Sterile || !bit(g.gates,key)) return;
        auto& donor=b.cell[a.strongest()];
        if (donor.energy<448+64*g.threshold) return;
        donor.energy-=initialEnergy+birthFee;
        spent+=birthFee;
        Traits child=g;
        if (arm!=Clone) child.mutate(variation);
        if (arm==Generalist) child.affinity=2;
        changes+=child.dna!=g.dna || child.affinity!=g.affinity ||
                 child.threshold!=g.threshold || child.gates!=g.gates;
        int p=arm==Disperse ? int(placement()%area) : step(a.pos,placement()%4);
        add(child,p,&a);
    }
    // Optional environment hooks. The original lifetime experiment uses
    // the defaults and retains its exact event and random streams.
    virtual ~Ecosystem()=default;
    virtual int orient(Individual&,int command) { return command; }
    virtual void encounter(Individual&,int,int) {}
    virtual void remains(Individual&) {}
    virtual void newborn(Individual&) {}
    virtual void weather() { h.grow(day,arm); }
    void act(Individual& a) {
        ++actions;
        auto& b=a.body;
        auto& driver=b.cell[a.strongest()];
        int command=orient(a,a.genes.dna[driver.type][Probe]);
        int start=a.pos,p=a.pos,q=command ? step(p,(command-1)%4) : p;
        int pref=a.genes.affinity;
        auto sense=[&](int site) {
            int value=pref*h.food[0][site]+(4-pref)*h.food[1][site];
            return (value>=16)+2*(h.occupants[site]>(site==p));
        };
        cue.route[0]=sense(p);
        cue.route[1]=sense(q);
        b.vote(cue,0);
        if (arm!=Still && command && b.choice==(command-1)/4 && driver.energy>12) {
            --h.occupants[p];
            ++h.occupants[q];
            p=a.pos=q;
            driver.energy-=12;
            spent+=12;
            ++moves;
        }
        encounter(a,command,p!=start);
        contacts+=h.occupants[p]>1;
        h.wear[p]=min(15,h.wear[p]+1);
        int meal=0;
        for (int r=0;r<2;++r) {
            int weight=r ? 4-pref : pref;
            int take=min(h.food[r][p],weight*2);
            h.food[r][p]-=take;
            diet[pref][r]+=take;
            meal+=take*weight;
        }
        // Each raw portion yields weight * 8 ticks, with fractional meal
        // units discarded. Feeding and cell development reuse v30.
        meal/=4;
        earned+=meal*32;
        int before=b.costs;
        int age=(now-a.born)/scale;
        for (int mask=b.alive;mask;mask&=mask-1) {
            auto& c=b.cell[low(mask)];
            int fee=min(c.energy,6+age/8);
            c.energy-=fee;
            spent+=fee;
        }
        b.feed(meal);
        spent+=b.costs-before;
        // Age-dependent mortality applies after feeding to every individual.
        if (!b.alive || int(clock()%100000)<min(100000LL,1LL*age*age/2)) {
            remains(a);
            spent+=b.energy();
            if (history) *history<<now<<",D,"<<a.id<<','<<a.pos<<'\n';
            --h.occupants[p];
            ++deaths;
            live.erase(a.id);
            return;
        }
        int previous=created;
        bud(a,meal);
        if (created!=previous) newborn(a);
        queue.emplace(now+80+clock()%41,a.id);
    }
    void until(int time) {
        require(time>=now && time<=100000000);
        while (!queue.empty() && queue.top().first<=time) {
            auto [t,id]=queue.top();
            queue.pop();
            if (!live.count(id)) continue; // An encounter may have killed a queued actor.
            while ((day+1)*scale<=t) { ++day; weather(); }
            now=last=t;
            act(*live.at(id));
        }
        now=time;
    }
    void snapshot(ostream& out) const {
        set<int> families;
        long long energy=0;
        int oldest=0,youngest=now,depth=0;
        array<int,5> types{};
        for (auto& entry:live) {
            auto& a=*entry.second;
            families.insert(a.root);
            energy+=a.body.energy();
            oldest=max(oldest,now-a.born);
            youngest=min(youngest,now-a.born);
            depth=max(depth,a.depth);
            ++types[a.genes.affinity];
        }
        require(energy==N*initialEnergy+earned-spent);
        out<<seed<<','<<arm<<','<<now<<','<<live.size()<<','<<peak<<','<<created-N
           <<','<<deaths<<','<<changes<<','<<families.size()<<','<<depth<<','<<deepest
           <<','<<oldest<<','<<(live.empty()?0:youngest)<<','<<last<<','<<actions
           <<','<<moves<<','<<contacts<<','<<energy<<','<<earned<<','<<spent;
        for (int n:types) out<<','<<n;
        for (auto& pair:diet) for (auto x:pair) out<<','<<x;
        out<<'\n';
    }
};
} // namespace lives

#ifndef LIVES_TEST
int main(int argc,char** argv) try {
    using namespace lives;
    require(argc>=4);
    int arm=number(argv[2],0,Arms32-1);
    if (string(argv[1])=="long" && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{221000,222000}) for (int i=shard;i<24;i+=4) {
            Ecosystem w(base+i,arm);
            for (int t=512;t<=32768;t+=512) {
                w.until(t*scale);
                w.snapshot(cout);
            }
        }
    } else
    if (string(argv[1])=="batch" && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{221000,222000}) for (int i=shard;i<24;i+=4) {
            Ecosystem w(base+i,arm);
            for (int t:{32,256,1024,endTime}) {
                w.until(t*scale);
                w.snapshot(cout);
            }
        }
    } else if (argc==5 && (string(argv[1])=="run" || string(argv[1])=="trace")) {
        bool log=string(argv[1])=="trace";
        Ecosystem w(number(argv[3],1,1000000),arm,log ? &cout : nullptr);
        w.until(number(argv[4],0,1000000)*scale);
        w.snapshot(log ? cerr : cout);
    } else throw runtime_error("expected long/batch ARM SHARD or run/trace ARM SEED TIME");
} catch (const exception& e) {
    cerr<<e.what()<<'\n';
    return 1;
}
#endif
