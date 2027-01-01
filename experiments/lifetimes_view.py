"""Stacked population counts for the first seed, sampled every 512 time units."""
import sys
from lifetimes_report import load


def label(x,y,s,size=16):
    print(f'<text x="{x}" y="{y}" font-size="{size}">{s}</text>')


def draw(rows):
    g=[rows[221000,0,t] for t in range(512,32769,512)]
    limit=((max(r[3] for r in g)+39)//40)*40
    print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 470" fill="#e1edf7" font-family="monospace">')
    print('<title>Population by inherited resource affinity, seed 221000</title>')
    print('<rect width="1060" height="470" fill="#0b1824"/>')
    label(30,40,"One world over 32,768 time units",25)
    label(30,70,"Seed 221000    /    each bar is a census of living individuals",16)
    for i,(name,col) in enumerate(zip(("B only","Mixed","A only"),("#56dbb8","#a899de","#ffba76"))):
        print(f'<rect x="{668+120*i}" y="29" width="14" height="14" fill="{col}"/>')
        label(690+120*i,42,name)
    for n in range(0,limit+1,40):
        y=390-280*n/limit
        label(18,y+5,n)
        print(f'<path d="M56 {y}h965" stroke="#324960"/>')
    for i,r in enumerate(g):
        x=60+15*i
        y=390
        for n,color in zip((r[20],sum(r[21:24]),r[24]),("#56dbb8","#a899de","#ffba76")):
            h=n*280/limit
            y-=h
            if n:
                print(f'<rect x="{x}" y="{y:.2f}" width="12" height="{h:.2f}" fill="{color}"><title>{n} at {r[2]//100}</title></rect>')
        if i==0 or i%8==7:
            label(x-15,418,r[2]//100,14)
    label(60,450,"Elapsed time    /    512 units between observations",15)
    print('</svg>')


if __name__=="__main__":
    draw(load(sys.argv[1]))
