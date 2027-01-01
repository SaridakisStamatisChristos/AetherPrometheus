#define FRONTIER_TEST
#include "frontier.cpp"

int main() {
    using namespace frontier;
    for (int d=0;d<Designs34;++d) {
        Universe original(241002,d),copy(241002,d);
        original.until(17777);
        Save saved;
        archive34(original,saved);
        Load input{istringstream(saved.stream.str())};
        archive34(copy,input);
        original.until(35555);
        copy.until(35555);
        Save first,second;
        archive34(original,first);
        archive34(copy,second);
        assert(first.stream.str()==second.stream.str());
        map<int,int> counts;
        for (auto& pair:copy.brains) {
            auto& g=pair.second;
            if (g.innovation) ++counts[g.innovation];
            assert(!g.nodes.empty() && g.nodes.size()<=maxNodes);
        }
        assert(counts.size()==copy.innovations.size());
        for (auto& p:counts) assert(copy.innovations.at(p.first).carriers==p.second);
    }
    Universe u(241000,0);
    auto& a=*u.live.at(1);
    auto& g=u.brains.at(1);
    auto& x=u.terrain[a.pos];
    g.nodes={{12,0,0,-1,1,1}};
    x.sender[0]=1;
    x.signal[0]=3;
    u.orient(a,0);
    assert(g.output==0);
    x.sender[0]=2;
    u.orient(a,0);
    assert(g.output==2 && u.stats.signalEffects==1);
    g.previous=128;
    u.orient(a,0);
    assert(g.nodes[0].learned==1);
    x.structure=2;
    x.builder=100000;
    u.h.food[0][a.pos]=0;
    u.h.food[1][a.pos]=8;
    u.weather();
    assert(u.stats.legacy==1 && u.stats.converted==1);
}
