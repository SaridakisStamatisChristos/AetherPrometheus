"""Append-only research program. Resume from a committed generation."""
import argparse
from collections import Counter, defaultdict
from itertools import count
import json
from pathlib import Path
import sqlite3
import time
from discovery import discover, formula, pack, unpack, value
from questions import START, degree, shape, propose, instrument
from observatory import SCHEMA, serve

SCHEMA2 = """
CREATE TABLE IF NOT EXISTS studies(
 id INTEGER PRIMARY KEY, move TEXT, parent_a INTEGER, parent_b INTEGER,
 h INTEGER, k INTEGER, target TEXT, proposal TEXT, method TEXT,
 readings TEXT, level INTEGER, novel INTEGER, exact_new INTEGER, retry INTEGER);
CREATE INDEX IF NOT EXISTS status_age ON events(status,age);
"""


class Frontier:
    def __init__(self,path,seed=42,policy="economical"):
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(SCHEMA+SCHEMA2)
        config = self.db.execute("SELECT * FROM config").fetchone()
        if config is None:
            self.db.execute("INSERT INTO config VALUES(?,?,2)",(seed,policy))
            self.db.commit()
        elif config!=(seed,policy,2):
            self.db.close()
            raise ValueError("use matching seed and policy, and a separate v2 database")
        self.restore(self.db,seed,policy)

    @classmethod
    def shared(cls, db, seed):
        instance = cls.__new__(cls)
        instance.restore(db, seed, "economical")
        return instance

    def restore(self,db,seed,policy):
        self.db = db
        self.seed,self.policy = seed,policy
        self.archive = [(i-3,p) for i,p in enumerate(START)]
        self.published = dict(self.archive)
        self.seen = {shape(p) for p in START}
        self.exact = {tuple(sorted(p.items())) for p in START}
        self.performance = defaultdict(lambda:[0,0,0,0])
        self.pending = {}
        self.age = 0
        for row in self.db.execute("""SELECT id,move,parent_a,parent_b,h,k,target,method,retry,json_array_length(readings),novel
                                      FROM studies ORDER BY id"""):
            self.record(*row)

    def record(self,i,move,a,b,h,k,target,method,retry,spent,novel):
        p = unpack(json.loads(target))
        self.age = i
        self.performance[move][1] += 1
        self.performance[move][2] += spent
        self.performance[move][3] += novel
        if retry:
            self.pending.pop(retry,None)
        if method in ("transfer","interpolation"):
            self.performance[move][0] += 1
            self.seen.add(shape(p))
            key = tuple(sorted(p.items()))
            self.published[i] = p
            if key not in self.exact:
                self.archive.append((i,p))
                self.exact.add(key)
        elif method=="unresolved":
            self.pending[i] = (move,a,b,h,k,p)

    def advance(self, *, embedded=False):
        i = self.age+1
        retry = 0
        level = 4
        if self.policy!="random" and self.pending and i%(16 if self.policy=="economical" else 5)==0:
            retry = next(iter(self.pending))
            move,a,b,h,k,target = self.pending[retry]
            level = 4+i.bit_length()//2
        else:
            move,(a,_),(b,_),h,k,target = propose(self.seed,i,self.archive,self.seen,
                                                  self.performance,self.policy)
        references = [self.published[a],self.published[b]]
        sensor = instrument(move,*references,h,k)
        candidate,method,trace = discover(sensor,references,self.seed*100000+i,level)
        # Exact coefficient comparison checks the entire polynomial identity.
        if candidate is None:
            status = "abstained"
        elif candidate!=target:
            status,method = "rejected","refuted"
        else:
            status = "verified"
        probes = [(x,y,v) for (x,y),v in trace.items()]
        if not all(value(target,x,y)==v for x,y,v in probes):
            raise ArithmeticError("instrument disagrees with symbolic expansion")
        novel = int(status=="verified" and shape(target) not in self.seen)
        distinct = int(status=="verified" and tuple(sorted(target.items())) not in self.exact)
        description = f"{move}({a},{b}) [{h},{k}]"
        name = f"{move} laboratory"
        target_data = json.dumps(pack(target))
        from contextlib import nullcontext
        with (nullcontext(self.db) if embedded else self.db) as db:
            db.execute("INSERT INTO studies VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                       (i,move,a,b,h,k,target_data,json.dumps(None if candidate is None else pack(candidate)),
                        method,json.dumps(probes),level,novel,distinct,retry))
            if embedded:
                self.record(i,move,a,b,h,k,target_data,method,retry,len(probes),novel)
                return status
            db.execute("INSERT OR IGNORE INTO institutes VALUES(?,?,?)",(name,move,i))
            db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                       (i,i,move,description,10 if method=="transfer" else 11,"",
                        formula(candidate) if candidate is not None else "No supported law",
                        status,"[]",None,name))
            claim = f"claim:{i}"
            edges = [(claim,"derived from",f"claim:{a}"),("identity audit",status,claim)]
            if move in ("mix","couple"):
                edges.append((claim,"combined with",f"claim:{b}"))
            if retry:
                edges.append((claim,"reopens",f"claim:{retry}"))
            if novel:
                edges.append((claim,"establishes","new monomial support"))
            db.executemany("INSERT INTO edges VALUES(?,?,?)",edges)
        self.record(i,move,a,b,h,k,target_data,method,retry,len(probes),novel)
        return status

    def summary(self):
        row = self.db.execute("""SELECT count(*),coalesce(sum(novel),0),coalesce(sum(exact_new),0),
            coalesce(sum(retry>0),0),coalesce(sum(method='transfer'),0),
            coalesce(sum(method='refuted'),0),coalesce(sum(method='unresolved'),0),
            coalesce(sum(json_array_length(readings)),0) FROM studies""").fetchone()
        result = dict(zip("attempts structures distinct retries transfer refuted unresolved probes".split(),row))
        result["verified"] = self.age-result["refuted"]-result["unresolved"]
        result["degree"] = max(degree(p) for _,p in self.archive)
        return result


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--db",default="frontier.sqlite")
    parser.add_argument("--policy",choices=["frontier","random","economical"],default="economical")
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--rounds",type=int,default=128,help="additional questions, 0 to continue until interrupted")
    parser.add_argument("--live",action="store_true")
    parser.add_argument("--port",type=int,default=8765)
    opts=parser.parse_args()
    if opts.rounds<0: parser.error("rounds must be nonnegative")
    lab=Frontier(opts.db,opts.seed,opts.policy)
    try:
        if opts.live: serve(opts.db,opts.port)
        for _ in range(opts.rounds) if opts.rounds else count():
            lab.advance()
            if lab.age%64==0: print(lab.summary(),flush=True)
            if opts.live: time.sleep(.25)
        print(lab.summary(),flush=True)
        if opts.live:
            import threading
            threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        lab.db.close()
