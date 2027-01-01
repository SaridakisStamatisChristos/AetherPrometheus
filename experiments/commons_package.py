"""Bundle sampled worlds and verified transport edges for offline use."""
import csv
import json
from pathlib import Path


def frames(path):
    out=[]
    with open(path) as f:
        for record in csv.reader(f):
            cells=[list(map(int,x.split(":"))) for x in record[6:]]
            t,n,g,s,w,r=map(int,record[:6])
            assert t==32*len(out) and len(cells)==144
            assert sum(x[2] for x in cells)==n and sum(x[3]>=3 for x in cells)==s
            assert all(0<=x[1]<=2*x[0]<=16 for x in cells)
            out.append([t,n,g,s,w,r,*cells])
    return out


views=[frames("long37.csv")]+[frames(f"view37-{i}.csv") for i in (0,1,4)]
assert views[0][:97]==views[1] and views[1][:65]==views[2][:65]==views[3][:65]
assert views[0][254][50][3]==21
payload=dict(views=views,routes=json.loads(Path("routes37.json").read_text()))
page=Path(__file__).with_name("commons.html").read_text()
Path("settlement-atlas.html").write_text(page.replace("/*REPLAY*/null",json.dumps(payload,separators=(",",":"))))
