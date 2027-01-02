#define LEXICON_TEST
#include "lexicon.cpp"

int main() {
    using namespace lexicon;
    assert(predict({},-1)==-1 && predict({1,3,3,1},2)==2);
    assert(predict({1,2,4,0},1)==2);
    for (int d=0;d<Count39;++d) {
        World39 a(291001,d),b(291001,d);
        a.advance37(17777);
        Save saved;
        archive39(a,saved);
        Load l{istringstream(saved.stream.str())};
        archive39(b,l);
        a.advance37(35555);
        b.advance37(35555);
        Save first,second;
        archive39(a,first);
        archive39(b,second);
        assert(first.stream.str()==second.stream.str());
        ostringstream result;
        b.census39(result);
    }
    World39 baseline(291000,Classic);
    World38 old(291000,Enabled);
    baseline.advance37(51200);
    old.advance37(51200);
    Save original,replica;
    archive38(old,original);
    archive38(baseline,replica);
    assert(original.stream.str()==replica.stream.str());

    World39 w(291000,Open39);
    auto& l=w.minds.at(1);
    auto& s=w.minds.at(2);
    s.talk=15;
    s.usage[1]={7,2,0};
    l.response=2;
    l.query=0;
    w.agents.at(1).rule=240;
    assert(!w.signal38(1,2,true,false)); // Cannot learn from the future
    assert(l.heard[7][1]==1);
    assert(w.signal38(1,2,true,false));
    l.context={};
    assert(w.signal38(1,2,true,false));
    assert(w.stats[9]==1);
    Listener fresh;
    assert(fresh.usage[0].word==-1);
    w.learn(fresh,3,{4,2,0},0);
    assert(fresh.usage[3].word==-1);
    fresh.copy=8;
    w.learn(fresh,3,{4,2,0},0);
    assert(fresh.usage[3].word==4 && fresh.usage[3].depth==1);
}
