"""One reproducible, offline civilization. Run from the repository root."""
import argparse
from contextlib import nullcontext
import json
import math
import random
import sqlite3
import subprocess
import threading
import time
from collections import defaultdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import product
from pathlib import Path
from civilization import Population, effect
from universes import simulate

DOMAINS = {"equations": [1,2,3], "frontier": [1,2,6], "dynamics": [4,5],
           "invariants": [7], "operators": [8,9]}
NAMES = ["", "Symbolic", "Revision", "Invention", "Temporal", "Skeptic",
         "Explorer", "Academy", "Genesis", "Economy", "Transfer", "Newton",
         "Paired", "Random", "Coverage"]
SCHEMA = """
CREATE TABLE IF NOT EXISTS config(seed, policy, version);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, age, domain, topic, engine,
 request, reply, status, truth, witness, institution);
CREATE TABLE IF NOT EXISTS edges(source, relation, target);
CREATE TABLE IF NOT EXISTS institutes(name PRIMARY KEY, domain, founded);
CREATE TABLE IF NOT EXISTS generations(age INTEGER PRIMARY KEY, population);
"""


def instrument(domain, age, seed, engine, library):
    """Generate an anonymous training instrument and an external scoring vector."""
    rng = random.Random(seed*100003+age)
    if domain in ("equations","frontier"):
        k = rng.randrange(3,10)
        side = rng.choice([-1,0,1])
        family = rng.randrange(6)
        def law(x,y):
            if domain=="frontier":
                z = side*x if side else abs(x)
                return x*x+1-y+max(0,z-k)
            return [x*y+x,abs(x-y),x*x+y*y,abs(1-x*x)+y,
                    abs(1-y*y)+x,abs(1-abs(1-x*x)**2)+y][family]
        readings = ([law(x,0) for x in range(-10,11)] if engine==6 else
                    [law(x,y) for x,y in product(range(-7,8),repeat=2)])
        truth = []
        for x,y in product(range(-10,11),[-9,0,9]):
            if domain=="frontier":
                v = x**2+1-y+max(0,(x*side if side else max(x,-x))-k)
            else:
                v = [x*(y+1),max(x-y,y-x),x**2+y**2,abs((x-1)*(x+1))+y,
                     abs((y-1)*(y+1))+x,abs(1-(1-x**2)**2)+y][family]
            truth.append(v)
        topic = f"edge {k} side {side}" if domain=="frontier" else f"system {family}"
    elif domain=="dynamics":
        lag,gain = rng.choice([1,2]),rng.choice([-2,-1,1,2])
        power = rng.choice([2,3])
        readings = [x**power+gain*(b if lag==1 else a)
                    for a,b,x in product(range(-3,4),repeat=3)]
        truth = [(x*x if power==2 else x*x*x)+gain*[a,b][-lag]
                 for x in range(-10,11) for a,b in [(-7,1),(2,-5),(0,0)]]
        topic = f"power {power} lag {lag} gain {gain}"
    elif domain=="invariants":
        family = rng.randrange(4)
        groups = defaultdict(list)
        for i,(x,y) in enumerate(product(range(-3,4),repeat=2)):
            groups[[x*x+y*y,abs(x)+abs(y),max(abs(x),abs(y)),x*y][family]].append(i)
        readings,truth = [0]*49,[0]*49
        for label,group in enumerate(groups.values()):
            rng.shuffle(group)
            for i,j in zip(group,group[1:]+group[:1]):
                readings[i],truth[i] = j,label
        topic = f"orbit {family}"
    else:
        word = rng.choice(["ur","dh","xu","AB","rA","Br","hd","hu","urx","dhr","ArB","dBu","bowl","distance"])
        truth = list(simulate(word,13)) if word not in ("bowl","distance") else [min(12,(x-6)**2 if word=="bowl" else abs(x-6)) for x in range(13)]
        readings = list(effect(word)) if word not in ("bowl","distance") else [min(12,z*z if word=="bowl" else max(z,-z)) for z in range(-6,7)]
        for table in library:
            readings.extend(table)
        topic = word
    return topic,readings,truth


