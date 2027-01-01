#define POLITY_TEST
#include "polity.cpp"

int main() {
    using namespace polity;
    for (int d=0;d<Modes38;++d) {
        World38 a(281001,d),b(281001,d);
        a.advance37(17777);
        Save saved;
        archive38(a,saved);
        Load l{istringstream(saved.stream.str())};
        archive38(b,l);
        a.advance37(35555);
        b.advance37(35555);
        Save first,second;
        archive38(a,first);
        archive38(b,second);
        assert(first.stream.str()==second.stream.str());
        ostringstream result;
        b.census38(result);
    }
    World38 w(281000,Enabled);
    auto& a=*w.live.at(1);
    auto& r=w.records[a.pos];
    auto& g=w.agents.at(1);
    auto& store=w.stores[a.pos];
    Parcel parcel{1,1,2};
    w.sites[a.pos]={1,2,3};
    r={2,4,2,0,0,0};
    g.mark=4;
    assert(!w.denied(a,store,parcel));
    g.mark=5;
    assert(w.denied(a,store,parcel));
    r.rule=128;
    g.rule=64;
    w.agents.at(3).rule=255;
    assert(!w.denied(a,store,parcel));
    assert(w.m.appeals==1 && w.m.overrides==1);
    w.mode=NoMediators;
    assert(w.denied(a,store,parcel));
    World38 baseline(281000,Reference37);
    Society old(281000,OpenWorld);
    baseline.advance37(51200);
    old.advance37(51200);
    Save original,replica;
    archive37(old,original);
    archive37(baseline,replica);
    assert(original.stream.str()==replica.stream.str());
}
