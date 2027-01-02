#include "agency_state.hpp"
#ifndef AGENCY_TEST
int main(int argc,char** argv) try {
    using namespace agency;
    require(argc>=4);
    int m=number(argv[2],0,Arms41-1);
    string op(argv[1]);
    if (op=="batch" && argc==4) {
        int shard=number(argv[3],0,3);
        for (int base:{311000,312000}) for (int i=shard;i<24;i+=4) {
            World41 w(base+i,m);
            for (int t=128;t<=(m==Active41?16384:4096);t+=128) {
                w.advance37(t*scale);
                w.census41(cout);
            }
        }
    } else if ((op=="fork" || op=="paired") && argc==4 && m==Active41) {
        int shard=number(argv[3],0,3);
        for (int base:{311000,312000}) for (int i=shard;i<24;i+=4) {
            if (op=="fork") fork41(base+i);
            else paired41(base+i);
        }
    } else if (argc>=5) {
        World41 w(number(argv[3],1,1000000),m);
        int stop=number(argv[4],0,1000000)*scale;
        if (op=="run" && argc==6) {
            string path=argv[5];
            if (filesystem::exists(path)) read41(w,path);
            require(w.now<=stop);
            do {
                w.advance37(min(w.now+512*scale,stop));
                write41(w,path);
            } while (w.now<stop);
            w.census41(cout);
        } else if (op=="trace" && (argc==5 || argc==6)) {
            w.history41=&cout;
            ofstream ledger;
            if (argc==6) {
                ledger.exceptions(ios::badbit|ios::failbit);
                ledger.open(argv[5]);
                w.events=&ledger;
            }
            w.advance37(stop);
            w.census41(cerr);
        } else throw runtime_error("expected run MODE SEED STOP FILE or trace MODE SEED STOP");
    } else throw runtime_error("unknown operation");
} catch (const exception& e) {
    cerr<<e.what()<<'\n';
    return 1;
}
#endif
