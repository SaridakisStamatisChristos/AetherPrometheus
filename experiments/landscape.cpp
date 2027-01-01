// Spatial replacement for the route environment. Only stored energy selects parents.
#define MORPH_TEST
#include "morphogenesis.cpp"

namespace land {
using namespace morph;
constexpr int side=12, area=side*side, days=32, cap=64;
enum Treatment { Persistent, Reset, Rooted, HardGround, Single, Drift, Blind, Slow, Count };
using Grid = array<int,area>;
using Slots = array<int,N>;

struct Terrain {
    Grid food{}, wear{};
    Terrain() { food.fill(24); }
};

struct World {
    Run run;
    Terrain map;
    int arm;
    World(int seed,int treatment):
        run(seed,treatment==Drift ? Neutral : treatment==Single ? Solitary : FullBody),
        arm(treatment) {}
};

int step(int pos,int dir) {
    int x=pos%side, y=pos/side;
    return ((y+(dir==2)-(dir==0)+side)%side)*side+(x+(dir==1)-(dir==3)+side)%side;
}

struct Stats {
    int moves=0, shared=0, consumed=0, cost=0, survivors=0, cells=0, signals=0;
    int growth=0, visited=0;
    Slots reserves{};
    int net() const { return consumed*32-cost; }
};

int total(const Grid& grid) { return accumulate(grid.begin(),grid.end(),0); }

void frame(const Terrain& m,const Slots& pos,int day,const Grid& demand={},const Grid& gains={}) {
    cout << '[' << day << ',';
    emit(m.food); cout << ',';
    emit(m.wear); cout << ',';
    emit(pos); cout << ','; emit(demand); cout << ','; emit(gains); cout << "]\n";
}

Stats season(World& w, int tick, bool silent=false, bool trace=false, bool freeze=false) {
    auto& m=w.map;
    const auto& r=w.run;
    mt19937 weather(uint32_t(r.seed)+uint32_t(tick)*7919u);
    vector<Body> bodies;
    bodies.reserve(N);
    Slots pos{};
    for (int i=0;i<N;++i) {
        bodies.emplace_back(r.pop[i],r.mode);
        bodies.back().muted=silent;
        pos[i]=weather()%area;
    }
    Stats s;
    Grid visited{};
    Day cue{0,{0,0}};
    if (trace) frame(m,pos,0);
    for (int day=0;day<days;++day) {
        Grid crowd{}, demand{}, gains{};
        for (int p:pos) if (p>=0) ++crowd[p];
        for (int p=0;p<area;++p) {
            unsigned rain=weather();
            int recovery=w.arm==Slow ? 1 : 2+((p%side/3)*3+p/side/3)%4*4;
            if (m.wear[p] && int(rain%16)<recovery) --m.wear[p];
            // Fertile bands shift every eight days. Wear blocks some rain.
            int rich=((p%side/3+p/side/3+day/8+tick)%2)==0;
            int gain=((rain>>8)%16 >= unsigned(m.wear[p])) ? 1+2*rich : 0;
            gain=min(gain,cap-m.food[p]);
            gains[p]=gain;
            s.growth+=gain;
            m.food[p]+=gain;
        }
        // Everyone observes the same pre-movement snapshot.
        for (int i=0;i<N;++i) {
            auto& b=bodies[i];
            if (!b.alive) continue;
            int leader=low(b.alive);
            for (int mask=b.alive;mask;mask&=mask-1) {
                int j=low(mask);
                if (b.cell[j].energy>b.cell[leader].energy) leader=j;
            }
            auto& driver=b.cell[leader];
            int a=b.dna[driver.type][Probe];
            int here=pos[i], ahead=a ? step(here,(a-1)%4) : here;
            auto sensor=[&](int p) {
                if (w.arm==Blind) return 0;
                return int(m.food[p]>=12)+2*(crowd[p]>(p==here));
            };
            cue.route[0]=sensor(here);
            cue.route[1]=sensor(ahead);
            // Probe is repurposed as locomotion. Use the same cellular vote
            // and inlet as v30, without purchasing an external route query.
            b.vote(cue,0);
            if (a && !freeze && w.arm!=Rooted && b.choice==(a-1)/4 && driver.energy>12) {
                driver.energy-=12;
                b.costs+=12;
                pos[i]=ahead;
                ++s.moves;
            }
            ++demand[pos[i]];
        }
        Grid ration{};
        for (int p=0;p<area;++p) if (demand[p]) {
            visited[p]=1;
            ration[p]=min(16,m.food[p]/demand[p]);
            int taken=ration[p]*demand[p];
            m.food[p]-=taken;
            s.consumed+=taken;
            if (demand[p]>1) s.shared+=demand[p];
            if (w.arm!=HardGround) m.wear[p]=min(15,m.wear[p]+demand[p]);
        }
        for (int i=0;i<N;++i) if (pos[i]>=0) {
            bodies[i].feed(ration[pos[i]]);
            if (!bodies[i].alive) pos[i]=-1;
        }
        if (trace) frame(m,pos,day+1,demand,gains);
    }
    s.visited=total(visited);
    for (int i=0;i<N;++i) {
        const auto& b=bodies[i];
        s.reserves[i]=b.energy();
        s.survivors+=bool(b.alive);
        s.cost+=b.costs;
        s.cells+=countBits(b.alive);
        s.signals+=b.signals;
    }
    return s;
}

Stats advanceWorld(World& w) {
    auto s=season(w,w.run.age);
    reproduce(w.run,s.reserves);
    if (w.arm==Reset) w.map=Terrain{};
    return s;
}

void assessWorld(const World& w) {
    const auto& r=w.run;
    int tick=2000000;
    World copy=w;
    auto s=season(copy,tick);
    cout<<r.seed<<','<<w.arm<<','<<r.age<<','<<total(w.map.food)<<','<<total(w.map.wear)
        <<','<<s.net()<<','<<s.moves<<','<<s.shared<<','<<s.visited<<','<<s.cells
        <<','<<s.survivors<<','<<s.signals<<','<<s.consumed<<','<<s.cost;
    copy=w;
    copy.map=Terrain{};
    cout<<','<<season(copy,tick).net();
    copy=w;
    copy.map.wear.fill(0);
    cout<<','<<season(copy,tick).net();
    copy=w;
    cout<<','<<season(copy,tick,false,false,true).net();
    copy=w;
    cout<<','<<season(copy,tick,true).net()<<'\n';
}
} // namespace land
#ifndef LAND_TEST
int main(int argc,char** argv) try {
    using namespace land;
    require(argc>=4);
    int arm=number(argv[2],0,land::Count-1);
    if (string(argv[1])=="batch" && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{211000,212000}) for (int i=shard;i<24;i+=4) {
            World w(base+i,arm);
            assessWorld(w);
            int stop=arm==Persistent || arm==land::Reset || arm==Single || arm==land::Drift ? 1000 : 120;
            while (w.run.age<stop) {
                advanceWorld(w);
                if (w.run.age==120 || w.run.age==1000) assessWorld(w);
            }
        }
    } else if (string(argv[1])=="trace" && argc==5) {
        World w(number(argv[3],1,1000000),arm);
        int age=number(argv[4],0,1000000);
        while (w.run.age<age) advanceWorld(w);
        land::season(w,2000000,false,true);
    } else throw runtime_error("expected batch ARM SHARD or trace ARM SEED AGE");
} catch (const exception& e) {
    cerr<<e.what()<<'\n';
    return 1;
}
#endif
