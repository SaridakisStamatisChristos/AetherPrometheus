"""Cross-check terminal objects against the personal wire ceiling."""
from collections import Counter
import csv
import json
from pathlib import Path
from artifacts_report import read,seeds
from invention_extract import output,score


def verify():
    data=read("artifacts.csv")
    totals=Counter()
    above=Counter()
    seen=set()
    with open("external.csv") as f:
        for record in csv.reader(f):
            c=list(map(int,record))
            assert (c[0],c[1]) not in seen and len(c)%2==1
            seen.add((c[0],c[1]))
            assert sum(output(c,m)<<(2*m) for m in range(16))==c[4]
            totals[c[0]]+=1
            above[c[0]]+=score(c[4])>12
    for s in seeds:
        assert totals[s]==data[s,6,16384]["objects"]
        assert above[s]==data[s,6,16384]["above12"]
    assert sum(totals.values())==len(seen)
    print("Verified",len(seen),"external circuits,",sum(above.values()),"above the ceiling")


def replay(path,ledger):
    items=json.loads(Path(ledger).read_text())
    frames=[]
    with open(path) as f:
        for t,n,*cells in csv.reader(f):
            assert len(cells)==144
            frame=[int(t),int(n)]
            for p,cell in enumerate(cells):
                if cell=="0":
                    frame.append([0,0])
                    continue
                key,maker,born,sig,depth,chain,uses,alive=map(int,cell.split(":"))
                item=items[str(key)]
                assert [maker,born,sig,depth,chain,p]==[item[j] for j in ("maker","born","sig","depth","chain","patch")]
                assert born<=int(t)*100 and uses<=item["uses"]
                frame.append([key,alive])
            frames.append(frame)
    assert len(frames)==129
    return dict(items=items,frames=frames)


verify()
worlds=[replay("museum.csv","provenance.json"),replay("wire.csv","wire.json")]
page=Path(__file__).with_name("artifacts_museum.html").read_text()
Path("museum.html").write_text(page.replace("/*REPLAY*/null",json.dumps(worlds,separators=(",",":"))))
