"""Continue an individual civilization without changing the source checkpoint."""
import argparse
from pathlib import Path
from civilization import Population

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("checkpoint",type=Path)
parser.add_argument("output",type=Path)
parser.add_argument("--rounds",type=int,default=64)
args = parser.parse_args()
if args.rounds<=0 or args.output.exists():
    parser.error("Provide a positive round count and a new output path")
p = Population.load(args.checkpoint)
for _ in range(args.rounds):
    p.advance()
p.save(args.output)
print(p.mode,p.seed,p.age,[s.balance for s in p.schools])
