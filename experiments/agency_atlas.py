"""Bundle all trajectories and the longest journeys in the focal audit."""
import csv
import json
from pathlib import Path

worlds={}
for path in ('agency.csv','horizon41.csv'):
    for row in csv.reader(open(path)):
        worlds.setdefault(row[0],[[] for _ in range(20)])[int(row[1])].append(list(map(int,row)))
for k,*row in csv.reader(open('branches41.csv')):
    worlds[row[0]][16+int(k)].append(list(map(int,row)))
page=Path('experiments/agency.html').read_text()
page=page.replace('WORLD_DATA',json.dumps(worlds,separators=(',',':')))
Path('agency-atlas.html').write_text(page.replace('BOARD_DATA',Path('journeys41.json').read_text()))
