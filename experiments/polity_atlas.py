"""Bundle all full worlds and history forks for disconnected inspection."""
import csv
import json
from pathlib import Path

worlds = {}
for row in csv.reader(open('polity.csv')):
    if row[1]=='0':
        worlds.setdefault(row[0],[[] for _ in range(5)])[0].append(list(map(int,row)))
for k,*row in csv.reader(open('branches38.csv')):
    worlds[row[0]][int(k)+1].append(list(map(int,row)))
page = Path('experiments/polity.html').read_text()
Path('institution-atlas.html').write_text(page.replace('WORLD_DATA',json.dumps(worlds,separators=(',',':'))))
