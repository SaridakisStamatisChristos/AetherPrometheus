// Personal histories shape intentions. Only ordinary world physics pays for actions.
#define THOUGHT_TEST
#include "thought.cpp"

namespace agency {
using namespace thought;
enum Arm41 { Active41, Legacy40, Passive41, Random41, NoPreference, NoNovelty,
             Direct41, NoSelf, Solo41, Persistent41, NoTrials, NoRecall41, Horizon, HorizonFamiliar, HorizonNeutral, HorizonPassive, Arms41 };
int dist(int p,int q) {
    int x=abs(p%12-q%12),y=abs(p/12-q/12);
    return min(x,12-x)+min(y,12-y);
}
int reflect(int p,int q) {
    return 12*((2*(p/12)-q/12+12)%12)+(2*(p%12)-q%12+12)%12;
}
struct Memory41 {
    int patch=-1,view=0,gain=0,visits=0;
};
struct Trial {
    int scene=-1,first=0,stage=0,value=0,verdict=0;
};
struct Intention {
    int goal=-1,mirror=-1,via=-1,start=0,steps=0,range=0,best=0,stuck=0;
    int passed=0,shadow=0,prior=0,expected=0,partner=0,joined=0;
    int last=-1,energy=0,heading=-1,cursor=0,remember=-1;
    int traits=0;
    // Lifetime footprint is audit-only. Candidate generation sees episodic memory.
    array<int,5> footprint{};
    int firstVisit=0;
    bool visited(int p) const { return bit(footprint[p/30],p%30); }
    array<Memory41,12> memories{};
    array<int,8> weights{};
    array<int,4> ability{};
    Trial trial;
    int affinity(int view) const {
        int value=0;
        for (int i=0;i<8;++i) if (bit(view,i)) value+=weights[i];
        return value;
    }
    int findPatch(int p) const {
        for (int i=0;i<12;++i) if (memories[i].patch==p) return i;
        return -1;
    }
    int patience() const { return 3+((traits>>4)&7); }
};
struct World41 : World40 {
    int mode41;
    mt19937 agencyRng;
    map<int,Intention> actors;
    array<long long,36> scores{};
    array<long long,8> horizons{};
    ostream* history41=nullptr;
    bool suppressSteering=false; // experimental override, only in matched replays
    World41(int seed41,int d):World40(seed41,Integrated40),mode41(d),agencyRng(seed41+41000000) {
        for (auto& pair:live) actors[pair.first].traits=agencyRng()%1024;
    }
    void log41(char op,int id,int p,int x=0,int y=0,int z=0,int w=0,int v=0) {
        if (history41) *history41<<now<<','<<op<<','<<id<<','<<p<<','<<x<<','<<y<<','<<z<<','<<w<<','<<v<<'\n';
    }
    void newborn(lives::Individual& a) override {
        World40::newborn(a);
        auto& child=actors[created];
        child.traits=actors.at(a.id).traits;
        if (agencyRng()%4==0) child.traits^=1<<(agencyRng()%10);
        log41('B',created,live.at(created)->pos,a.id,child.traits);
    }
    void closeGoal(int id,int p,int reason,int energy) {
        auto& g=actors.at(id);
        if (g.goal<0) return;
        ++scores[reason]; // 1 reached, 2 abandoned, 3 died
        if (g.mirror!=g.goal) {
            ++scores[4];
            scores[5]+=reason==1 && !g.shadow;
            scores[6]+=g.shadow;
        }
        if (g.firstVisit) {
            ++horizons[reason];
            if (reason==1) {
                horizons[4]+=g.steps>=8;
                horizons[5]+=energy<g.prior;
                horizons[6]+=g.range>=3;
                horizons[7]+=g.passed;
            }
        }
        if (reason==1) {
            scores[7]+=g.steps>=8;
            scores[8]+=g.range>=3;
            scores[9]+=g.passed;
            scores[10]+=energy<g.prior;
            scores[11]+=energy-g.prior<g.expected;
            scores[12]+=g.joined!=0;
        } else if (reason==2) g.remember=g.goal;
        if (g.partner && actors.count(g.partner)) {
            auto& peer=actors.at(g.partner);
            if (peer.partner==id) {
                peer.partner=0;
                if (reason==1) peer.joined=2;
                else peer.joined=-1;
            }
        }
        if (g.joined==2 && reason==1) ++scores[13];
        log41('E',id,p,g.goal,reason,g.steps,energy-g.prior,g.joined);
        g.goal=-1; g.partner=0; g.joined=0;
    }
    void remains(lives::Individual& a) override {
        closeGoal(a.id,a.pos,3,a.body.energy());
        log41('D',a.id,a.pos);
        actors.erase(a.id);
        World40::remains(a);
    }
    void observe41(Intention& g,int id,int p,int x,int energy) {
        if (g.last>=0) {
            int delta=clamp(energy-g.energy,-256,256);
            if (g.heading>=0) {
                auto& skill=g.ability[g.heading];
                skill=clamp(skill+(p!=g.last?1:-1),-8,8);
                ++scores[14];
                scores[15]+=p==g.last;
            }
            int i=g.findPatch(g.last);
            if (i>=0 && mode41!=NoPreference && mode41!=HorizonNeutral) {
                auto& e=g.memories[i];
                e.gain=(3*e.gain+delta)/4;
                for (int k=0;k<8;++k) if (bit(e.view,k)) {
                    int& v=g.weights[k];
                    v=clamp(v+(delta>0)-(delta<0),-12,12);
                }
            }
            auto& t=g.trial;
            if (t.stage==1) { t.value=delta; t.stage=2; }
            else if (t.stage==3) {
                int contrast=t.first?t.value-delta:delta-t.value;
                t.verdict=(contrast>0)-(contrast<0);
                t.stage=4;
                ++scores[16];
                log41('T',id,p,t.scene,t.first,t.value,delta,t.verdict);
            }
        }
        if (g.goal>=0) {
            ++g.steps;
            if (p==g.mirror && p!=g.goal) g.shadow=1;
            if (p==g.via) { g.passed=1; g.via=-1; ++scores[17]; }
            int remaining=dist(p,g.goal);
            if (remaining<g.best) { g.best=remaining; g.stuck=0; }
            else ++g.stuck;
            if (!remaining) closeGoal(id,p,1,energy);
            else if (mode41!=Persistent41 && g.stuck>=g.patience()) closeGoal(id,p,2,energy);
        }
        int i=g.findPatch(p);
        if (i<0) {
            i=g.cursor++%12;
            g.memories[i]={p,x,0,0};
            ++scores[18];
        }
        g.memories[i].view=x;
        ++g.memories[i].visits;
    }
    void begin41(int id,int p,int target,int energy,int expected,int partner) {
        auto& g=actors.at(id);
        g.firstVisit=mode41>=Horizon && !g.visited(target);
        horizons[0]+=g.firstVisit;
        g.goal=target; g.mirror=reflect(p,target);
        g.range=g.best=dist(p,target);
        g.via=-1; g.start=now;
        g.passed=g.steps=g.stuck=g.shadow=0;
        g.prior=energy; g.expected=expected;
        g.partner=partner; g.joined=partner!=0;
        ++scores[0];
        scores[19]+=g.range>=3;
        scores[20]+=expected<0;
        scores[21]+=g.remember==target;
        if (mode41!=Direct41 && g.range>=2) {
            int best=100;
            for (auto& e:g.memories) if (e.patch>=0 && e.patch!=p && e.patch!=target) {
                int left=dist(p,e.patch),right=dist(e.patch,target);
                if (left+right!=g.range) continue;
                int cost=abs(left-right)*4-min(3,e.visits);
                if (cost<best) { best=cost; g.via=e.patch; }
            }
            scores[22]+=g.via>=0;
        }
        log41('G',id,p,target,g.mirror,g.via,partner,expected);
    }
    void choose41(int id,int p,int energy,int roll) {
        auto& g=actors.at(id);
        if (g.goal>=0 || mode41==NoRecall41 || roll%4==0) return;
        if (mode41!=Solo41 && bit(g.traits,1)) {
            for (int j:sites[p]) if (j!=id) {
                auto& f=actors.at(j);
                if (f.goal<0 || f.goal==p || f.joined || !bit(f.traits,2)) continue;
                ++scores[23];
                int index=g.findPatch(f.goal);
                int expect=index<0?0:g.memories[index].gain;
                if (expect<0 && !bit(g.traits,3)) continue;
                f.partner=id; f.joined=1;
                begin41(id,p,f.goal,energy,expect,j);
                ++scores[24];
                return;
            }
        }
        int best=-10000,index=-1,plain=-10000,ordinary=-1,count=0;
        array<int,12> options{};
        for (int i=0;i<12;++i) {
            auto& e=g.memories[i];
            if (e.patch<0 || e.patch==p) continue;
            options[count++]=i;
            int value=e.gain/8+g.affinity(e.view)-dist(p,e.patch);
            if (value>plain) { plain=value; ordinary=i; }
            if (mode41!=NoNovelty && mode41!=HorizonFamiliar && bit(g.traits,0)) value+=24/e.visits;
            if (value>best) { best=value; index=i; }
        }
        // Extend a personally experienced displacement from its endpoint.
        // The unobserved destination is scored entirely from the remembered
        // example and heritable willingness to explore. No remote sensing.
        if (mode41>=Horizon && mode41!=HorizonFamiliar && bit(g.traits,0) && count) {
            const auto& e=g.memories[options[(roll/4)%count]];
            int q=reflect(e.patch,p);
            if (q!=p && g.findPatch(q)<0) {
                int forecast=e.gain/8+g.affinity(e.view);
                int interest=24+4*((g.traits>>7)&7)-dist(p,q);
                if (forecast+interest>best && forecast+interest>=0) {
                    begin41(id,p,q,energy,e.gain,0);
                    return;
                }
            }
        }
        if (!count) return;
        if (mode41==Random41) index=options[(roll/4)%count];
        if (mode41!=Random41 && best< -int((g.traits>>7)&7)) return;
        auto& e=g.memories[index];
        scores[25]+=mode41!=Random41 && index!=ordinary;
        begin41(id,p,e.patch,energy,e.gain,0);
    }
    static int steer(const Intention& g,int p,int q,bool self) {
        int best=-100,dir=-1;
        for (int d=0;d<4;++d) if (dist(land::step(p,d),q)<dist(p,q)) {
            int score=self?g.ability[d]:0;
            if (score>best) { best=score; dir=d; }
        }
        return dir;
    }
    int orient(lives::Individual& a,int command) override {
        int base=World40::orient(a,command);
        if (mode41==Legacy40) return base;
        int id=a.id,p=a.pos,x=scene(p),energy=a.body.energy();
        auto& g=actors.at(id);
        int roll=agencyRng()%65536,probe=agencyRng()%64;
        if (mode41>=Horizon) g.footprint[p/30]|=1<<(p%30);
        observe41(g,id,p,x,energy);
        choose41(id,p,energy,roll);
        int action=base;
        if (g.goal>=0) {
            ++scores[26];
            int q=g.via>=0?g.via:g.goal;
            int dir=steer(g,p,q,mode41!=NoSelf);
            require(dir>=0);
            scores[27]+=dir!=steer(g,p,q,false);
            scores[28]+=dir!=steer(g,p,g.goal,mode41!=NoSelf);
            if (!suppressSteering) action=1+dir+4*(base>4);
        }
        auto& t=g.trial;
        int move=action?action:1+roll%4;
        if (mode41!=NoTrials && mode41!=Passive41 && mode41!=HorizonPassive && bit(g.traits,3)) {
            if ((!t.stage || t.stage==4) && probe<4) {
                t={x,probe%2,1,0,0};
                action=t.first?move:0;
                ++scores[29];
            } else if (t.stage==2 && t.scene==x) {
                action=t.first?0:move;
                t.stage=3;
                ++scores[30];
            } else if (t.stage==4 && t.scene==x && t.verdict) {
                int voted=t.verdict>0?move:0;
                scores[31]+=action!=voted;
                action=voted;
            }
        }
        if (mode41==Passive41 || mode41==HorizonPassive) action=base;
        ++scores[32];
        scores[33]+=action!=base;
        scores[34]+=g.goal>=0 && g.steps>=8;
        scores[35]+=g.goal>=0 && g.joined>0;
        if (action!=base) copied=-1;
        // Credit the actually proposed command in the v40 transition model.
        auto& model=thinkers.at(id);
        model.proposal=action!=0;
        model.raw=model.project(x,model.proposal);
        model.prediction=model.project(x,model.proposal,true);
        g.last=p; g.energy=energy; g.heading=action?(action-1)%4:-1;
        log41('A',id,p,base,action,g.goal,energy,t.stage);
        return action;
    }
    void census41(ostream& out) const {
        ostringstream check;
        census40(check);
        require(actors.size()==live.size());
        int pending=0;
        for (auto& pair:actors) pending+=pair.second.goal>=0;
        require(scores[0]==scores[1]+scores[2]+scores[3]+pending);
        out<<seed<<','<<mode41<<','<<now/scale<<','<<live.size()<<','<<created-N<<','<<moves
           <<','<<m.trades<<','<<pending;
        for (auto v:scores) out<<','<<v;
        if (mode41>=Horizon) for (auto v:horizons) out<<','<<v;
        out<<'\n';
    }
};
}
#include "agency_cli.hpp"
