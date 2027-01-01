// External circuits share the v35 food-transfer actuator. They never enter DNA.
#define INVENTION_TEST
#include "invention.cpp"
namespace craft {
using namespace invention;
enum Mode36 { Durable, Absent, Mortal, Exact, NoMerge, NoCarry, WireGenes, Purge, Modes36 };
enum Operation { Personal, Local, Take, Portable, Publish, Revise, Merge, Drop };

int quality(uint32_t key) {
    int n=0;
    for (int m=1;m<16;++m) n+=(m>>((key>>(2*m))&3))&1;
    return n;
}
struct Relic {
    Circuit code;
    int id=0,maker=0,root=0,born=0,last=0,uses=0,depth=0,chain=0;
    uint32_t key=0;
};
struct Skill {
    array<int,8> rules{};
    Relic bag;
    int success=0;
};
struct Metrics {
    long long produced=0,copies=0,edits=0,merges=0,drops=0,uses=0,post=0,
        foreign=0,rediscovered=0,old=0,better=0,worse=0,improved=0,
        cumulative=0,adopted=0,novel=0,imported=0;
    int maxDepth=0,maxAge=0;
};
struct Workshop : Lab {
    int regime,serial=0;
    mt19937 craftRng;
    array<Relic,area> floor{};
    map<int,Skill> skill;
    Metrics counts;
    ostream* log=nullptr;

