#define SOCIAL_TEST
#include "relations.cpp"
#include <sstream>

int main() {
    using namespace social;
    for (int m=0;m<social::Modes;++m) {
        CommunityWorld a(231001,m),b(231001,m);
        for (int t:{80,250,5120,11000,20100}) {
            a.until(t);
            set<int> seen;
            for (int p=0;p<area;++p) for (int id:a.sites[p]) {
                assert(seen.insert(id).second && a.live.at(id)->pos==p);
                assert(a.plans.count(id) && a.live.at(id)->body.energy()>0);
            }
            assert(seen.size()==a.live.size());
        }
        b.until(20100);
        ostringstream x,y;
        a.census(x);
        b.census(y);
        assert(x.str()==y.str());
    }
    CommunityWorld w(231002,Community);
    auto& a=*w.live.at(1);
    auto& b=*w.live.at(2);
    int p=a.pos;
    w.removeAt(b.pos,2);
    --w.h.occupants[b.pos];
    ++w.h.occupants[p];
    b.pos=p;
    w.sites[p]={1,2};
    auto& g=w.plans[1];
    auto& f=w.plans[2];
    g.guard=0;
    g.recycle=0;
    g.rules.fill(Give);
    w.encounter(a,0,0);
    assert(a.body.energy()==224 && b.body.energy()==288 && w.c.gifts==1);
    g.rules.fill(Offer);
    f.rules.fill(Offer);
    a.genes.affinity=4;
    b.genes.affinity=0;
    w.encounter(a,0,0);
    assert(w.c.trades==1 && w.c.tradeGain==48 && a.body.energy()==248 && b.body.energy()==312);
    assert(w.h.food[0][p]==11 && w.h.food[1][p]==11);
    g.rules.fill(Raid);
    g.force=3;
    f.guard=0;
    b.body.cell[center].energy=30;
    for (int i=0;i<10 && w.live.count(2);++i) w.encounter(a,0,0);
    assert(!w.live.count(2) && !w.plans.count(2) && w.c.kills==1);
    assert(w.c.stolen==30 && w.sites[p].size()==1);
    g.recycle=1;
    w.remainsAt[p]=100;
    w.encounter(a,0,0);
    assert(w.c.scavenged==48 && w.remainsAt[p]==52);
}
