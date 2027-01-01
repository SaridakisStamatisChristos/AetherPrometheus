#include "artifacts_state.hpp"
#ifndef ARTIFACT_TEST
int main(int argc,char** argv) try {
    using namespace craft;
    require(argc>=4);
    int m=number(argv[2],0,Modes36-1);
    string op(argv[1]);
    if (op=="batch" && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{261000,262000}) for (int i=shard;i<24;i+=4) {
            Workshop w(base+i,m);
            for (int t:{512,2048,4096,16384}) {
                if (t==16384 && m!=Durable && m!=WireGenes) break;
                w.until(t*scale);
                w.report(cout);
                if (m==WireGenes && t==16384) w.exportTools(cerr);
            }
        }
    } else if (op=="transfer" && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{261000,262000}) for (int i=shard;i<24;i+=4) {
            Workshop w(base+i,m);
            w.until(4096*scale);
            transplant36(w);
        }
    } else if (argc>=5) {
        Workshop w(number(argv[3],1,1000000),m);
        int stop=number(argv[4],0,1000000)*scale;
        if (op=="run" && argc==6) {
            string path=argv[5];
            if (filesystem::exists(path)) read36(w,path);
            require(w.now<=stop);
            do {
                w.until(min(stop,w.now+512*scale));
                write36(w,path);
            } while (w.now<stop);
            w.report(cout);
        } else if (op=="trace" && argc==5) {
            w.log=&cout;
            w.until(stop);
            w.report(cerr);
        } else if (op=="view" && argc==6) {
            int stride=number(argv[5],1,1000000)*scale;
            museum(w);
            while (w.now<stop) {
                w.until(min(stop,w.now+stride));
                museum(w);
            }
        } else throw runtime_error("expected run MODE SEED STOP FILE, trace MODE SEED STOP or view MODE SEED STOP INTERVAL");
    } else throw runtime_error("unknown operation");
} catch (const exception& e) {
    cerr<<e.what()<<'\n';
    return 1;
}
#endif
