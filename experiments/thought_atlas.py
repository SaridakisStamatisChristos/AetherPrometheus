"""Bundle all trajectories and the last read at each board in the focal audit."""
import csv
import json
from pathlib import Path

worlds={}
for path in ('thought.csv','challenge40.csv','grammar40.csv'):
    for row in csv.reader(open(path)):
        worlds.setdefault(row[0],[[] for _ in range(18)])[int(row[1])].append(list(map(int,row)))
for k,*row in csv.reader(open('branches40.csv')):
    worlds[row[0]][14+int(k)].append(list(map(int,row)))
page=Path('experiments/thought.html').read_text()
page=page.replace('WORLD_DATA',json.dumps(worlds,separators=(',',':')))
Path('thought-atlas.html').write_text(page.replace('BOARD_DATA',Path('boards40.json').read_text()))
