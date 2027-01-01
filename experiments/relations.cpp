// Local interactions in the asynchronous lifetime engine.
#define LIVES_TEST
#include "lifetimes.cpp"

namespace social {
using namespace lives;
enum Mode { Community, Isolated, Peace, NoGift, NoTrade, NoRemains, Masked,
            NoFollow, StableFood, Frozen, Modes };
enum Action { Ignore, Give, Raid, Offer };
struct Policy {
    int tag, force, guard, follow, recycle;
    array<int,8> rules;
    int parent=0, lastPartner=0, heading=-1;
    void change(mt19937& rng) {
        int k=rng()%13;
        if (k==0) tag^=1<<(rng()%4);
        else if (k==1) force=(force+1+rng()%3)%4;
        else if (k==2) guard=(guard+1+rng()%3)%4;
        else if (k==3) follow^=1<<(rng()%2);
        else if (k==4) recycle^=1;
        else rules[k-5]=(rules[k-5]+1+rng()%3)%4;
    }
};

struct Totals {
    long long meetings=0, kin=0, matched=0, relatedMatch=0, repeats=0,
        gifts=0, kinGifts=0, raids=0, blocked=0, stolen=0, kills=0,
        trades=0, tradeGain=0, following=0, copiedSteps=0, scavenged=0,
        deposited=0, decayed=0, mutual=0;
};

// Expected penetration of an attack, in sixteenths.
int penetration(int force,int guard) { return clamp(8+4*(force-guard),1,15); }

struct CommunityWorld : Ecosystem {
    int mode, switchAt;
    mt19937 socialRng,partners,combat;
    map<int,Policy> plans;
    array<vector<int>,area> sites;
    Grid remainsAt{};
    Totals c;
    ostream* events;
    array<int,4> oldForce{},oldGuard{};
    int archived=0;
    int copied=-1;

