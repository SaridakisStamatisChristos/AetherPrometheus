#define THOUGHT_TEST
#include "thought.cpp"

int main() {
    using namespace thought;
    for (int d=0;d<Arms40;++d) {
        World40 a(301001,d),b(301001,d);
        a.advance37(17777);
        Save saved;
        archive40(a,saved);
        Load l{istringstream(saved.stream.str())};
        archive40(b,l);
        a.advance37(35555);
        b.advance37(35555);
        Save first,second;
        archive40(a,first);
        archive40(b,second);
        assert(first.stream.str()==second.stream.str());
        ostringstream result;
        b.census40(result);
    }
    World39 old(301000,Open39);
    World40 baseline(301000,Legacy39);
    old.advance37(51200);
    baseline.advance37(51200);
    Save original,replica;
    archive39(old,original);
    archive39(baseline,replica);
    assert(original.stream.str()==replica.stream.str());

    Mind40 m;
    assert(m.project(7,1)==7);
    m.count=1;
    auto& f=m.categories[0].future[1];
    f.see(5);
    assert(m.project(7,1)==5 && m.project(7,0)==7);
    m.last=7; m.raw=5;
    assert(m.project(7,1,true)==7);
    m.challenge(5);
    assert(m.project(7,1,true)==5);
    f.see(7); f.see(7);
    assert(m.project(7,1)==7);
    Board b;
    for (int i=0;i<8;++i) b.key[i]={1<<i,1};
    b.key[8]={3,2};
    for (int x=0;x<256;++x) {
        auto n=World40::compose(b,1,1,1,x);
        assert(n.length<=8 && World40::decode(b,n,0)==x);
        n.truth^=255;
        assert(World40::decode(b,n,0)==x);
    }
    auto n=World40::compose(b,1,1,1,7);
    assert(n.length==2 && n.text[0]==8);
    assert(World40::decode(b,n,0,255)==4);
    swap(n.text[0],n.text[1]);
    assert(World40::decode(b,n,0,255)==3);
    Board grammar;
    for (int i=0;i<8;++i) grammar.key[i]={1<<i,1};
    for (int i=0;i<6;++i) baseline.induce(grammar,2,7);
    assert(grammar.productions==2);
    assert(World40::express(grammar,3,1,1,7).length==1);
    for (int x=0;x<256;++x)
        assert(World40::decode(grammar,World40::express(grammar,3,1,1,x),0)==x);
}
