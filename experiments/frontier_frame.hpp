namespace frontier {
void frame34(const Universe& w) {
    cout<<"{\"seed\":"<<w.seed<<",\"time\":"<<w.now/scale<<",\"births\":"<<w.created-N
        <<",\"deaths\":"<<w.deaths<<",\"innovations\":"<<w.serial<<",\"retained\":"<<w.stats.retained
        <<",\"land\":[";
    for (int i=0;i<area;++i) {
        if (i) cout<<',';
        auto& p=w.terrain[i];
        emit(array<int,8>{w.h.food[0][i],w.h.food[1][i],w.h.wear[i],p.structure,
                          p.signal[0],p.signal[1],p.signal[2],p.signal[3]});
    }
    cout<<"],\"life\":[";
    bool first=true;
    for (auto& [id,a]:w.live) {
        if (!first) cout<<',';
        first=false;
        auto& g=w.brains.at(id);
        int learned=0;
        for (auto& n:g.nodes) learned+=n.learned!=0;
        emit(array<int,12>{id,a->pos,a->root,a->depth,a->genes.affinity,a->body.energy(),
             int(g.nodes.size()),g.rate,g.innovation,learned,w.plans.at(id).parent,a->born});
    }
    cout<<"]}\n";
}
} // namespace frontier
