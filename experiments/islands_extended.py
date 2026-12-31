"""Additional full-model runs after 1,000 generations of local selection."""
from islands_report import SCALE, compare, gain, load
from statistics import mean
import json
import sys

if __name__ == "__main__":
    with open(sys.argv[1]) as log:
        rows = list(map(json.loads, log))
    short = load(sys.argv[2])[:48]
    assert [r["seed"] for r in rows] == [r["seed"] for r in short]
    assert all(r["generation"] == 1000 and r["mode"] == 0 for r in rows)
    for i in (0, 24):
        group = rows[i:i+24]
        print("Panel", group[0]["seed"])
        print("stage home reversed withheld rate% divergent effect")
        for stage in ("before", "stay", "flip", "fresh"):
            print(stage, *(round(mean(r[stage][k] for r in group)/scale, 5)
                           for k, scale in enumerate((SCALE, SCALE, SCALE, 64, 1, 1))))
        compare("full response", [gain(r) for r in group])
        compare("experienced minus fresh", [(r["flip"][1]-r["fresh"][1])/SCALE for r in group])
        compare("home change from 120", [(r["before"][0]-s["before"][0])/SCALE
                                         for r, s in zip(group, short[i:i+24])])
