#include "commons_state.hpp"
#ifndef COMMONS_TEST
int main(int argc,char** argv) try {
    using namespace commons;
    require(argc>=4);
    int m=number(argv[2],0,Arms37-1);
    string op(argv[1]);
    if (op=="batch" && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{271000,272000}) for (int i=shard;i<24;i+=4) {
            Society w(base+i,m);
            for (int t:{512,2048,4096,16384}) {
                if (t==16384 && m!=OpenWorld) break;
                w.advance37(t*scale);
                w.census(cout);
            }
        }
    } else if (op=="fork" && argc==4 && m==OpenWorld) {
        int shard=number(argv[3],0,3);
        for (int base:{271000,272000}) for (int i=shard;i<24;i+=4) fork37(base+i);
    } else if (argc>=5) {
        Society w(number(argv[3],1,1000000),m);
        int stop=number(argv[4],0,1000000)*scale;
        if (op=="run" && argc==6) {
            string path=argv[5];
            if (filesystem::exists(path)) read37(w,path);
            require(w.now<=stop);
            do {
                w.advance37(min(w.now+512*scale,stop));
                write37(w,path);
            } while (w.now<stop);
            w.census(cout);
        } else if (op=="trace" && (argc==5 || argc==6)) {
            w.journal=&cout;
            ofstream tools;
            if (argc==6) {
                tools.exceptions(ios::badbit|ios::failbit);
                tools.open(argv[5]);
                w.log=&tools;
            }
            w.advance37(stop);
            w.census(cerr);
        } else if (op=="view" && argc==6) {
            int treatment=number(argv[5],0,6);
            frame37(w);
            while (w.now<stop) {
                if (w.now>=204800) w.shock=treatment;
                w.advance37(min(w.now+3200,stop));
                frame37(w);
            }
        } else throw runtime_error("expected run MODE SEED STOP FILE, trace MODE SEED STOP or view MODE SEED STOP TREATMENT");
    } else throw runtime_error("unknown operation");
} catch (const exception& e) {
    cerr<<e.what()<<'\n';
    return 1;
}
#endif