    Workshop(int s,int m):Lab(s,m==WireGenes ? Wires : Compose),regime(m),craftRng(s+28000000) {
        for (auto& pair:live)
            for (int& v:skill[pair.first].rules) v=craftRng()%8;
    }
    void newborn(lives::Individual& a) override {
        Lab::newborn(a);
        auto& next=skill[created];
        next.rules=skill.at(a.id).rules;
        if (craftRng()%5==0) next.rules[craftRng()%8]=craftRng()%8;
    }
    void remains(lives::Individual& a) override {
        if (log) *log<<now<<",D,"<<a.id<<'\n';
        skill.erase(a.id);
        if (regime==Mortal) {
            for (auto& r:floor) if (r.maker==a.id) r={};
            for (auto& pair:skill) if (pair.second.bag.maker==a.id) pair.second.bag={};
        }
        Lab::remains(a);
    }
    void weather() override {
        Lab::weather();
        if (regime==Purge && day%128==0) {
            for (auto& r:floor) r={};
            for (auto& pair:skill) pair.second.bag={};
        }
    }
    bool make(lives::Individual& a,int op,Relic& spot,Relic& bag) {
        int& reserve=a.body.cell[a.strongest()].energy;
        if (reserve<=16 || (op==Merge && (regime==NoMerge || regime==Exact))) return false;
        if (op==Revise && regime==Exact) return false;
        const Relic* source=bag.id ? &bag : spot.id ? &spot : nullptr;
        const auto& personal=tools.at(a.id);
        Relic r;
        if (op==Publish) source=bag.id ? &bag : nullptr;
        r.code=source ? source->code : personal.code;
        int other=0;
        uint32_t baseline=source ? source->key : personal.key;
        int target=quality(baseline);
        if (op==Revise) {
            r.code.edit(craftRng,capacity);
            ++counts.edits;
        }
        if (op==Merge) {
            if (!bag.id || !spot.id || bag.id==spot.id) return false;
            other=spot.id;
            // Each tool contributes one entire output, including direct wires.
            int side=craftRng()%2;
            array<int,ports+capacity> remap;
            remap.fill(-1);
            int z=r.code.import(spot.code,side ? spot.code.y : spot.code.x,remap);
            if (r.code.gates.size()>capacity) return false;
            r.code.sink(side)=z;
            target=max(target,quality(spot.key));
            ++counts.merges;
        }
        require(r.code.valid());
        reserve-=12;
        spent+=12;
        r.id=++serial;
        r.born=r.last=now;
        r.maker=a.id;
        r.root=a.root;
        r.key=r.code.signature();
        r.depth=1+max(source ? source->depth : 0,other ? spot.depth : 0);
        bool gain=quality(r.key)>target;
        if (source && source->maker!=a.id && gain) r.chain=source->chain+1;
        counts.improved+=gain;
        counts.cumulative+=r.chain>=2;
        counts.novel+=r.key!=baseline && (!other || r.key!=spot.key);
        ++counts.produced;
        counts.maxDepth=max(counts.maxDepth,r.depth);
        if (log) {
            *log<<now<<",B,"<<a.id<<','<<a.root<<','<<a.pos<<','<<r.id<<','
                <<op<<','<<(source ? source->id : 0)<<','<<other<<','<<baseline<<','<<r.key
                <<','<<r.chain<<','<<r.code.x<<','<<r.code.y;
            for (auto g:r.code.gates) *log<<','<<g.a<<','<<g.b;
            *log<<'\n';
        }
        spot=move(r);
        return true;
    }
    int route(lives::Individual& a,int mask) override {
        int native=Lab::route(a,mask);
        if (regime==Absent) return native;
        auto& user=skill.at(a.id);
        auto& bag=user.bag;
        auto& spot=floor[a.pos];
        int op=user.rules[bool(spot.id)+2*bool(bag.id)+4*user.success];
        int& reserve=a.body.cell[a.strongest()].energy;
        Relic* item=nullptr;
        if (op==Take && spot.id && regime!=NoCarry && reserve>8) {
            reserve-=3;
            spent+=3;
            bag=spot;
            bag.last=now;
            bag.uses=0;
            ++counts.copies;
            if (log) *log<<now<<",C,"<<a.id<<','<<a.pos<<','<<bag.id<<'\n';
        }
        if (op==Drop && bag.id) {
            if (log) *log<<now<<",L,"<<a.id<<','<<bag.id<<'\n';
            bag={};
            ++counts.drops;
        }
        // Construction requires an opportunity. Stored tools can be used
        // at every encounter even when a workshop opportunity is absent.
        if (op>=Publish && op<=Merge && craftRng()%32==0)
            make(a,op,spot,bag);
        if (op==Portable && bag.id) item=&bag;
        else if (op!=Personal && op!=Drop && spot.id) item=&spot;
        int result=native;
        if (item) {
            auto& r=*item;
            int age=now-r.born;
            result=r.code.evaluate(mask);
            ++counts.uses;
            counts.post+=!live.count(r.maker);
            counts.foreign+=r.root!=a.root;
            counts.rediscovered+=r.uses && now-r.last>=3200;
            counts.old+=age>=51200;
            counts.maxAge=max(counts.maxAge,age);
            counts.adopted+=r.chain>=2 && a.id!=r.maker;
            counts.imported+=r.id<0;
            int diff=bit(mask,result)-bit(mask,native);
            counts.better+=diff>0;
            counts.worse+=diff<0;
            if (log) *log<<now<<",U,"<<a.id<<','<<a.root<<','<<a.pos<<','<<r.id
                         <<','<<(item==&bag)<<','<<mask<<','<<result<<','<<native<<'\n';
            r.last=now;
            ++r.uses;
        }
        user.success=bit(mask,result);
        return result;
    }
    void exportTools(ostream& out) const {
        for (auto& pair:tools) require(pair.second.code.gates.empty());
        for (auto& r:floor) if (r.id) {
            out<<seed<<','<<r.id<<','<<r.maker<<','<<r.depth<<','<<r.key<<','<<r.code.x<<','<<r.code.y;
            for (auto g:r.code.gates) out<<','<<g.a<<','<<g.b;
            out<<'\n';
        }
    }
    void report(ostream& out) const {
        long long energy=0;
        for (auto& pair:live) energy+=pair.second->body.energy();
        require(energy+land::total(remainsAt)==N*initialEnergy+earned-spent);
        require(skill.size()==live.size() && tools.size()==live.size());
        int n=0,points=0,dead=0,superior=0;
        for (auto& r:floor) if (r.id) {
            ++n;
            points+=quality(r.key);
            dead+=!live.count(r.maker);
            superior+=quality(r.key)>12;
        }
        auto& m=counts;
        out<<seed<<','<<regime<<','<<now/scale<<','<<live.size()<<','<<created-N<<','<<deaths
           <<','<<attempts<<','<<transfers<<','<<n<<','<<points<<','<<dead<<','<<superior
           <<','<<m.produced<<','<<m.copies<<','<<m.edits<<','<<m.merges<<','<<m.drops
           <<','<<m.uses<<','<<m.post<<','<<m.foreign<<','<<m.rediscovered<<','<<m.old
           <<','<<m.better<<','<<m.worse<<','<<m.improved<<','<<m.cumulative<<','<<m.adopted
           <<','<<m.novel<<','<<m.maxDepth<<','<<m.maxAge<<','<<m.imported<<'\n';
    }
};
} // namespace craft
#include "artifacts_cli.hpp"
