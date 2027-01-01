#define LAND_TEST
#include "landscape.cpp"

int main() {
    using namespace land;
    for (int p=0;p<area;++p) for (int d=0;d<4;++d) {
        assert(step(step(p,d),(d+2)%4)==p);
        assert(step(p,d)!=p);
    }
    assert(step(0,0)==132 && step(0,3)==11);
    for (int arm=0;arm<land::Count;++arm) {
        World w(211001,arm);
        for (int t=0;t<12;++t) {
            World twin=w;
            auto before=total(w.map.food);
            auto s=land::season(twin,t);
            assert(before+s.growth==total(twin.map.food)+s.consumed);
            assert(accumulate(s.reserves.begin(),s.reserves.end(),0)==s.net()+N*initialEnergy);
            for (int p=0;p<area;++p) {
                assert(twin.map.food[p]>=0 && twin.map.food[p]<=cap);
                assert(twin.map.wear[p]>=0 && twin.map.wear[p]<=15);
            }
            auto check=advanceWorld(w);
            assert(check.reserves==s.reserves && w.run.age==t+1);
            if (arm==land::Reset) {
                assert(w.map.food==Terrain{}.food && total(w.map.wear)==0);
            } else {
                assert(w.map.food==twin.map.food && w.map.wear==twin.map.wear);
            }
        }
    }
    // A fixed genome always steps west. With no signaling or growth
    // costs beyond maintenance, all agents can afford the first move.
    World w(211002,Persistent);
    for (auto& dna:w.run.pop) {
        dna={};
        dna[0][Probe]=4;
    }
    auto s=land::season(w,1);
    assert(s.moves>=N && s.shared>0);
    assert(s.cost>=s.moves*15);
}
