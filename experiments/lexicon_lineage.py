"""Look for signals whose speaker and listener could never have met their originator."""
import csv

born = {i:0 for i in range(1,65)}
died = {}
for t,op,a,*rest in csv.reader(open('ledger39.csv')):
    if op=='B':
        born[int(a)] = int(t)
    elif op=='D':
        died[int(a)] = int(t)

invented = set()
witnesses = []
for r in csv.reader(open('speech39.csv')):
    t,p,s,l,key,w,reply,base,first,pred,h,flip,origin,depth = map(int,r)
    if w<0:
        continue
    assert born[s]<=t and born[l]<=t
    if depth==0:
        assert origin==s
        invented.add((s,h,w))
    else:
        assert (origin,h,w) in invented
    if origin in died and died[origin]<min(born[s],born[l]):
        witnesses.append((t-died[origin],t,origin,died[origin],s,born[s],l,born[l],depth,w,h,base,pred,flip))
print('Seed 291000 through 4096')
print('signals across nonoverlapping lives',len(witnesses),'distinct originators',len({r[2] for r in witnesses}))
print('willingness changes',sum(r[-1] for r in witnesses))
print('gap time origin death speaker birth listener birth copies word hand context prediction flip')
print(max((r for r in witnesses if r[-1]),default=None))
