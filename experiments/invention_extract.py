"""Rebuild every terminal circuit and choose the shortest perfect genome."""
import csv
from collections import Counter
import sys


def output(c,m):
    v=[(m>>i)&1 for i in range(4)]+[0,1]
    for i in range(7,len(c),2):
        a,b=c[i:i+2]
        assert 0<=a<len(v) and 0<=b<len(v)
        v.append(1-v[a]*v[b])
    return v[c[5]]+2*v[c[6]]


def score(key):
    return sum((m>>((key>>(2*m))&3))&1 for m in range(1,16))


def extract():
    observed=Counter()
    perfect=[]
    with open("circuits.csv") as f:
        for record in csv.reader(f):
            c=list(map(int,record))
            assert 7<=len(c)<=103 and len(c)%2==1
            key=sum(output(c,m)<<(2*m) for m in range(16))
            assert key==c[4]
            observed[c[0],key]+=1
            if score(key)==15:
                perfect.append(c)
    with open("invention.csv") as f:
        expected=Counter()
        for row in csv.reader(f):
            if row[2]=="16384":
                for val in row[11:]:
                    key,n,depth=map(int,val.split(":"))
                    expected[int(row[0]),key]=n
        assert observed==expected
    c=min(perfect,key=lambda row:(len(row),row))
    print("verified",sum(observed.values()),"circuits, perfect",len(perfect),"worlds",len({p[0] for p in perfect}))
    print("selected",*c[:5],"gates",(len(c)-7)//2)
    with open("champion.txt","w") as f:
        print(c[5],c[6],(len(c)-7)//2,*c[7:],file=f)
    return c


if __name__=="__main__":
    extract()
