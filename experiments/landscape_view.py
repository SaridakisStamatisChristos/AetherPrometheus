"""Audit the trace and draw a static field notebook for one population."""
import json
import sys
from collections import Counter


def check(frames):
    assert len(frames)==33
    for i, (day, food, wear, pos, demand, gains) in enumerate(frames):
        assert day == i and len(pos)==64
        assert all(len(a)==144 for a in (food,wear,demand,gains))
        assert all(-1<=p<144 for p in pos)
        if not i:
            continue
        _, old_food, old_wear, prev, *_ = frames[i-1]
        assert sum(demand)==sum(p>=0 for p in prev)
        live = Counter(pos)
        for p,q in zip(prev,pos):
            if q>=0:
                x,y = p%12,p//12
                assert p>=0 and q in (p,12*y+(x+1)%12,12*y+(x-1)%12,(p+12)%144,(p-12)%144)
        for p,n in enumerate(demand):
            assert n>=live[p]
            stock = old_food[p]+gains[p]
            assert 0<=gains[p]<=3 and stock<=64
            assert food[p]==stock-(n*min(16,stock//n) if n else 0)
            assert wear[p] in [min(15,max(0,old_wear[p]-loss)+n) for loss in (0,1)]


def label(x,y,text,size=16):
    print(f'<text x="{x}" y="{y}" font-size="{size}">{text}</text>')


def draw(frames):
    print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1010 430" fill="#e1edf7" font-family="monospace">')
    print('<title>Persistent world 211000, generation 1000, before movement and after 8, 16 and 32 days</title>')
    print('<rect width="1010" height="430" fill="#0b1824"/>')
    label(22,39,"Inherited ground   /   generation 1,000",24)
    label(22,70,"Amber = wear     Green = food remaining     White = occupants (larger when crowded)",15)
    for k,i in enumerate((0,8,16,32)):
        _,food,wear,pos,*_ = frames[i]
        counts = Counter(pos)
        print(f'<g transform="translate({22+245*k} 118)">')
        label(0,-13,"Inherited" if not i else f"Day {i}")
        for level in range(16):
            path = "".join(f"M{p%12*19} {p//12*19}h18v18h-18Z" for p,w in enumerate(wear) if w==level)
            if path:
                print(f'<path fill="rgb({27+12*level},{47+4*level},62)" d="{path}"/>')
        for p,f in enumerate(food):
            x,y = p%12*19,p//12*19
            if f:
                print(f'<rect x="{x}" y="{y+15}" width="{min(f,18)}" height="3" fill="#4aeba6"/>')
            if counts[p]:
                print(f'<circle cx="{x+9}" cy="{y+8}" r="{min(7,1+2*counts[p])}"/>')
        label(0,254,f"{64-counts[-1]} alive   {sum(food)} food")
        label(0,278,f"Mean wear {sum(wear)/144:.2f}")
        print('</g>')
    print('</svg>')


if __name__=="__main__":
    with open(sys.argv[1]) as file:
        data = list(map(json.loads,file))
    check(data)
    draw(data)
