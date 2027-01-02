#define AGENCY_TEST
#include "agency.cpp"

int main() {
    using namespace agency;
    for (int d=0;d<Arms41;++d) {
        World41 a(311001,d),b(311001,d);
        a.advance37(17777);
        Save saved;
        archive41(a,saved);
        Load l{istringstream(saved.stream.str())};
        archive41(b,l);
        a.advance37(35555);
        b.advance37(35555);
        Save first,second;
        archive41(a,first);
        archive41(b,second);
        assert(first.stream.str()==second.stream.str());
        ostringstream result;
        b.census41(result);
    }
    World40 old(311000,Integrated40);
    World41 baseline(311000,Legacy40);
    old.advance37(51200);
    baseline.advance37(51200);
    Save original,replica;
    archive40(old,original);
    archive40(baseline,replica);
    assert(original.stream.str()==replica.stream.str());
    Intention g;
    for (int p=0;p<area;++p) for (int q=0;q<area;++q) {
        int f=reflect(p,q);
        assert(dist(p,q)==dist(p,f) && reflect(p,f)==q);
        if (p!=q) assert(dist(land::step(p,World41::steer(g,p,q,true)),q)==dist(p,q)-1);
    }
    g.ability[1]=-5;
    assert(World41::steer(g,0,13,false)==1);
    assert(World41::steer(g,0,13,true)==2);
    World41 w(311000,Active41);
    auto& a=w.actors.at(1);
    auto& b=w.actors.at(2);
    a.memories[0]={1,1,0,2};
    a.traits=4; b.traits=2;
    w.sites[0]={1,2};
    w.begin41(1,0,2,100,0,0);
    assert(a.via==1);
    w.choose41(2,0,100,1);
    assert(b.goal==2 && a.partner==2 && b.partner==1);
    w.observe41(a,1,1,1,100);
    assert(a.passed && a.via<0);
    w.observe41(a,1,2,0,90);
    assert(b.joined==2 && w.scores[13]==0);
    w.observe41(b,2,2,0,110);
    assert(w.scores[13]==1);
    w.begin41(1,0,2,100,0,0);
    for (int i=0;i<a.patience();++i) w.observe41(a,1,0,0,100);
    assert(a.goal==-1 && a.remember==2);
    a.trial={7,1,1,0,0};
    a.last=0; a.energy=100;
    w.observe41(a,1,0,0,120);
    assert(a.trial.stage==2);
    a.trial.stage=3;
    w.observe41(a,1,0,0,90);
    assert(a.trial.stage==4 && a.trial.verdict==1);
}
