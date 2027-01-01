"""One replicate is a whole population, including its shared terrain."""
import csv
from statistics import mean
import sys
from islands_report import compare

names = "persistent reset rooted hard single drift blind slow".split()
scale = 64*32*128


def read(path):
    rows = {}
    with open(path) as f:
        for line in csv.reader(f):
            seed, arm, age, *v = map(int,line)
            key = seed, arm, age
            assert key not in rows
            food, wear, net, moves, shared, visited, cells, alive, signals, meals, cost, fresh, restored, frozen, silent = v
            assert net == meals*32-cost and net >= -256*64
            assert 0 <= alive <= 64 and alive <= cells <= 9*alive
            assert 0 <= moves <= 2048 and 0 <= shared <= 2048
            assert 0 < visited <= 144 and 0 <= wear <= 2160 and 0 <= food <= 9216
            if age == 0 or arm == 1:
                assert net == fresh == restored and food == 3456 and wear == 0
            if arm == 2:
                assert not moves and net == frozen
            if arm == 3:
                assert not wear and net == restored
            if arm == 4:
                assert cells == alive and signals == 0 and net == silent
            rows[key] = [net/scale, moves/64, shared/64, visited, alive, cells,
                         food/144, wear/144, fresh/scale, (net-restored)/scale,
                         (net-frozen)/scale, (net-silent)/scale]
    assert len(rows) == 960
    return rows


def report(rows):
    for base in (211000,212000):
        print("Panel", base)
        print("age arm net moves shared visited survivors cells food wear fresh wear-effect movement-effect link-effect")
        for age in (0,120,1000):
            groups = {}
            for arm, name in enumerate(names):
                if age == 1000 and arm not in (0,1,4,5):
                    continue
                group = [rows[s,arm,age] for s in range(base,base+24)]
                groups[arm] = group
                print(age,name, *("%.5f" % mean(col) for col in zip(*group)))
            if age:
                for arm, group in groups.items():
                    if arm:
                        compare("net persistent minus "+names[arm],
                                [a[0]-b[0] for a,b in zip(groups[0],group)])
                for i,name in enumerate(("wear","movement","links"),9):
                    compare("matched "+name,[a[i] for a in groups[0]])
                compare("fresh persistent minus reset",
                        [a[8]-b[8] for a,b in zip(groups[0],groups[1])])


if __name__ == "__main__":
    report(read(sys.argv[1]))
