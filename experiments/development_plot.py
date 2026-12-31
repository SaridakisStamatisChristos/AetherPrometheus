"""Render the two measured histories as a static, dependency-free timeline."""
import csv
import sys


def label(x, y, value, size=16, color="#253843", weight=400, anchor="start"):
    print(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
          f'font-weight="{weight}" fill="{color}">{value}</text>')


def rect(x, y, w, h, color):
    print(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{color}"/>')


with open(sys.argv[1]) as log:
    rows = list(csv.DictReader(log))
assert len(rows) == 128
print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 550" font-family="DejaVu Sans, sans-serif">')
print('<title>Development of the same controller with alternating or grouped symbols</title>')
rect(0, 0, 1120, 550, "#f7f6f1")
label(38, 40, "Same wiring, different order", 27, weight=700)
label(38, 70, "Seed 191005   /   Slot 50   /   Generation 1,000   /   Mapping 1010", 16)
for j, title in enumerate(("Alternating symbols", "Grouped symbols")):
    panel = rows[64*j:64*(j+1)]
    y = 118+209*j
    label(38, y, title, 21, weight=700)
    meals = sum(int(r["correct"]) for r in panel)
    energy = int(panel[-1]["cumulative_ticks"])/8192
    label(1080, y, f"{meals} / 64 meals     ·     {energy:.2f} energy per day", 18,
          "#12645d", 700, "end")
    for offset, text in ((33, "Symbol"), (66, "Harvest"), (120, "Cells"), (154, "Day")):
        label(38, y+offset, text)
    for i, row in enumerate(panel):
        x = 119+15*i
        assert int(row["day"]) == i+1
        label(x+6, y+33, row["symbol"], 13, anchor="middle")
        hit = int(row["correct"])
        rect(x, y+48 if hit else y+58, 12, 21 if hit else 11, "#087a70" if hit else "#b74624")
        for k in range(int(row["cells"])):
            rect(x, y+122-10*k, 12, 8, "#3b5679")
        if not i or (i+1)%8 == 0:
            label(x+6, y+154, i+1, 13, anchor="middle")
for x, color, name in ((38, "#087a70", "Meal"), (176, "#b74624", "Miss"), (312, "#3b5679", "One live cell")):
    rect(x, 512, 13, 13, color)
    label(x+22, 525, name)
print("</svg>")
