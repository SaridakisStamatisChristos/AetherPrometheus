#define COMMONS_TEST
#include "commons.cpp"

int main() {
    using namespace commons;
    for (int d=0;d<Arms37;++d) {
        Society a(271001,d),b(271001,d);
        a.advance37(17777);
        Save saved;
        archive37(a,saved);
        Load l{istringstream(saved.stream.str())};
        archive37(b,l);
        a.advance37(35555);
        b.advance37(35555);
        Save first,second;
        archive37(a,first);
        archive37(b,second);
        assert(first.stream.str()==second.stream.str());
        ostringstream result;
        b.census(result);
    }
    Society w(271000,OpenWorld);
    for (int i=0;i<3;++i) {
        w.stores[5].level=2;
        w.windows[5].visits={{1,2},{2,2}};
        w.windows[5].shares=1;
        w.connect(1,2);
        w.connect(3,2);
        w.observe();
    }
    assert(w.settled==1 && w.groups==1 && w.formed==1);
    w.observe();
    assert(w.settled==0 && w.groups==0 && w.dissolved==1);
    w.advance37(64000);
    auto previous=w.stat;
    w.shock=6;
    w.advance37(70000);
    assert(previous.puts==w.stat.puts && previous.takes==w.stat.takes);
}
