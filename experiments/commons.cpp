// Physical mechanisms only. Observation windows never enter a decision.
#define ARTIFACT_TEST
#include "artifacts.cpp"
namespace commons {
using namespace craft;
enum Arm37 { OpenWorld, Baseline, NoTransport, NoPublic, NoArchive, NoReturn, Arms37 };
enum Act { Idle, Build, Gather, Deposit, Draw, Claim, Consume, Exchange };
struct Parcel {
    int food=-1,origin=-1,owner=0;
};
struct Store {
    int level=0,first=0,last=0,lock=-1,expires=0;
    vector<Parcel> goods;
};
struct Resident {
    array<int,16> rule{};
    int home=-1,turn=0;
    Parcel cargo;
    array<int,4> work{};
};
struct Stats37 {
    long long builds=0,joint=0,loads=0,puts=0,takes=0,shared=0,remote=0,
        blocked=0,claims=0,swaps=0,eaten=0,lost=0,legacy=0,
        qualified=0,specialists=0,revivals=0,oldUses=0,returns=0;
    array<int,4> roles{};
};
struct Window {
    map<int,int> visits;
    int shares=0;
};
struct Society : Workshop {
    int arm37,shock=0;
    mt19937 choices;
    array<Store,area> stores{};
    map<int,Resident> people;
    Stats37 stat;
    array<Window,area> windows{};
    set<pair<int,int>> links,roads;
    Grid streak{},peakStreak{};
    int groups=0,formed=0,dissolved=0,biggest=0,settled=0,activeRoads=0;
    vector<set<int>> previous;
    ostream* journal=nullptr;
    Society(int s,int d):Workshop(s,d==NoArchive?Absent:Durable),
        arm37(d),choices(s+36000000) {
        for (auto& pair:live) {
            auto& u=people[pair.first];
            for (int& v:u.rule) v=choices()%8;
            u.turn=choices()%4;
        }
    }
    void event(char type,int actor,int p,int other=0,int value=0) {
        if (journal) *journal<<now<<','<<type<<','<<actor<<','<<p<<','<<other<<','<<value<<'\n';
    }
    void newborn(lives::Individual& a) override {
        Workshop::newborn(a);
        auto& child=people[created];
        child.rule=people.at(a.id).rule;
        child.turn=people.at(a.id).turn;
        if (choices()%4==0) child.rule[choices()%16]=choices()%8;
        if (choices()%16==0) child.turn=choices()%4;
        event('B',created,live.at(created)->pos,a.id);
    }
    void remains(lives::Individual& a) override {
        auto& u=people.at(a.id);
        int tasks=accumulate(u.work.begin(),u.work.end(),0);
        if (tasks>=6) {
            ++stat.qualified;
            auto best=max_element(u.work.begin(),u.work.end());
            if (*best*4>=tasks*3) {
                ++stat.specialists;
                ++stat.roles[best-u.work.begin()];
            }
        }
        stat.lost+=u.cargo.food>=0;
        event('D',a.id,a.pos,u.cargo.food);
        people.erase(a.id);
        Workshop::remains(a);
    }
    void weather() override {
        Workshop::weather();
        // Drought consumes new and residual field stocks. The weather stream
        // still advances identically to that of an undisturbed world.
        if (shock>=1 && shock<=4 && day>2048 && day<=(shock==4 ? 2096 : 2060))
            for (auto& bank:h.food) bank.fill(0);
        if (day%128==0) for (int p=0;p<area;++p) {
            auto& s=stores[p];
            if (!s.level) continue;
            --s.level;
            int discarded=0;
            while (int(s.goods.size())>2*s.level) {
                s.goods.pop_back();
                ++discarded;
            }
            stat.lost+=discarded;
            event('E',0,p,discarded,s.level);
            if (!s.level) s=Store{};
        }
    }
    int orient(lives::Individual& a,int command) override {
        int base=Workshop::orient(a,command);
        auto& u=people.at(a.id);
        if (arm37==Baseline || arm37==NoReturn || u.home<0 || !u.turn) return base;
        if (u.turn==1 && u.cargo.food<0) return base;
        if (u.turn==2 && u.cargo.food>=0) return base;
        int p=a.pos,q=u.home;
        if (p==q) return 0;
        int dx=(q%12-p%12+12)%12,dy=(q/12-p/12+12)%12;
        int d=dx ? (dx<=6?1:3) : (dy<=6?2:0);
        ++stat.returns;
        copied=-1;
        return 1+d+4*(base>4);
    }
    int route(lives::Individual& a,int mask) override {
        if (shock==3 || shock==5) return Lab::route(a,mask);
        auto& r=floor[a.pos];
        int id=r.id,lastUse=r.last,uses=r.uses,born=r.born;
        int dir=Workshop::route(a,mask);
        if (r.id && r.id==id && r.uses>uses && born<=204800 && now>209600) {
            ++stat.oldUses;
            if (uses && lastUse<=204800) ++stat.revivals;
        }
        return dir;
    }
    void connect(int a,int b) {
        if (a!=b) links.insert(minmax(a,b));
    }
    virtual bool denied(lives::Individual& a,const Store& s,const Parcel& parcel) {
        return (arm37==NoPublic && parcel.owner!=a.id) ||
               (s.expires>now && s.lock!=plans.at(a.id).tag);
    }
    void encounter(lives::Individual& a,int command,int moved) override {
        Workshop::encounter(a,command,moved);
        if (arm37==Baseline) return;
        int id=a.id,p=a.pos;
        auto& u=people.at(id);
        auto& s=stores[p];
        auto& box=u.cargo;
        int& e=a.body.cell[a.strongest()].energy;
        ++windows[p].visits[id];
        int key=(box.food>=0)+2*(s.level>0)+4*(!s.goods.empty())+8*(e>=192);
        int op=u.rule[key];
        event('V',id,p,op);
        if (op==Build && s.level<8 && e>20) {
            e-=20;
            spent+=20;
            if (!s.level) s.first=id;
            else if (s.last!=id) ++stat.joint;
            s.last=id;
            ++s.level;
            ++stat.builds;
            ++u.work[0];
            u.home=p;
            event('H',id,p,s.first,s.level);
        } else if (op==Gather && box.food<0 && e>3) {
            int r=a.genes.affinity>=2?0:1;
            if (!h.food[r][p]) r=1-r;
            if (!h.food[r][p]) return;
            --h.food[r][p];
            box={r,p,id};
            e-=3;
            spent+=3;
            ++stat.loads;
            ++u.work[1];
            event('G',id,p,r);
        } else if (op==Deposit && box.food>=0 && int(s.goods.size())<2*s.level && shock!=2 && shock!=6) {
            if (arm37==NoTransport && box.origin!=p) return;
            box.owner=id;
            s.goods.push_back(box);
            if (box.origin!=p) {
                ++stat.remote;
                roads.emplace(box.origin,p);
            }
            ++stat.puts;
            ++u.work[2];
            u.home=p;
            event('P',id,p,box.origin,box.food);
            box={};
        } else if (op==Draw && box.food<0 && !s.goods.empty() && shock!=2 && shock!=6) {
            auto parcel=s.goods.back();
            if (denied(a,s,parcel)) {
                ++stat.blocked;
                event('X',id,p);
                return;
            }
            box=parcel;
            s.goods.pop_back();
            ++stat.takes;
            if (box.owner!=id) {
                ++stat.shared;
                ++windows[p].shares;
                connect(id,box.owner);
                stat.legacy+=!live.count(box.owner);
            }
            u.home=p;
            event('W',id,p,box.owner,box.food);
        } else if (op==Claim && s.level && e>6) {
            e-=6;
            spent+=6;
            s.lock=plans.at(id).tag;
            s.expires=now+800;
            ++stat.claims;
            event('K',id,p,s.lock);
        } else if (op==Consume && box.food>=0) {
            int value=8*(box.food ? 4-a.genes.affinity : a.genes.affinity);
            e+=value;
            earned+=value;
            ++stat.eaten;
            event('F',id,p,box.food,value);
            box={};
        } else if (op==Exchange && box.food>=0 && arm37!=NoPublic) {
            for (int peer:sites[p]) {
                if (peer==id) continue;
                auto& v=people.at(peer);
                if (v.cargo.food<0 || v.cargo.food==box.food) continue;
                auto& b=*live.at(peer);
                int theirKey=(key&7)+8*(b.body.cell[b.strongest()].energy>=192);
                if (v.rule[theirKey]!=Exchange) continue;
                swap(box,v.cargo);
                ++stat.swaps;
                ++u.work[3];
                ++v.work[3];
                connect(id,peer);
                event('T',id,p,peer);
                break;
            }
        }
    }
    // Disjoint components in trailing 32-unit windows. A shared living
    // participant links successive components, including splits and mergers.
    void observe() {
        map<int,set<int>> graph;
        for (auto [x,y]:links) if (live.count(x) && live.count(y)) {
            graph[x].insert(y);
            graph[y].insert(x);
        }
        vector<set<int>> current;
        while (!graph.empty()) {
            set<int> members;
            vector<int> todo{graph.begin()->first};
            while (!todo.empty()) {
                int id=todo.back();
                todo.pop_back();
                if (!members.insert(id).second) continue;
                for (int j:graph.at(id)) todo.push_back(j);
                graph.erase(id);
            }
            if (members.size()>=3) current.push_back(move(members));
        }
        auto unmatched=[](const auto& a,const auto& b) {
            set<int> ids;
            for (auto& g:b) ids.insert(g.begin(),g.end());
            int n=0;
            for (auto& g:a) n+=none_of(g.begin(),g.end(),[&](int i){return ids.count(i);});
            return n;
        };
        formed+=unmatched(current,previous);
        dissolved+=unmatched(previous,current);
        groups=current.size();
        for (auto& g:current) biggest=max(biggest,int(g.size()));
        previous=move(current);
        settled=0;
        for (int p=0;p<area;++p) {
            auto& w=windows[p];
            int visitors=0;
            for (auto& pair:w.visits) visitors+=pair.second>=2;
            if (stores[p].level && visitors>=2 && w.shares) ++streak[p];
            else streak[p]=0;
            peakStreak[p]=max(peakStreak[p],streak[p]);
            settled+=streak[p]>=3;
            w.visits.clear();
            w.shares=0;
        }
        activeRoads=roads.size();
        links.clear();
        roads.clear();
    }
    void advance37(int stop) {
        require(stop>=now && stop<=100000000);
        while (now<stop) {
            until(min(stop,(now/3200+1)*3200));
            if (now%3200==0) observe();
        }
    }
    void census(ostream& out) const {
        long long energy=0;
        int stock=0,built=0,held=0;
        for (auto& entry:live) {
            energy+=entry.second->body.energy();
            held+=people.at(entry.first).cargo.food>=0;
        }
        for (auto& s:stores) {
            built+=s.level>0;
            stock+=s.goods.size();
        }
        auto& m=stat;
        require(people.size()==live.size() && energy+land::total(remainsAt)==N*initialEnergy+earned-spent);
        require(m.loads==stock+held+m.eaten+m.lost);
        out<<seed<<','<<arm37<<','<<shock<<','<<now/scale<<','<<live.size()<<','<<created-N<<','<<deaths
           <<','<<built<<','<<stock<<','<<held<<','<<m.builds<<','<<m.joint<<','<<m.loads<<','<<m.puts
           <<','<<m.takes<<','<<m.shared<<','<<m.remote<<','<<m.blocked<<','<<m.claims<<','<<m.swaps
           <<','<<m.eaten<<','<<m.lost<<','<<m.legacy<<','<<m.qualified<<','<<m.specialists;
        for (int n:m.roles) out<<','<<n;
        out<<','<<groups<<','<<formed<<','<<dissolved<<','<<biggest<<','<<settled
           <<','<<*max_element(peakStreak.begin(),peakStreak.end())<<','<<activeRoads
           <<','<<counts.uses<<','<<counts.post<<','<<counts.rediscovered<<','<<m.oldUses
           <<','<<m.revivals<<','<<m.returns<<','<<transfers<<','<<attempts<<'\n';
    }
};
}
#include "commons_cli.hpp"
