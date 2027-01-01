"""Render the complete open panel, including extinct worlds."""
import sys
from relations_report import read,seeds


def text(x,y,value,size=15,color="#c8d8e8"):
    print(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{value}</text>')


def draw(rows):
    print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 590" font-family="monospace">')
    print('<title>Average specialist counts and population-weighted combat traits, 48 worlds</title>')
    print('<rect width="1024" height="590" fill="#0b1824"/>')
    text(32,38,"Changing food, changing populations",25)
    text(32,67,"48 worlds   /   resource distribution reverses every 512 time units")
    for section,(label,maximum,names) in enumerate([
            ("Mean individuals per world",60,["A only","B only"]),
            ("Mean inherited trait",3,["Attack","Defense"])]):
        top=120+section*226
        text(32,top-15,label,17)
        for k in range(4):
            y=top+50*k
            text(32,y+5,maximum*(3-k)//3)
            print(f'<path d="M75 {y}h910" stroke="#30455b"/>')
        for j,color in enumerate(["#5be7bd","#ffb065"]):
            text(742+j*130,top-15,"● "+names[j],16,color)
            points=[]
            for i in range(32):
                data=[rows[s,0,512*(i+1)] for s in seeds]
                if section:
                    key=("force","guard")[j]
                    value=sum(k*r[key+str(k)] for r in data for k in range(4))/sum(r["living"] for r in data)
                else:
                    value=sum(r["AB"[j]] for r in data)/48
                x,y=80+i*29,top+150*(1-value/maximum)
                points.append(f"{x},{y:.2f}")
                print(f'<circle cx="{x}" cy="{y:.2f}" r="3" fill="{color}"/>')
            print(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
    for i in (0,7,15,23,31):
        text(60+i*29,530,512*(i+1))
    text(410,566,"Elapsed time",17)
    print('</svg>')


if __name__=="__main__":
    draw(read(sys.argv[1]))
