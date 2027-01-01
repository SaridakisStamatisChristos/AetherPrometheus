#include "frontier_state.hpp"
#include "frontier_frame.hpp"
#ifndef FRONTIER_TEST
int main(int argc,char** argv) try {
    using namespace frontier;
    require(argc>=4);
    int d=number(argv[2],0,Designs34-1);
    string op(argv[1]);
    if (op=="batch" && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{241000,242000}) for (int i=shard;i<24;i+=4) {
            Universe w(base+i,d);
            for (int t=512;t<=(d==0 ? 16384 : 4096);t+=512) {
                w.until(t*scale);
                w.census34(cout);
            }
        }
    } else if (op=="fork" && argc==4) {
        int shard=number(argv[3],0,3);
        require(d==0);
        for (int base:{241000,242000}) for (int i=shard;i<24;i+=4) {
            Universe original(base+i,0);
            original.until(2048*scale);
            Save saved;
            archive34(original,saved);
            for (int arm=0;arm<Designs34;++arm) {
                Universe branch(base+i,0);
                Load copy{istringstream(saved.stream.str())};
                archive34(branch,copy);
                branch.design=arm;
                if (arm==StaticWeights)
                    for (auto& pair:branch.brains) for (auto& n:pair.second.nodes) n.learned=0;
                if (arm==NoWorks)
                    for (auto& patch:branch.terrain) patch.structure=0;
                if (arm==frontier::FixedRate)
                    for (auto& pair:branch.brains) pair.second.rate=4;
                for (int t=2176;t<=2560;t+=128) {
                    branch.until(t*scale);
                    branch.census34(cout);
                }
            }
        }
    } else if (argc>=5) {
        Universe w(number(argv[3],1,1000000),d);
        int stop=number(argv[4],0,1000000);
        if (op=="run" && argc==6) {
            string path=argv[5];
            if (filesystem::exists(path)) resume34(w,path);
            require(w.now<=stop*scale);
            while (w.now<stop*scale) {
                w.until(min(stop*scale,w.now+512*scale));
                checkpoint34(w,path);
            }
            if (!stop) checkpoint34(w,path);
            w.census34(cout);
        } else if (op=="view" && argc==6) {
            int interval=number(argv[5],1,1000000);
            frame34(w);
            while (w.now<stop*scale) {
                w.until(min(stop*scale,w.now+interval*scale));
                frame34(w);
            }
        } else if (op=="ledger" && argc==5) {
            w.ledger=&cout;
            w.until(stop*scale);
            w.census34(cerr);
        } else throw runtime_error("expected run MODE SEED STOP FILE, view MODE SEED STOP INTERVAL or ledger MODE SEED STOP");
    } else throw runtime_error("expected batch MODE SHARD");
} catch (const exception& e) {
    cerr<<e.what()<<'\n';
    return 1;
}
#endif
