#define LIVES_TEST
#include "lifetimes.cpp"
#include <sstream>

int main() {
    using namespace lives;
    for (int arm=0;arm<Arms32;++arm) {
        Ecosystem a(221000,arm),b(221000,arm);
        for (int t:{0,79,80,120,999,3200,12075,25600}) {
            a.until(t);
            assert(a.live.size()==a.queue.size());
            Grid count{};
            auto events=a.queue;
            set<int> pending;
            while (!events.empty()) {
                auto [time,id]=events.top();
                events.pop();
                assert(time>t && pending.insert(id).second && a.live.count(id));
            }
            for (const auto& entry:a.live) {
                auto& x=*entry.second;
                assert(&x.body.dna==&x.genes.dna && x.body.energy()>0);
                assert(x.born<=t && x.id>=x.root);
                ++count[x.pos];
            }
            assert(count==a.h.occupants);
            assert(a.created-a.deaths==int(a.live.size()));
            if (t<80) assert(a.actions==0 && a.created==N);
            ostringstream row;
            a.snapshot(row);
        }
        b.until(25600);
        ostringstream x,y;
        a.snapshot(x);
        b.snapshot(y);
        assert(x.str()==y.str() && a.h.food[0]==b.h.food[0] && a.h.wear==b.h.wear);
        if (arm==Sterile) {
            a.until(100000);
            assert(a.created==N);
            assert(a.live.empty());
            auto last=a.last;
            a.until(200000);
            assert(a.last==last && a.live.empty());
        }
    }
    Ecosystem w(221012,Open);
    auto& a=*w.live.at(1);
    a.genes.threshold=0;
    a.genes.gates=15;
    auto& cell=a.body.cell[center];
    cell.energy=447;
    w.bud(a,1);
    assert(w.created==N);
    cell.energy=448;
    w.bud(a,1);
    auto& child=*w.live.at(N+1);
    assert(child.body.energy()+cell.energy+birthFee==448);
    assert(child.depth==1 && child.root==1 && w.spent==birthFee);
}