class Observatory:
    def __init__(self,path,seed,policy, *, embedded=False, portable=False):
        self.embedded = embedded
        version = 9 if embedded else 1
        self.db = sqlite3.connect(path)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.executescript(SCHEMA)
        config = self.db.execute("SELECT * FROM config").fetchone()
        if config is None:
            self.db.execute("INSERT INTO config VALUES(?,?,?)",(seed,policy,version))
            self.db.commit()
        elif config!=(seed,policy,version):
            self.db.close()
            raise ValueError("use the original seed and policy or a new database")
        self.seed,self.policy = seed,policy
        state = self.db.execute("SELECT age,population FROM generations ORDER BY age DESC LIMIT 1").fetchone()
        self.pop = Population(seed,"market")
        if state:
            from civilization import School
            self.pop.age = state[0]
            self.pop.schools = [School(**s) for s in json.loads(state[1])]
        if embedded and portable:
            self.worker = None
            return
        self.worker = subprocess.Popen(["target/release/observatory"],text=True,
                                       stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        try:
            for request,reply in self.db.execute("SELECT request,reply FROM events ORDER BY id"):
                if self.ask(request)!=reply:
                    raise RuntimeError("replay divergence: use a matching worker")
        except BaseException:
            self.close()
            raise

    def close(self):
        if self.worker is None:
            self.db.close()
            return
        self.worker.stdin.close()
        self.worker.stdout.close()
        self.worker.wait()
        self.db.close()

    def ask(self,request):
        print(request,file=self.worker.stdin,flush=True)
        line = self.worker.stdout.readline()
        if not line:
            raise RuntimeError("worker failed")
        return line.rstrip()

    def choose(self,domain):
        choices = DOMAINS[domain]
        if self.policy=="rotation":
            return choices[(self.pop.age-1)%len(choices)]
        stats = {e:(n,score) for e,n,score in self.db.execute("""
          SELECT engine,count(*),sum(CASE status WHEN 'verified' THEN 1
          WHEN 'retracted' THEN -2 WHEN 'rejected' THEN -1 ELSE 0 END)
          FROM events WHERE domain=? GROUP BY engine""",(domain,))}
        def rank(e):
            n,score = stats.get(e,(0,0))
            return score/n+math.sqrt(2*math.log(1+self.pop.age)/n) if n else math.inf
        return max(choices,key=rank)

    def advance(self, imported=None):
        self.pop.advance()
        age = self.pop.age
        db = self.db
        with (nullcontext(db) if self.embedded else db):
            if self.worker is None:
                db.execute("INSERT INTO generations VALUES(?,?)",(age,json.dumps([vars(s) for s in self.pop.schools])))
                return
            # One-generation delay. Only a sampled peer review is visible initially.
            for i,reply,truth,domain in db.execute(
                    "SELECT id,reply,truth,domain FROM events WHERE status='provisional'").fetchall():
                got = list(map(int,reply.split("\t")[1].split()))
                bad = next((j for j,x in enumerate(json.loads(truth)) if x!=got[j]),None)
                status = "verified" if bad is None else "retracted"
                db.execute("UPDATE events SET status=?,witness=? WHERE id=?",(status,bad,i))
                db.execute("INSERT INTO edges VALUES(?,?,?)",(f"audit:{age}",status,f"claim:{i}"))
                if bad is not None:
                    db.execute("INSERT OR IGNORE INTO institutes VALUES(?,?,?)",
                               ("Replication "+domain,domain,age))
            for index,culture in enumerate(self.pop.schools):
                cohort = f"school:{index}:{age}"
                genealogy = [(cohort,"defines","operator:"+word) for word in culture.library]
                if age>1:
                    genealogy.append((cohort,"inherits",f"school:{index}:{age-1}"))
                db.executemany("INSERT INTO edges VALUES(?,?,?)",genealogy)
            for domain in DOMAINS:
                e = self.choose(domain)
                active = db.execute("SELECT name FROM institutes WHERE domain=?",(domain,)).fetchall()
                if not active:
                    name = domain+" group"
                    db.execute("INSERT INTO institutes VALUES(?,?,?)",(name,domain,age))
                else:
                    name = active[0][0]
                school = self.pop.schools[age%2]
                library = [effect(w) for w in school.library]
                links = []
                if domain=="operators" and self.policy!="isolated":
                    # Adapt the central slice of verified numerical laws to tank controls.
                    prior = db.execute("""SELECT id,reply FROM events WHERE status='verified'
                        AND domain IN ('equations','frontier') ORDER BY id DESC LIMIT 12""")
                    for parent,reply in prior:
                        v = list(map(int,reply.split("\t")[1].split()))
                        table = tuple(max(0,min(12,v[3*(x+10)+1])) for x in range(-6,7))
                        if table not in library:
                            library.append(table)
                            links.append(parent)
                            if len(links)==3: break
                if domain=="operators" and imported is not None and imported not in library:
                    library.append(imported)
                topic,data,truth = instrument(domain,age,self.seed,e,library)
                request = " ".join(map(str,[e,age,*data]))
                reply = self.ask(request)
                witness = None
                if reply=="?":
                    status = "abstained"
                else:
                    predicted = list(map(int,reply.split("\t")[1].split()))
                    if len(predicted)!=len(truth): raise RuntimeError("invalid output shape")
                    checks = min(len(truth),9 if len(active)>1 else 3)
                    probes = random.Random(age+self.seed*31).sample(range(len(truth)),checks)
                    witness = next((j for j in probes if predicted[j]!=truth[j]),None)
                    status = "provisional" if witness is None else "rejected"
                i = db.execute("""INSERT INTO events(age,domain,topic,engine,request,reply,status,truth,witness,institution)
                    VALUES(?,?,?,?,?,?,?,?,?,?)""",(age,domain,topic,e,request,reply,status,json.dumps(truth),witness,name)).lastrowid
                claim = f"claim:{i}"
                edges = [(name,"sponsors",claim),(claim,"uses",NAMES[e]),(claim,"studies",domain+":"+topic)]
                if domain=="operators":
                    if imported is not None:
                        edges.append((claim,"offered",f"study:{age-1}"))
                    edges.append((claim,"dictionary",f"school:{age%2}:{age}"))
                if status!="abstained":
                    edges.append((active[-1][0] if len(active)>1 else "peer panel",status,claim))
                if age>1: edges.append((claim,"succeeds",f"claim:{i-len(DOMAINS)}"))
                edges.extend((claim,"offered",f"claim:{p}") for p in links)
                db.executemany("INSERT INTO edges VALUES(?,?,?)",edges)
            db.execute("INSERT INTO generations VALUES(?,?)",(age,json.dumps([vars(s) for s in self.pop.schools])))


def snapshot(db):
    db.row_factory = sqlite3.Row
    ages = [dict(row) for row in db.execute("""SELECT age, sum(status='verified') verified,
        sum(status='retracted') retracted,sum(status='rejected') rejected,
        sum(status='abstained') abstained FROM events GROUP BY age ORDER BY age""")]
    claims = [dict(row) for row in db.execute("""SELECT id,age,domain,topic,engine,status,witness,
        institution,reply,truth FROM events ORDER BY id DESC LIMIT 200""")]
    links=defaultdict(list)
    for edge in db.execute("SELECT * FROM edges ORDER BY rowid DESC LIMIT 4500"):
        for node in (edge[0],edge[2]):
            if node.startswith("claim:"):
                links[node].append(list(edge))
    for item in claims:
        item["links"]=links[f"claim:{item['id']}"][:7]
        truth=json.loads(item.pop("truth"))
        if item["witness"] is not None:
            i=item["witness"]
            item["actual"]=truth[i]
            item["predicted"]=int(item["reply"].split("\t")[1].split()[i])
        item["engine"] = NAMES[item["engine"]]
        item["reply"] = item["reply"].split("\t")[0]
    version=db.execute("SELECT version FROM config").fetchone()[0]
    if version==2:
        for record in ages:
            record["structures"]=0
        for row in db.execute("SELECT id,novel FROM studies WHERE novel=1"):
            ages[row[0]-1]["structures"]=1
        for item in claims:
            study=db.execute("SELECT method,level,novel,readings,proposal FROM studies WHERE id=?",(item["id"],)).fetchone()
            item["measurement"]=dict(method=study[0],degree=study[1],novel=study[2],reads=len(json.loads(study[3])))
    return dict(version=version,ages=ages,claims=claims,edges=db.execute("SELECT count(*) FROM edges").fetchone()[0],
                schools=[dict(r) for r in db.execute("SELECT * FROM institutes")])


def serve(path,port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path=="/data":
                with sqlite3.connect(path) as db:
                    db.execute("BEGIN")
                    body=json.dumps(snapshot(db)).encode()
                kind="application/json"
            elif self.path=="/":
                body=Path(__file__).with_name("observatory.html").read_bytes()
                kind="text/html; charset=utf-8"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type",kind)
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            self.wfile.write(body)
        def log_message(self,*args):
            pass
    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    print(f"http://127.0.0.1:{server.server_port}",flush=True)
    return server


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--db",default="observatory.sqlite")
    parser.add_argument("--seed",type=int,default=42)
    parser.add_argument("--policy",choices=["adaptive","rotation","isolated"],default="adaptive")
    parser.add_argument("--rounds",type=int,default=64)
    parser.add_argument("--live",action="store_true")
    parser.add_argument("--port",type=int,default=8765)
    opts=parser.parse_args()
    o=Observatory(opts.db,opts.seed,opts.policy)
    try:
        if opts.live:
            serve(opts.db,opts.port)
        for _ in range(opts.rounds):
            o.advance()
            if opts.live: time.sleep(.5)
        print(o.pop.age,list(o.db.execute("SELECT status,count(*) FROM events GROUP BY status")),flush=True)
        if opts.live:
            threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        o.close()
