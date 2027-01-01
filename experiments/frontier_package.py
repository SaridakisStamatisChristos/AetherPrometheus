"""Bundle numeric replay frames and independently validate the structural ledger."""
import json
import csv
from pathlib import Path
from frontier_report import read

data=read("frontier.csv")
frames=[json.loads(line) for line in Path("frontier.jsonl").read_text().splitlines()]
assert len(frames)==129
for i,f in enumerate(frames):
    assert f["seed"]==241000 and f["time"]==32*i
    assert len(f["land"])==144 and 64+f["births"]-f["deaths"]==len(f["life"])
    assert all(0<=a[1]<144 and 1<=a[6]<=64 and 0<=a[9]<=a[6] for a in f["life"])
    if i and i%16==0:
        r=data[241000,0,32*i]
        assert f["retained"]==r["retained"] and f["innovations"]==r["insert"]+r["delete"]
        assert sum(a[6] for a in f["life"])==r["nodes"]
lengths={0:6}
last=0
with open("innovations.csv") as source:
    for row in csv.reader(source):
        t,key,prior,parent,child,kind,n=map(int,row)
        assert last<=t<=409600 and key==len(lengths) and parent<child and kind in (0,1,2)
        assert lengths[prior]+(-1 if kind==2 else 1)==n and 1<=n<=64
        lengths[key]=n
        last=t
assert len(lengths)==frames[-1]["innovations"]+1
for f in frames:
    assert all(lengths[a[8]]==a[6] for a in f["life"])
page=Path(__file__).with_name("frontier.html").read_text()
payload=json.dumps(frames,separators=(",",":")).replace("<","\\u003c")
Path("observatory.html").write_text(page.replace('>[]</script>','>'+payload+'</script>'))
