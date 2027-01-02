#include "lexicon_state.hpp"
#ifndef LEXICON_TEST
int main(int argc,char** argv) try {
    using namespace lexicon;
    require(argc>=4);
    int m=number(argv[2],0,Count39-1);
    string op(argv[1]);
    if (op=="batch" && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{291000,292000}) for (int i=shard;i<24;i+=4) {
            World39 w(base+i,m);
            for (int t=128;t<=(m==Open39?16384:4096);t+=128) {
                w.advance37(t*scale);
                w.census39(cout);
            }
        }
    } else if (op=="fork" && argc==4 && m==Open39) {
        int shard=number(argv[3],0,3);
        for (int base:{291000,292000}) for (int i=shard;i<24;i+=4) fork39(base+i);
    } else if (argc>=5) {
        World39 w(number(argv[3],1,1000000),m);
        int stop=number(argv[4],0,1000000)*scale;
        if (op=="run" && argc==6) {
            string path=argv[5];
            if (filesystem::exists(path)) read39(w,path);
            require(w.now<=stop);
            do {
                w.advance37(min(w.now+512*scale,stop));
                write39(w,path);
            } while (w.now<stop);
            w.census39(cout);
        } else if (op=="trace" && (argc==5 || argc==6)) {
            w.speech=&cout;
            ofstream ledger;
            if (argc==6) {
                ledger.exceptions(ios::badbit|ios::failbit);
                ledger.open(argv[5]);
                w.events=&ledger;
            }
            w.advance37(stop);
            w.census39(cerr);
        } else throw runtime_error("expected run MODE SEED STOP FILE or trace MODE SEED STOP");
    } else throw runtime_error("unknown operation");
} catch (const exception& e) {
    cerr<<e.what()<<'\n';
    return 1;
}
#endif
