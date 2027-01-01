"""Render a 32-day trace from the v30 CLI as dependency-free SVG."""
import json
import sys

colors = ["#56dbb8", "#ffba76", "#bc9afa", "#69bafa"]


def label(x, y, text, size=15, color="#e2ecf4"):
    print(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{text}</text>')


def point(i):
    return 32+38*(i%3), 38+38*(i//3)


def render(days):
    assert len(days) == 32
    print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 822" font-family="monospace">')
    print('<title>After each meal, days 1 to 32. Seed 201012, slot 10, generation 1000.</title>')
    print('<rect width="1200" height="822" fill="#091420"/>')
    label(26,42,"One lifetime  /  32 days",27)
    label(26,72,"Seed 201012   ·   Generation 1000   ·   Slot 10",16,"#9cb6cd")
    for t, color in enumerate(colors):
        label(652+130*t,41,f"● Type {t}",18,color)
    label(652,72,"White ring = spike    Line = contact    E = energy")
    balance = 256
    for d, (meal, choice, costs, *cells) in enumerate(days):
        balance += 32*meal
        energy = sum(c[2] for c in cells)
        assert energy == balance-costs
        print(f'<g transform="translate({23+d%8*145} {96+d//8*178})">')
        print('<rect width="139" height="169" rx="8" fill="#112639"/>')
        label(10,18,f"{d+1:02}",13,"#abc6dc")
        pairs = {tuple(sorted((i,j))) for i,*_,links in cells for j in range(9) if links>>j&1}
        for i,j in sorted(pairs):
            x,y = point(i)
            a,b = point(j)
            print(f'<path d="M{x} {y}L{a} {b}" stroke="#91a9bc" stroke-width="3"/>')
        for i in range(9):
            x,y = point(i)
            print(f'<circle cx="{x}" cy="{y}" r="2" fill="#4a637a"/>')
        for i,t,e,fire,field,links in cells:
            x,y = point(i)
            stroke = "#ffffff" if fire else "#112639"
            print(f'<circle cx="{x}" cy="{y}" r="12" fill="{colors[t]}" stroke="{stroke}" stroke-width="3">'
                  f'<title>Site {i}, type {t}, reserves {e}/128, field {field}, input mask {links}</title></circle>')
        label(23,155,f"E {energy/128:6.2f}",16)
        print('</g>')
    print('</svg>')


if __name__ == "__main__":
    with open(sys.argv[1]) as file:
        render(list(map(json.loads,file)))
