#define ARTIFACT_TEST
#include "artifacts.cpp"

int main() {
    using namespace craft;
    for (int m=0;m<Modes36;++m) {
        Workshop a(261001,m),b(261001,m);
        a.until(17777);
        Save s;
        archive36(a,s);
        Load l{istringstream(s.stream.str())};
        archive36(b,l);
        a.until(32222);
        b.until(32222);
        Save first,second;
        archive36(a,first);
        archive36(b,second);
        assert(first.stream.str()==second.stream.str());
        ostringstream check;
        b.report(check);
    }
    Workshop w(261000,Durable);
    auto& a=*w.live.at(1);
    auto& b=*w.live.at(2);
    auto& spot=w.floor[a.pos];
    auto& bag=w.skill.at(a.id).bag;
    assert(w.make(a,Publish,spot,bag));
    int id=spot.id;
    bag=spot;
    assert(w.make(b,Publish,spot,w.skill.at(b.id).bag));
    assert(w.make(a,Merge,spot,bag));
    assert(spot.depth==2 && bag.id==id && spot.id!=id);
    assert(a.body.energy()==initialEnergy-24 && w.spent==36);
    int position=a.pos;
    w.remains(a);
    assert(w.floor[position].id && !w.skill.count(1));
    Workshop shortLived(261000,Mortal);
    auto& p=*shortLived.live.at(1);
    auto& item=shortLived.floor[p.pos];
    assert(shortLived.make(p,Publish,item,shortLived.skill.at(1).bag));
    shortLived.skill.at(2).bag=item;
    shortLived.remains(p);
    assert(!item.id && !shortLived.skill.at(2).bag.id);
}
