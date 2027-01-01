#include "invention_state.hpp"
#ifndef INVENTION_TEST
int main(int argc,char** argv) try {
    using namespace invention;
    require(argc>=4);
    int e=number(argv[2],0,Experiments-1);
    string op(argv[1]);
    if (op=="batch" && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{251000,252000}) for (int i=shard;i<24;i+=4) {
            Lab w(base+i,e);
            w.sample(cout);
            for (int t:{512,2048,4096,16384}) {
                if (t==16384 && e!=Compose) break;
                w.until(t*scale);
                w.sample(cout);
            }
            if (e==Compose) w.circuits(cerr);
        }
    } else if (op=="trial" && argc==5) {
        int shard=number(argv[3],0,3);
        require(e==Compose);
        ifstream file(argv[4]);
        Circuit champion;
        int n;
        require(bool(file>>champion.x>>champion.y>>n) && n>=0 && n<=capacity);
        champion.gates.resize(n);
        for (auto& g:champion.gates) require(bool(file>>g.a>>g.b));
        require(champion.valid());
        for (int base:{251000,252000,253000}) for (int i=shard;i<24;i+=4) {
            Lab w(base+i,e);
            w.until(16384*scale);
            trials35(w,champion);
        }
    } else if (argc>=5) {
        Lab w(number(argv[3],1,1000000),e);
        int stop=number(argv[4],0,1000000)*scale;
        if (op=="run" && argc==6) {
            string path=argv[5];
            if (filesystem::exists(path)) read35(w,path);
            require(w.now<=stop);
            do {
                w.until(min(stop,w.now+512*scale));
                write35(w,path);
            } while (w.now<stop);
            w.sample(cout);
        } else if (op=="lineage" && argc==5) {
            w.ancestry=&cout;
            w.until(stop);
            w.circuits(cerr);
        } else if (op=="view" && argc==6) {
            int stride=number(argv[5],1,1000000)*scale;
            frame34(w);
            while (w.now<stop) {
                w.until(min(stop,w.now+stride));
                frame34(w);
            }
        } else throw runtime_error("expected run MODE SEED STOP FILE, lineage MODE SEED STOP or view MODE SEED STOP INTERVAL");
    } else throw runtime_error("unknown operation");
} catch (const exception& e) {
    cerr<<e.what()<<'\n';
    return 1;
}
#endif
