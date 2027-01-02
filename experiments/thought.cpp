// The prior social ecology stays active. No metric below enters selection.
#define LEXICON_TEST
#include "lexicon.cpp"

namespace thought {
using namespace lexicon;
enum Arm40 { Full40, Legacy39, NoModel, NoReview, NoArchive40, Scramble,
             NoChunks, ObserveOnly, Critic, Syntax40, Both40, SinglePass40, Pairs40, Integrated40, Arms40 };
int distance40(int x,int y) { return __builtin_popcount(unsigned(x^y)); }

// A category holds separate empirical transition hypotheses for each proposal.
struct Forecast {
    int examples=0,estimate=0;
    array<int,8> votes{};
    void see(int x) {
        ++examples;
        for (int i=0;i<8;++i) {
            votes[i]+=bit(x,i)?1:-1;
            if (votes[i]>0) estimate|=1<<i;
            if (votes[i]<0) estimate&=~(1<<i);
        }
    }
};
struct Category {
    int center=0;
    Forecast future[2];
};
struct Concept {
    int mask=0,author=0;
};
struct Letter {
    int writer=0,time=0,source=0,truth=0,length=0;
    array<int,8> text{};
};
struct Board {
    array<Concept,16> key{};
    Letter note;
    // Ordered local productions. Nonterminals may expand into earlier pairs.
    array<int,8> rules{};
    array<int,256> frequency{};
    int productions=0;
};
struct Mind40 {
    int target=0,radius=0,habits=0;
    int count=0,last=-1,place=-1,category=0,proposal=0,prediction=0;
    int recurrent=0;
    // Private dispute between a transition forecast and persistence.
    // Each bit keeps a separate record of which forecaster was less wrong.
    int raw=0,grammar=0;
    array<int,8> advantage{};
    int revise(int x,int guess) const {
        for (int i=0;i<8;++i) if (advantage[i]<=0)
            guess=(guess&~(1<<i))|(x&(1<<i));
        return guess;
    }
    void challenge(int observed) {
        for (int i=0;i<8;++i) {
            int delta=bit(last^observed,i)-bit(raw^observed,i);
            advantage[i]=clamp(advantage[i]+delta,-8,8);
        }
    }
    array<Category,8> categories{};
    int nearest(int x) const {
        int best=0;
        for (int i=1;i<count;++i)
            if (distance40(categories[i].center,x)<distance40(categories[best].center,x)) best=i;
        return best;
    }
    int project(int x,int action,bool critic=false) const {
        auto& f=categories[nearest(x)].future[action];
        int guess=f.examples?f.estimate:x;
        return critic?revise(x,guess):guess;
    }
    // A second pass feeds each imagined observation through the same model.
    int prefer(int x,int review,int extra,bool critic=false) const {
        int score[2]{};
        for (int k=0;k<2;++k) {
            int y=project(x,k,critic);
            score[k]=2*distance40(y,target);
            if (review) score[k]+=min(distance40(project(y,0,critic),target),
                                      distance40(project(y,1,critic),target));
            if (k && extra>=0) score[k]+=distance40(extra,target)-distance40(x,target);
        }
        return score[0]==score[1]?-1:int(score[1]<score[0]);
    }
};

struct World40 : World39 {
    int arm40;
    mt19937 ideas;
    map<int,Mind40> thinkers;
    array<Board,area> boards{};
    array<long long,32> metrics{};
    ostream* diary=nullptr;
    World40(int seed40,int d):World39(seed40,Open39),arm40(d),ideas(seed40+40000000) {
        for (auto& pair:live) {
            auto& g=thinkers[pair.first];
            g.target=ideas()%256;
            g.radius=ideas()%4;
            g.habits=ideas()%8;
            if (syntax()) g.grammar=ideas()%256;
        }
    }
    bool syntax() const { return arm40==Syntax40 || arm40==Both40; }
    void newborn(lives::Individual& a) override {
        World39::newborn(a);
        auto& c=thinkers[created];
        auto& g=thinkers.at(a.id);
        c.target=g.target; c.radius=g.radius; c.habits=g.habits;
        c.grammar=g.grammar;
        if (syntax() && ideas()%4==0) c.grammar^=1<<(ideas()%8);
        if (ideas()%4==0) {
            int n=ideas()%13;
            if (n<8) c.target^=1<<n;
            else if (n<10) c.radius^=1<<(n-8);
            else c.habits^=1<<(n-10);
        }
    }
    void remains(lives::Individual& a) override {
        thinkers.erase(a.id);
        World39::remains(a);
    }
    int scene(int p) const {
        return (h.food[0][p]>=4)+2*(h.food[1][p]>=4)+4*(h.wear[p]>=4)
            +8*(h.occupants[p]>1)+16*(stores[p].level>0)+32*(!stores[p].goods.empty())
            +64*(records[p].author!=0)+128*(floor[p].id!=0);
    }
    // A board holds local conventions. Meanings are demonstrated by marking
    // parts of a present scene. A delayed message carries only token indices.
    static int decode(const Board& b,const Letter& n,int shift,int grammar=0) {
        int x=0;
        for (int i=0;i<n.length;++i) {
            int symbol=(n.text[i]+shift)%16;
            int y=b.key[symbol].mask;
            int op=i?(grammar>>(2*(symbol%4)))&3:0;
            if (op==0) x|=y;
            if (op==1) x&=y;
            if (op==2) x&=~y;
            if (op==3) x=y;
        }
        return x;
    }
    void demonstrate(Board& b,int id,int x,int start) {
        if (!x) return;
        for (auto& c:b.key) if (c.mask==x) return;
        for (int i=0;i<16;++i) {
            auto& c=b.key[(i+start)%16];
            if (!c.mask) {
                c={x,id};
                ++metrics[10];
                metrics[11]+=distance40(x,0)>1;
                return;
            }
        }
    }
    static Letter compose(const Board& b,int id,int t,int p,int x) {
        Letter n{id,t,p,x,0,{}};
        while (x) {
            int best=-1,size=0;
            for (int i=0;i<16;++i) {
                int m=b.key[i].mask;
                if ((m&x)==m && distance40(m,0)>size) {
                    best=i;
                    size=distance40(m,0);
                }
            }
            if (best<0) break;
            n.text[n.length++]=best;
            x^=b.key[best].mask;
        }
        return n;
    }
    static void reduce(Letter& n,int i,int symbol) {
        n.text[i]=symbol;
        for (int k=i+1;k+1<n.length;++k) n.text[k]=n.text[k+1];
        --n.length;
    }
    static Letter express(const Board& b,int id,int t,int p,int x) {
        Letter n{id,t,p,x,0,{}};
        for (int i=0;i<8;++i) if (b.key[i].mask&x) n.text[n.length++]=i;
        for (int k=0;k<b.productions;++k)
            for (int i=0;i+1<n.length;++i)
                if (16*n.text[i]+n.text[i+1]==b.rules[k]) reduce(n,i,k+8);
        return n;
    }
    void induce(Board& b,int id,int x) {
        if (b.productions==8) return;
        auto sample=express(b,id,now,0,x);
        for (int i=0;i+1<sample.length;++i) {
            int left=sample.text[i],right=sample.text[i+1],pair=16*left+right;
            if (++b.frequency[pair]<3) continue;
            int k=b.productions++;
            b.rules[k]=pair;
            b.key[8+k]={b.key[left].mask|b.key[right].mask,id};
            ++metrics[10];
            ++metrics[11];
            break;
        }
    }
    int exchange40(int id,Mind40& g,int p,int x,int start,int write) {
        if (arm40==NoArchive40) return -1;
        auto& b=boards[p];
        auto& n=b.note;
        int direction=-1;
        // Only source and symbols are available to the policy. Truth is audit-only.
        if (n.writer && n.writer!=id && now-n.time<=3200) {
            for (int d=0;d<4;++d) if (land::step(p,d)==n.source) direction=d;
        }
        int decoded=-1;
        if (direction>=0) {
            decoded=decode(b,n,arm40==Scramble,g.grammar);
            ++metrics[13];
            metrics[14]+=n.length>1;
            metrics[15]+=decoded==n.truth;
            metrics[16]+=decode(b,n,1,g.grammar)==n.truth;
            metrics[17]+=!live.count(n.writer);
            bool collective=false,legacy=false,chunk=false;
            for (int i=0;i<n.length;++i) {
                auto c=b.key[n.text[i]];
                collective|=c.author!=n.writer;
                legacy|=!live.count(c.author);
                chunk|=distance40(c.mask,0)>1;
            }
            metrics[18]+=collective;
            metrics[19]+=legacy;
            metrics[20]+=chunk;
            metrics[21]+=n.length;
            if (diary) {
                *diary<<"R,"<<now<<','<<id<<','<<p<<','<<n.writer<<','<<n.time<<','<<n.source
                    <<','<<n.truth<<','<<decoded<<','<<n.length;
                for (int i=0;i<n.length;++i) {
                    auto c=b.key[n.text[i]];
                    *diary<<','<<n.text[i]<<','<<c.mask<<','<<c.author;
                }
                *diary<<'\n';
            }
        }
        bool pairs=arm40==Pairs40 || arm40==Integrated40;
        if (bit(g.habits,0)) {
            for (int mask=x;mask;mask&=mask-1) {
                int slot=(start+low(mask))%(pairs?8:16);
                if (pairs) {
                    // Linear probing must wrap inside the terminal half.
                    bool known=false;
                    for (int i=0;i<8;++i) known|=b.key[i].mask==(mask&-mask);
                    if (known) continue;
                    while (b.key[slot].mask) slot=(slot+1)%8;
                }
                demonstrate(b,id,mask&-mask,slot);
            }
            if (pairs) induce(b,id,x);
            else if (arm40!=NoChunks && distance40(g.recurrent,0)>1)
                demonstrate(b,id,g.recurrent,start);
        }
        if (g.last>=0 && g.place!=p && write && bit(g.habits,1)) {
            auto message=pairs?express(b,id,now,g.place,g.last):compose(b,id,now,g.place,g.last);
            if (message.length) {
                b.note=message;
                ++metrics[12];
            }
        }
        return decoded<0?-1:decoded*4+direction;
    }
    int orient(lives::Individual& a,int command) override {
        int base=World39::orient(a,command);
        if (arm40==Legacy39) return base;
        auto& g=thinkers.at(a.id);
        int x=scene(a.pos);
        bool critic=arm40==Critic || arm40==Both40 || arm40==SinglePass40 || arm40==Integrated40;
        ++metrics[0];
        if (g.last>=0) {
            if (critic) g.challenge(x);
            int error=distance40(x,g.prediction);
            ++metrics[1];
            metrics[2]+=distance40(x,g.last);
            metrics[3]+=error;
            metrics[4]+=x==g.prediction;
            if (arm40!=NoModel) {
                auto& f=g.categories[g.category].future[g.proposal];
                int before=f.estimate;
                metrics[5]+=f.examples==0;
                f.see(x);
                metrics[6]+=f.examples>1 && before!=f.estimate;
            }
            g.recurrent=g.last&x;
        }
        int c=g.nearest(x);
        if (!g.count || (g.count<8 && distance40(g.categories[c].center,x)>g.radius)) {
            c=g.count++;
            g.categories[c].center=x;
            ++metrics[7];
        } else {
            ++metrics[8];
            metrics[9]+=g.categories[c].center!=x;
        }
        int start=ideas()%16,write=ideas()%4;
        int msg=exchange40(a.id,g,a.pos,x,start,write);
        int stay=g.project(x,0,critic),go=g.project(x,1,critic);
        int review=arm40!=NoReview && arm40!=SinglePass40;
        int simple=g.prefer(x,0,-1,critic),deep=g.prefer(x,review,-1,critic);
        int choice=msg<0?deep:g.prefer(x,review,msg/4,critic);
        metrics[22]+=stay!=go;
        metrics[23]+=simple!=deep;
        metrics[24]+=choice!=deep;
        auto policy=[&](int decision,int message) {
            if (!bit(g.habits,2) || decision<0 || arm40==ObserveOnly || arm40==NoModel) return base;
            if (!decision) return 0;
            if (message>=0) return 1+message%4+4*(base>4);
            return base?base:1+g.target%4;
        };
        int result=policy(choice,msg);
        metrics[25]+=result!=base;
        metrics[26]+=result!=policy(deep,-1);
        metrics[27]+=policy(simple,-1)!=policy(deep,-1);
        metrics[28]+=result!=0;
        metrics[29]+=g.categories[c].future[result!=0].examples>0;
        metrics[30]+=msg>=0 && result!=policy(deep,-1) && boards[a.pos].note.writer!=a.id;
        metrics[31]+=g.count;
        if (result!=base) copied=-1;
        g.last=x; g.place=a.pos; g.category=c; g.proposal=result!=0;
        if (critic) g.raw=g.project(x,g.proposal);
        g.prediction=result?go:stay;
        if (diary) *diary<<"P,"<<now<<','<<a.id<<','<<a.pos<<','<<x<<','<<c<<','<<stay<<','<<go
            <<','<<base<<','<<result<<','<<g.prediction<<','<<simple<<','<<deep<<','<<choice<<'\n';
        return result;
    }
    void census40(ostream& out) const {
        ostringstream check;
        census39(check);
        require(thinkers.size()==live.size());
        out<<seed<<','<<arm40<<','<<now/scale<<','<<live.size()<<','<<created-N<<','<<moves
           <<','<<m.trades<<','<<stat.shared;
        for (auto v:metrics) out<<','<<v;
        out<<'\n';
    }
};
}
#include "thought_cli.hpp"
