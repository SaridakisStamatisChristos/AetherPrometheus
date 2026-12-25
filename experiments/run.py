"""Run paired populations and evaluate snapshots in one batched Rust process."""
from collections import Counter, defaultdict
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
import sys
import csv
from civilization import Population, cost, effect, lessons, Random
from universes import suite, simulate

MODES = ("random","novelty","evolve","market")
AGES = (0,8,32,64)


def line(v):
    return " ".join(map(str,v))


def run(folder):
    requests, labels = [], []
    stats = defaultdict(Counter)
    tests = {n:suite(n) for n in (13,21)}
    for seed in range(1,13):
        for mode in MODES:
            p = Population(seed,mode)
            file = folder/f"{mode}-{seed}.json"
            for age in AGES:
                while p.age<age:
                    p.advance()
                p.save(file)
                p.save(folder/f"{mode}-{seed}-g{age}.json")
                p = Population.load(file)
                if mode=="market":
                    assert sum(s.balance for s in p.schools)==40+2*age
                for i,s in enumerate(p.schools):
                    sample = lessons(Random(50000+seed),i)
                    stats[mode,age]["tokens"] += sum(cost(w,s.library) for w in sample)
                    for key in ["changes","trades","restarts","explorations"]:
                        stats[mode,age][key]+=getattr(s,key)
                    for n,tasks in tests.items():
                        ops = [effect(w,n) for w in s.library]
                        assert ops==[simulate(w,n) for w in s.library]
                        requests.append(f"{n} {len(ops)} {len(tasks)}")
                        requests.extend(map(line,ops))
                        requests.extend(map(line,tasks))
                        labels.extend((mode,age,n,kind,v) for v,kind in tasks.items())
    output = check_output(["target/release/examples/civilization"],input="\n".join(requests),text=True)
    for (mode,age,n,kind,v),prediction in zip(labels,output.splitlines(),strict=True):
        status = "unknown" if prediction=="?" else "hit" if prediction==line(v) else "wrong"
        stats[mode,age][f"{n}.{kind}.{status}"]+=1
    with (folder/"scores.csv").open("x",newline="") as stream:
        writer = csv.writer(stream)
        keys = sorted(set().union(*stats.values()))
        writer.writerow(["policy","generation",*keys])
        for (mode,age),r in stats.items():
            writer.writerow([mode,age,*(r[k] for k in keys)])
    for (mode,age),r in stats.items():
        print("V09",mode,age,*(r[k] for k in ("tokens","changes","trades","restarts","explorations")),
              *(f"{n}{kind[0]}={r[f'{n}.{kind}.hit']}/{r[f'{n}.{kind}.wrong']}/{r[f'{n}.{kind}.unknown']}"
                for n in tests for kind in ("ordinary","adversarial")))
    assert stats["market",64]["trades"]>0 and stats["evolve",64]["changes"]>0


if __name__=="__main__":
    if len(sys.argv)>1:
        directory = Path(sys.argv[1])
        directory.mkdir()
        run(directory)
    else:
        with TemporaryDirectory() as tmp:
            run(Path(tmp))
