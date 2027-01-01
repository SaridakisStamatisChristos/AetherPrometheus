#define INVENTION_TEST
#include "invention.cpp"

int main() {
    using namespace invention;
    mt19937 rng(35);
    Circuit a,b;
    for (int i=0;i<20000;++i) {
        a.edit(rng,capacity);
        b.edit(rng,capacity);
        if (i%3==0) a.splice(b,rng,capacity);
        assert(a.valid() && b.valid());
        assert(a.evaluate(i%16)==int((a.signature()>>(2*(i%16)))&3));
    }
    for (int e=0;e<Experiments;++e) {
        Lab original(251000,e),restored(251000,e);
        original.until(17777);
        Save saved;
        archive35(original,saved);
        Load input{istringstream(saved.stream.str())};
        archive35(restored,input);
        original.until(35555);
        restored.until(35555);
        Save one,two;
        archive35(original,one);
        archive35(restored,two);
        assert(one.stream.str()==two.stream.str());
        for (auto& pair:restored.tools) {
            assert(pair.second.code.valid());
            assert(pair.second.code.signature()==pair.second.key);
        }
    }
}
