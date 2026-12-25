"""Portable operators, selection, exchange and durable populations."""
from dataclasses import dataclass, field, asdict
from functools import lru_cache
import json
from pathlib import Path
from random import Random

# Programs are sequences. Uppercase letters name inferred arithmetic primitives.
BASE = "udrhx"
LIMIT = 16


def induce():
    """Choose one exact arithmetic description per observed table by expression cost."""
    tables = [(0,1,1,2,3,4,4,5,6,7,7,8,9),
              (0,2,4,5,7,9,10,12,12,12,12,12,12)]
    found = {}
    for symbol, target in zip("AB", tables):
        candidates = []
        for a in range(1,7):
            for d in range(1,7):
                for b in range(d):
                    effect = tuple(min(12,(a*x+b)//d) for x in range(13))
                    if effect == target:
                        candidates.append((a+b+d,a,b,d))
        found[symbol] = min(candidates)[1:]
    return found


PRIMITIVES = induce()


@lru_cache(maxsize=16384)
def effect(word, n=13):
    if not word:
        return tuple(range(n))
    if len(word)>1:
        last = effect(word[-1],n)
        return tuple(last[x] for x in effect(word[:-1],n))
    def step(x):
        if word=="u": return min(n-1,x+1)
        if word=="d": return max(0,x-1)
        if word=="r": return n-1-x
        if word=="h": return x//2
        if word=="x": return min(n-1,2*x)
        a,b,d = PRIMITIVES[word]
        return min(n-1,(a*x+b)//d)
    return tuple(map(step,range(n)))


def cost(word, library):
    """Minimum number of dictionary calls, with a literal fallback."""
    best = [0]
    for end in range(1,len(word)+1):
        best.append(1+min([best[-1]]+[best[end-len(w)] for w in library
                                        if word.endswith(w,0,end)]))
    return best[-1]


def lessons(rng, index):
    motifs = ["ur","hd","xu","rA"] if index==0 else ["dr","hu","xd","Br"]
    return [rng.choice(motifs)+rng.choice(BASE)+rng.choice(motifs) for _ in range(10)]


@dataclass
class School:
    library: list
    weights: list = field(default_factory=lambda:[1,1,1,1])
    balance: int = 20
    stalls: int = 0
    explorations: int = 0
    changes: int = 0
    trades: int = 0
    restarts: int = 0

    def choose(self, rng, mode, corpus, validation):
        known = {effect(w) for w in self.library}
        candidates = {w[i:j] for w in corpus for i in range(len(w))
                      for j in range(i+2,len(w)+1)}
        candidates = [w for w in sorted(candidates) if effect(w) not in known]
        if not candidates:
            self.stalls += 1
            return
        candidates = rng.sample(candidates,min(12,len(candidates)))
        costs = [cost(w,self.library) for w in corpus]
        features = {}
        for op in candidates:
            table = effect(op)
            novelty = min(sum(a!=b for a,b in zip(table,t)) for t in known)
            gain = sum(c-cost(w,self.library+[op]) for w,c in zip(corpus,costs) if op in w)
            features[op] = (novelty, gain, len(set(table)), -len(op))
        def pick(weights):
            return max(candidates,key=lambda op:sum(a*b for a,b in zip(features[op],weights)))
        if mode=="random":
            choice = candidates[0]
        elif mode=="novelty":
            choice = pick([1,0,0,0])
        else:
            population = [self.weights]
            for _ in range(5):
                mutant = self.weights.copy()
                mutant[rng.randrange(4)] = rng.randint(-5,5)
                population.append(mutant)
            # Fitness functions compete on a fresh research batch. No benchmark labels.
            def utility(weights):
                op = pick(weights)
                return sum(cost(w,self.library)-cost(w,self.library+[op])
                           for w in validation if op in w)
            winner = max(population,key=utility)
            self.changes += int(winner!=self.weights)
            self.weights = winner
            explore = rng.random() < min(.85,.08+.17*self.stalls)
            self.explorations += int(explore)
            choice = candidates[0] if explore else pick(winner)
        gain = sum(cost(w,self.library)-cost(w,self.library+[choice])
                   for w in validation if choice in w)
        self.stalls = 0 if gain else self.stalls+1
        self.library.append(choice)
        if len(self.library)>LIMIT:
            # Keep the six original instruments. Evict a weakly used macro.
            victim = min(self.library[6:],key=lambda op:sum(op in w for w in corpus+validation))
            if self.stalls>=4:
                victim = rng.choice(self.library[6:-1])
                self.stalls = 0
                self.restarts += 1
            self.library.remove(victim)


class Population:
    def __init__(self,seed,mode):
        self.seed,self.mode,self.age = seed,mode,0
        self.schools = [School(list(BASE+c)) for c in "AB"]

    def advance(self):
        data = Random(self.seed*100000+self.age)
        batches = [(lessons(data,i),lessons(data,i)) for i in range(2)]
        for i,s in enumerate(self.schools):
            rng = Random(self.seed*1000000+2*self.age+i)
            s.choose(rng,self.mode,*batches[i])
        if self.mode=="market":
            # Compete for a pooled grant on common material, then trade licenses.
            exam = batches[0][1]+batches[1][1]
            winner = min(self.schools,key=lambda s:sum(cost(w,s.library) for w in exam))
            winner.balance += 2
            for i,buyer in enumerate(self.schools):
                seller = self.schools[1-i]
                missing = [w for w in seller.library if w not in buyer.library]
                if not missing or buyer.balance<2: continue
                # Value portable discoveries on the joint corpus.
                bid = max(missing,key=lambda op:sum(op in w for w in exam))
                if not any(bid in w for w in exam): continue
                if len(buyer.library)==LIMIT:
                    victim = min(buyer.library[6:],key=lambda op:sum(op in w for w in exam))
                    buyer.library.remove(victim)
                buyer.library.append(bid)
                buyer.balance -= 2
                seller.balance += 2
                buyer.trades += 1
        self.age += 1

    def save(self,path):
        path = Path(path)
        temp = path.with_suffix(".tmp")
        with temp.open("x") as f:
            json.dump(dict(version=9,seed=self.seed,mode=self.mode,age=self.age,
                           schools=list(map(asdict,self.schools))),f,sort_keys=True)
        temp.replace(path)

    @classmethod
    def load(cls,path):
        raw = json.loads(Path(path).read_text())
        if (raw["version"]!=9 or len(raw["schools"])!=2 or raw["age"]<0
                or raw["mode"] not in ("market","evolve","random","novelty")):
            raise ValueError("invalid population")
        p = cls(raw["seed"],raw["mode"])
        p.age = raw["age"]
        p.schools = [School(**s) for s in raw["schools"]]
        for index,s in enumerate(p.schools):
            if (s.library[:6]!=list(BASE+"AB"[index]) or len(s.weights)!=4 or s.balance<0
                    or any(type(w)!=int or abs(w)>5 for w in s.weights)):
                raise ValueError("invalid school")
            if not 6<=len(s.library)<=LIMIT or any(not w or len(w)>5 or set(w)-set(BASE+"AB") for w in s.library):
                raise ValueError("invalid library")
        return p
