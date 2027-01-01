"""Independent, coordinate-based transfer interpreter. No C++ state or masks."""
from morph_report import load
import sys

steps = [(0,-1), (1,0), (0,1), (-1,0)]


def flag(n, k):
    return (n >> k) & 1


def replay(dna, mode, order, code):
    # expression, reserves, memory, field, incoming sources, spike
    body = {(1,1): [0,256,0,0,set(),0]}
    for x in order:
        if not body:
            break
        sites = sorted(body, key=lambda p: p[::-1])
        nearby = {p: [(p[0]+u,p[1]+v) for u,v in steps
                      if (p[0]+u,p[1]+v) in body] for p in sites}
        leader = body[max(sites, key=lambda p: body[p][1])]
        probe = dna[leader[0]][10] if mode != 6 and leader[1] > 32 else 0
        pulse = 0
        if probe:
            leader[1] -= 32
            pulse = flag(code,(probe-1)%4) ^ ((probe-1)//4)
        spikes, fields = {}, {}
        votes = 0
        for p in sites:
            t, _, mem, f, links, last = body[p]
            g = dna[t]
            stimulus = int(mode != 6 and len(nearby[p])<4 and flag(g[0],x))
            concentration = f*2 + sum(body[q][3] for q in nearby[p])
            active = concentration >= 6 or any(body[q][5] for q in links)
            spikes[p] = flag(g[1], stimulus+2*mem+4*active+8*(last^pulse))
            fields[p] = 0 if mode == 2 else (concentration+12*spikes[p])//8
            votes += spikes[p]^g[9]
        choice = int(2*votes > len(body))
        inlet = (max if choice else min)(sites, key=lambda p: p[0])
        hit = choice == flag(code,x)
        body[inlet][1] += 1280*hit
        future = {}
        for p in sites:
            t, e, mem, _, _, _ = body[p]
            g = dna[t]
            if mode != 4:
                e += sum(int((body[q][1]-body[p][1])/5) for q in nearby[p])
            spike = spikes[p]
            fed = hit and inlet == p
            key = spike+2*fed
            links = {q for q in nearby[p] if mode == 7 or
                     (mode != 3 and flag(g[6],2*spike+spikes[q]))}
            e -= 3+spike+len(links)
            mem = flag(g[2],mem+2*spike+4*fed+8*(fields[p]>=2))
            if e <= 0 or (e<96 and flag(g[5],key+4*mem)):
                continue
            if mode != 5 and flag(g[4],key):
                t = (t+1)%4
            if mode != 1 and e>=160 and flag(g[3],key):
                u,v = steps[(g[7]+spike+2*mem)%4]
                dest = p[0]+u,p[1]+v
                if min(dest)>=0 and max(dest)<3 and dest not in body and dest not in future:
                    e -= 32
                    future[dest] = [0 if mode == 5 else g[8],e//2,0,0,set(),0]
                    e -= e//2
            future[p] = [t,e,mem,fields[p],links,spike]
        for c in future.values():
            c[4].intersection_update(future)
        body = future
    return sum(c[1] for c in body.values())-256


def verify(rows):
    checked = 0
    for (seed, age, mode), row in rows.items():
        for i, a in enumerate(row["agents"]):
            if i != seed%64 and min(a[-1]) <= 40960:
                continue
            for j, score in enumerate(a[-1]):
                code = (12,3,10,5,6,9)[j%6]
                result = replay(a[:4],mode,row["orders"][j//6],code)
                assert result == score, (seed,age,mode,i,j,result,score)
                checked += 1
    print("Independent scores verified", checked)


if __name__ == "__main__":
    verify(load(sys.argv[1]))