    CommunityWorld(int s,int m,int at=0,ostream* log=nullptr):
        Ecosystem(s,Open),mode(m),switchAt(at),socialRng(s+6000000),
        partners(s+7000000),combat(s+8000000),events(log) {
        for (auto& [id,a]:live) {
            auto& g=plans[id];
            g.tag=socialRng()%16;
            g.force=socialRng()%4;
            g.guard=socialRng()%4;
            g.follow=socialRng()%4;
            g.recycle=socialRng()%2;
            for (int& v:g.rules) v=socialRng()%4;
            sites[a->pos].push_back(id);
            record('B',id,0,a->pos,initialEnergy);
        }
        archive();
    }
    int treatment() const { return now>=switchAt ? mode : Community; }
    void record(char type,int a,int b,int site,int value) {
        if (events) *events<<now<<','<<type<<','<<a<<','<<b<<','<<site<<','<<value<<'\n';
    }
    void weather() override {
        int flip=mode==StableFood && day*scale>=switchAt ? 0 : (day/512)%2;
        h.grow(day,arm,flip);
        for (int& v:remainsAt) if (v) {
            int loss=(v+15)/16;
            v-=loss;
            c.decayed+=loss;
            spent+=loss;
        }
    }
    void newborn(lives::Individual& a) override {
        Policy g=plans.at(a.id);
        g.parent=a.id;
        g.lastPartner=0;
        g.heading=-1;
        if (socialRng()%5==0 && treatment()!=Frozen) g.change(socialRng);
        plans[created]=g;
        int p=live.at(created)->pos;
        sites[p].push_back(created);
        record('B',created,a.id,p,initialEnergy);
    }
    void removeAt(int p,int id) {
        auto& v=sites[p];
        auto i=find(v.begin(),v.end(),id);
        require(i!=v.end());
        *i=v.back();
        v.pop_back();
    }
    void remains(lives::Individual& a) override {
        int amount=treatment()==NoRemains || treatment()==Isolated ? 0 : a.body.energy()/2;
        remainsAt[a.pos]+=amount;
        c.deposited+=amount;
        spent-=amount;
        record('D',a.id,0,a.pos,amount);
        removeAt(a.pos,a.id);
        plans.erase(a.id);
    }
    int other(const lives::Individual& a) {
        auto& v=sites[a.pos];
        if (v.size()<2) return 0;
        int id=v[partners()%(v.size()-1)];
        return id==a.id ? v.back() : id;
    }
    bool match(const Policy& g,const Policy& f) const {
        return treatment()!=Masked && g.tag==f.tag;
    }
    int orient(lives::Individual& a,int command) override {
        copied=-1;
        int modeNow=treatment();
        if (modeNow==Isolated || modeNow==NoFollow || !command) return command;
        int id=other(a);
        if (!id) return command;
        auto& g=plans.at(a.id);
        auto& f=plans.at(id);
        if (f.heading>=0 && bit(g.follow,match(g,f))) {
            ++c.following;
            copied=f.heading;
            return 1+copied+4*((command-1)/4);
        }
        return command;
    }
    void encounter(lives::Individual& a,int command,int moved) override {
        int p=a.pos,m=treatment();
        auto& g=plans.at(a.id);
        if (moved) {
            g.heading=(command-1)%4;
            removeAt(step(p,(g.heading+2)%4),a.id);
            sites[p].push_back(a.id);
            c.copiedSteps+=copied>=0;
            record('M',a.id,0,p,g.heading);
        }
        if (m==Isolated) return;
        int& reserve=a.body.cell[a.strongest()].energy;
        int maintenance=min(reserve-1,m==Peace ? 0 : g.guard);
        reserve-=maintenance;
        spent+=maintenance;
        if (g.recycle && m!=NoRemains && remainsAt[p]) {
            int amount=min(48,remainsAt[p]);
            reserve+=amount;
            remainsAt[p]-=amount;
            c.scavenged+=amount;
            record('S',a.id,0,p,amount);
        }
        int id=other(a);
        if (!id) return;
        auto& b=*live.at(id);
        auto& f=plans.at(id);
        bool kin=g.parent==id || f.parent==a.id || (g.parent && g.parent==f.parent);
        bool same=match(g,f);
        bool repeat=g.lastPartner==id;
        ++c.meetings;
        c.kin+=kin;
        c.matched+=same;
        c.relatedMatch+=kin && same;
        c.repeats+=repeat;
        int& theirs=b.body.cell[b.strongest()].energy;
        int action=g.rules[same+2*(reserve>theirs)+4*repeat];
        int reply=f.rules[same+2*(theirs>reserve)+4*(f.lastPartner==a.id)];
        g.lastPartner=id;
        f.lastPartner=a.id;
        if (action==Give && m!=NoGift && reserve>32) {
            reserve-=32;
            theirs+=32;
            ++c.gifts;
            c.kinGifts+=kin;
            record('G',a.id,id,p,32);
        } else if (action==Raid && m!=Peace && reserve>16) {
            int fee=4+4*g.force;
            reserve-=fee;
            spent+=fee;
            ++c.raids;
            if (int(combat()%16)>=penetration(g.force,f.guard)) {
                ++c.blocked;
                record('X',a.id,id,p,0);
                return;
            }
            int amount=min(theirs,32+32*g.force);
            theirs-=amount;
            reserve+=amount;
            c.stolen+=amount;
            record('R',a.id,id,p,amount);
            if (!b.body.energy()) {
                ++c.kills;
                ++deaths;
                --h.occupants[p];
                remains(b);
                live.erase(id);
            } else if (!theirs) {
                // A drained cell cannot receive the next meal as a dead inlet.
                int j=b.strongest();
                for (int k=0;k<morph::sites;++k) if (bit(b.body.alive,k) && !b.body.cell[k].energy) {
                    b.body.alive&=~(1<<k);
                    b.body.cell[k]={};
                }
                b.body.fired&=b.body.alive;
                for (auto& cell:b.body.cell) cell.links&=b.body.alive;
                b.body.inlet=j;
            }
        } else if (action==Offer && reply==Offer && m!=NoTrade) {
            ++c.mutual;
            // Each processes one local portion for the other. Material
            // and conversion efficiencies are identical to ordinary feeding.
            int r=a.genes.affinity>b.genes.affinity ? 0 : 1;
            int wa=r ? 4-a.genes.affinity : a.genes.affinity;
            int wb=r ? b.genes.affinity : 4-b.genes.affinity;
            if (wa<=1 || wb<=1 || !h.food[0][p] || !h.food[1][p]) return;
            --h.food[0][p];
            --h.food[1][p];
            reserve+=8*wb-8;
            theirs+=8*wa-8;
            earned+=8*(wa+wb);
            spent+=16;
            ++c.trades;
            c.tradeGain+=8*(wa+wb)-16;
            record('T',a.id,id,p,8*(wa+wb)-16);
        }
    }
    void archive() {
        oldForce.fill(0);
        oldGuard.fill(0);
        archived=int(plans.size());
        for (auto& [id,g]:plans) {
            ++oldForce[g.force];
            ++oldGuard[g.guard];
        }
    }
    void census(ostream& out) {
        long long energy=0,attack=0,defense=0;
        int n=live.size(),single=0,left=0,right=0;
        array<int,4> force{},guard{};
        set<int> families;
        for (auto& [id,a]:live) {
            energy+=a->body.energy();
            single+=countBits(a->body.alive)==1;
            left+=a->genes.affinity==4;
            right+=a->genes.affinity==0;
            families.insert(a->root);
            auto& g=plans.at(id);
            ++force[g.force];
            ++guard[g.guard];
        }
        for (int i=0;i<4;++i) for (int j=0;j<4;++j) {
            attack+=1LL*force[i]*oldGuard[j]*penetration(i,j);
            defense+=1LL*oldForce[i]*guard[j]*penetration(i,j);
        }
        int carrion=land::total(remainsAt);
        require(energy+carrion==N*initialEnergy+earned-spent);
        require(c.deposited==c.decayed+c.scavenged+carrion);
        require(n==created-deaths && int(plans.size())==n);
        for (int p=0;p<area;++p) require(int(sites[p].size())==h.occupants[p]);
        out<<seed<<','<<mode<<','<<now/scale<<','<<n<<','<<created-N<<','<<deaths
           <<','<<deepest<<','<<families.size()<<','<<single<<','<<left<<','<<right
           <<','<<actions<<','<<moves<<','<<energy<<','<<earned<<','<<spent<<','<<carrion
           <<','<<c.meetings<<','<<c.kin<<','<<c.matched<<','<<c.relatedMatch<<','<<c.repeats
           <<','<<c.gifts<<','<<c.kinGifts<<','<<c.raids<<','<<c.blocked<<','<<c.stolen
           <<','<<c.kills<<','<<c.trades<<','<<c.tradeGain<<','<<c.following<<','<<c.copiedSteps
           <<','<<c.scavenged<<','<<c.deposited<<','<<c.decayed<<','<<c.mutual
           <<','<<attack<<','<<defense<<','<<16LL*archived*n;
        for (int v:force) out<<','<<v;
        for (int v:guard) out<<','<<v;
        out<<'\n';
        archive();
    }
};
} // namespace social

#ifndef SOCIAL_TEST
int main(int argc,char** argv) try {
    using namespace social;
    require(argc>=4);
    int m=number(argv[2],0,social::Modes-1);
    string op(argv[1]);
    if ((op=="batch" || op=="fork" || op=="long") && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{231000,232000}) for (int i=shard;i<24;i+=4) {
            CommunityWorld w(base+i,m,op=="fork" ? 204801 : 0);
            for (int t=512;t<=(op=="long" ? 16384 : 4096);t+=512) {
                w.until(t*scale);
                if (op!="fork" || t>=2048) w.census(cout);
                else w.archive();
            }
        }
    } else if (argc==5 && (op=="trace" || op=="run")) {
        CommunityWorld w(number(argv[3],1,1000000),m,0,op=="trace" ? &cout : nullptr);
        w.until(number(argv[4],0,1000000)*scale);
        w.census(op=="trace" ? cerr : cout);
    } else throw runtime_error("expected batch/fork/long MODE SHARD or run/trace MODE SEED TIME");
} catch (const exception& e) {
    cerr<<e.what()<<'\n';
    return 1;
}
#endif
