// Public records, optional exchange and bilateral memory. No institutional
// measurements are used for reproduction, nutrition or mortality.
#define COMMONS_TEST
#include "commons.cpp"

namespace polity {
using namespace commons;
enum Mode38 { Enabled, Reference37, NoRecords, NoRecall, NoLoans, NoTokens,
              NoReports, NoMediators, Modes38 };
struct Note {
    int id=0,kind=0,hops=0,issuer=0;
};
struct Person {
    int rule=0,mark=0,write=0,read=0,say=0,accept=0;
    int creditor=0,since=0,previous=0,opinion=0;
    Note token;
};
struct Record {
    int author=0,mark=0,rule=0,start=0,last=0,second=0;
};
struct Measures {
    long long writes=0,adoptions=0,legacy=0,changes=0,
        joint=0,permits=0,refusals=0,appeals=0,overrides=0,recall=0,
        loans=0,repaid=0,unpaid=0,issued=0,trades=0,third=0,retired=0,
        messages=0,falsehoods=0,reportEffect=0,reputationEffect=0,alliances=0;
    int maxHops=0;
};

struct World38 : Society {
    int mode;
    mt19937 civic;
    map<int,Person> agents;
    array<Record,area> records{};
    Measures m;
    ostream* events=nullptr;
    World38(int s,int d):Society(s,OpenWorld),mode(d),civic(s+38000000) {
        for (auto& pair:live) {
            auto& g=agents[pair.first];
            g.rule=civic()%256;
            g.mark=civic()%8;
            g.write=civic()%16;
            g.read=civic()%16;
            g.say=civic()%16;
            g.accept=civic()%256;
        }
    }
    void log38(char op,int a,int b,int p,int x=0,int y=0) {
        if (events) *events<<now<<','<<op<<','<<a<<','<<b<<','<<p<<','<<x<<','<<y<<'\n';
    }
    void newborn(lives::Individual& a) override {
        Society::newborn(a);
        auto& g=agents[created];
        auto& parent=agents.at(a.id);
        // Offspring inherit dispositions. Public rules and affiliation must
        // be acquired separately if a local record is to be followed.
        g.write=parent.write; g.read=parent.read;
        g.say=parent.say; g.accept=parent.accept;
        g.mark=civic()%8; g.rule=civic()%256;
        if (civic()%4==0) {
            int k=civic()%4;
            int* locus[]={&g.write,&g.read,&g.say,&g.accept};
            *locus[k]^=1<<(civic()%(k==3?8:4));
        }
        log38('B',created,a.id,live.at(created)->pos);
    }
    void remains(lives::Individual& a) override {
        auto& g=agents.at(a.id);
        m.unpaid+=g.creditor!=0;
        m.retired+=g.token.id!=0;
        log38('D',a.id,g.creditor,a.pos,g.token.id);
        agents.erase(a.id);
        Society::remains(a);
    }
    void weather() override {
        Society::weather();
        if (mode==Reference37) return;
        for (int p=0;p<area;++p) {
            auto& r=records[p];
            if (r.author && day*scale-r.last>12800) {
                log38('E',r.author,0,p,r.mark,r.rule);
                r={};
            }
        }
    }
    static bool vote(int rule,bool same,bool known,bool signal) {
        return bit(rule,same+2*known+4*signal);
    }
    bool denied(lives::Individual& a,const Store& s,const Parcel& parcel) override {
        auto& r=records[a.pos];
        if (!r.author || mode==NoRecords) return Society::denied(a,s,parcel);
        auto& g=agents.at(a.id);
        bool friendMark=r.mark==g.mark;
        bool familiar=g.previous==parcel.owner && g.opinion>0;
        bool ok=vote(r.rule,friendMark,familiar,parcel.owner==a.id);
        if (!ok && mode!=NoMediators) {
            for (int j:sites[a.pos]) if (j!=a.id && j!=parcel.owner) {
                auto& witness=agents.at(j);
                // Both the recorded policy and claimant must allow referral.
                if (bit(r.rule,7) && bit(g.rule,6)) {
                    ++m.appeals;
                    ok=vote(witness.rule,witness.mark==g.mark,witness.previous==a.id,
                            witness.mark==r.mark);
                    m.overrides+=ok;
                    log38('J',a.id,j,a.pos,ok);
                }
                break;
            }
        }
        m.permits+=ok;
        m.refusals+=!ok;
        log38('P',a.id,parcel.owner,a.pos,ok,!Society::denied(a,s,parcel));
        return !ok;
    }
    void publish(lives::Individual& a,Person& g,int& energy) {
        if (mode==NoRecords) return;
        int p=a.pos;
        auto& r=records[p];
        int key=(energy>=192)+2*(h.occupants[p]>1);
        if (r.author && r.author!=a.id && bit(g.read,key) && civic()%4==0) {
            if (g.mark!=r.mark || g.rule!=r.rule) {
                ++m.adoptions;
                m.legacy+=!live.count(r.author);
                g.mark=r.mark;
                g.rule=r.rule;
                log38('A',a.id,r.author,p,g.mark,g.rule);
            }
        }
        if (!bit(g.write,key) || energy<=6 || civic()%16) return;
        bool different=r.author && (r.rule!=g.rule || r.mark!=g.mark);
        bool coauthor=r.author && !different && r.author!=a.id;
        if (r.author && different) ++m.changes;
        if (!r.author || different) r={a.id,g.mark,g.rule,now,now,0};
        if (coauthor && !r.second) {
            ++m.joint;
            r.second=a.id;
        }
        r.last=now;
        energy-=6;
        spent+=6;
        ++m.writes;
        log38('W',a.id,r.author,p,g.mark,g.rule);
    }
    virtual bool signal38(int,int,bool,bool fallback) { return fallback; }
    void encounter(lives::Individual& a,int command,int moved) override {
        Society::encounter(a,command,moved);
        if (mode==Reference37) return;
        int id=a.id,p=a.pos;
        auto& g=agents.at(id);
        int& e=a.body.cell[a.strongest()].energy;
        publish(a,g,e);
        if (g.creditor && (!live.count(g.creditor) || now-g.since>3200)) {
            ++m.unpaid;
            log38('F',id,g.creditor,p);
            g.creditor=0;
        }
        if (mode!=NoTokens && !g.token.id && e>5 && civic()%32==0 && bit(g.write,0)) {
            e-=5;
            spent+=5;
            g.token={int(++m.issued),g.mark,0,id};
            log38('I',id,0,p,g.token.id,g.mark);
        }
        auto& local=sites[p];
        if (local.size()<2) return;
        int j=local[civic()%(local.size()-1)];
        if (j==id) j=local.back();
        auto& peer=*live.at(j);
        auto& f=agents.at(j);
        int& otherEnergy=peer.body.cell[peer.strongest()].energy;
        bool same=g.mark==f.mark;
        bool known=mode!=NoRecall && g.previous==j;
        bool good=known && g.opinion>0;
        bool rich=otherEnergy>=192;
        bool report=mode!=NoReports && bit(f.say,rich+2*same);
        if (mode!=NoReports) {
            ++m.messages;
            m.falsehoods+=report!=rich;
        }
        bool consent=vote(f.rule,same,f.previous==id && f.opinion>0,e>=192);
        report=signal38(id,j,consent,report);
        bool willing=vote(g.rule,same,good,report);
        m.recall+=known;
        m.reputationEffect+=willing!=vote(g.rule,same,false,report);
        m.reportEffect+=willing!=vote(g.rule,same,good,false);
        int result=0;
        if (g.creditor==j && g.since<now && e>24 && willing) {
            e-=24; otherEnergy+=24;
            g.creditor=0;
            ++m.repaid;
            result=1;
            log38('R',id,j,p);
        } else if (willing && consent && g.token.id && !f.token.id &&
                   otherEnergy>16 && bit(f.accept,g.token.kind)) {
            // A mark cannot be eaten or redeemed. A transfer requires
            // bilateral consent and the recipient's own acceptance mask.
            e+=16; otherEnergy-=16;
            f.token=g.token;
            g.token={};
            ++f.token.hops;
            m.maxHops=max(m.maxHops,f.token.hops);
            ++m.trades;
            m.third+=f.token.hops>=2 && f.token.issuer!=j;
            log38('T',id,j,p,f.token.id,f.token.hops);
            result=2;
        } else if (mode!=NoLoans && willing && consent && !f.creditor && e>24) {
            e-=24; otherEnergy+=24;
            f.creditor=id;
            f.since=now;
            ++m.loans;
            result=3;
            log38('L',id,j,p);
        }
        if (mode!=NoRecall) {
            g.previous=j;
            g.opinion=result ? 1 : -1;
            f.previous=id;
            f.opinion=g.opinion;
        }
        if (result && same) {
            ++m.alliances;
            connect(id,j);
        }
    }
    void census38(ostream& out) const {
        long long energy=0;
        int notes=0,debts=0;
        for (auto& pair:live) {
            energy+=pair.second->body.energy();
            auto& g=agents.at(pair.first);
            notes+=g.token.id!=0;
            debts+=g.creditor!=0;
        }
        require(live.size()==agents.size() && energy+land::total(remainsAt)==N*initialEnergy+earned-spent);
        require(debts+m.unpaid+m.repaid==m.loans && notes+m.retired==m.issued);
        out<<seed<<','<<mode<<','<<now/scale<<','<<live.size()<<','<<created-N<<','<<deaths
           <<','<<notes<<','<<debts<<','<<m.writes<<','<<m.adoptions<<','<<m.legacy<<','<<m.changes
           <<','<<m.joint<<','<<m.permits<<','<<m.refusals<<','<<m.appeals<<','<<m.overrides
           <<','<<m.recall<<','<<m.loans<<','<<m.repaid<<','<<m.unpaid<<','<<m.issued<<','<<m.trades
           <<','<<m.third<<','<<m.retired<<','<<m.messages<<','<<m.falsehoods<<','<<m.reportEffect
           <<','<<m.reputationEffect<<','<<m.alliances<<','<<m.maxHops<<','<<groups<<','<<formed<<','<<dissolved
           <<','<<stat.shared<<','<<stat.swaps;
        for (auto& r:records) out<<','<<(r.author ? 1+r.rule+256*r.mark : 0);
        out<<'\n';
    }
};
}
#include "polity_cli.hpp"
