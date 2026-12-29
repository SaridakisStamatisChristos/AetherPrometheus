"""One atomic clock for the eight Prometheus laboratories."""
import argparse
from contextlib import ExitStack, closing
import json
from pathlib import Path
import random
import sqlite3
import sys

import lifetime
import continuous as society
import morphology
from emergence import advance, founders, CAPACITY, OPS
from observatory import Observatory
from frontier import Frontier, SCHEMA2
from discovery import value
from civilization import effect
from unknown.blind import Observer
from unknown.universe import Universe

HERE = Path(__file__).resolve().parent
LANG = HERE / "language"
sys.path.insert(0, str(LANG))
from ecology import world
from evolution import WORDS
from campaign import predict
from paradigms import shift

SCHEMA = """
CREATE TABLE IF NOT EXISTS runtime_settings(id INTEGER PRIMARY KEY CHECK(id=1), settings TEXT);
CREATE TABLE IF NOT EXISTS ticks(age INTEGER PRIMARY KEY, evidence TEXT, checkpoint TEXT);
"""


def encode(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)


def project(values):
    """Threshold eight responses, then normalize output polarity like v7."""
    for threshold in sorted(set(values)):
        word = sum(int(y > threshold) << i for i, y in enumerate(values))
        if word & 1:
            word ^= 255
        if word in WORDS:
            return word


def exports(lab, frontier, model, status):
    offers = {}
    for school in lab.pop.schools:
        for name in reversed(school.library):
            word = project(effect(name)[:8])
            if word is not None:
                offers["school:" + name] = word
                break
    if lab.worker is not None:
        row = lab.db.execute("""SELECT id,reply FROM events WHERE status='verified'
            AND domain IN ('equations','frontier') ORDER BY id DESC LIMIT 1""").fetchone()
        if row:
            offers[f"claim:{row[0]}"] = project(list(map(int, row[1].split("\t")[1].split()))[:8])
    if frontier.age in frontier.published:
        p = frontier.published[frontier.age]
        offers[f"study:{frontier.age}"] = project([value(p, i % 4, i // 4) for i in range(8)])
    if status is True:
        offers["ring"] = project((model["outputs"] * 8)[:8])
    return {k: v for k, v in offers.items() if v is not None}


class Runtime:
    def __init__(self, path, seed=42, budget=112, portable=False, exchange=True):
        if not 96 <= budget <= 256:
            raise ValueError("budget must be between 96 and 256")
        self.seed, self.budget, self.exchange = seed, budget, exchange
        if not portable and not Path("target/release/observatory").is_file():
            raise FileNotFoundError("Build with cargo build --release --locked --bin observatory or use --portable")
        if Path(path).is_file():
            with closing(sqlite3.connect(path)) as current:
                if current.execute("SELECT 1 FROM sqlite_master WHERE name='runtime_settings'").fetchone():
                    settings = current.execute("SELECT settings FROM runtime_settings").fetchone()
                    if settings and json.loads(settings[0]).get("mode") == "habitat":
                        raise ValueError("choose a separate guided database")
        self.resources = ExitStack()
        self.failed = False
        try:
            self.lab = Observatory(path, seed, "adaptive", embedded=True, portable=portable)
            self.resources.callback(self.lab.close)
            self.db = self.lab.db
            self.db.executescript(SCHEMA2 + SCHEMA)
            settings = encode(dict(seed=seed, budget=budget, portable=portable, exchange=exchange))
            with self.db:
                self.db.execute("INSERT OR IGNORE INTO runtime_settings VALUES(1,?)", (settings,))
                if self.db.execute("SELECT settings FROM runtime_settings").fetchone()[0] != settings:
                    raise ValueError("resume with matching settings or choose a new database")
            self.frontier = Frontier.shared(self.db, seed)
            last = self.db.execute("SELECT age,checkpoint FROM ticks ORDER BY age DESC LIMIT 1").fetchone()
            self.age, self.state = (last[0], json.loads(last[1])) if last else (0, {})
            if self.age != self.lab.pop.age or self.age != self.frontier.age:
                raise RuntimeError("engine clocks disagree")
            self.ring = self.resources.enter_context(closing(Observer()))
            modules = [LANG / (m + ".py") for m in ("evolution", "society", "lexicon", "inquiry", "revision")]
            self.binary = self.resources.enter_context(closing(
                Observer(LANG / "commons.py", modules, frame_limit=65536)))
        except BaseException:
            self.close()
            raise

    def close(self):
        self.resources.close()

    def measure(self, age, imports, allowance):
        truth = world(self.seed, "return", age - 1)[0]
        if age % 4 == 0:
            truth = shift(truth, self.seed + age, "region")
        packet = [random.Random(f"unified/{self.seed}/{age}").getrandbits(64), age, self.state.get("binary", {}),
                  imports, allowance - 64]
        seen = {}
        while True:
            result = self.binary.exchange(packet)
            if "measure" not in result:
                break
            packet = []
            for x in result["measure"]:
                if type(x) is not int or not 0 <= x < 256 or x in seen or len(seen) >= allowance:
                    raise ValueError("invalid measurement request")
                seen[x] = truth[x]
                packet.append([x, truth[x]])
            if not packet:
                raise ValueError("empty measurement request")
        if len(seen) != allowance:
            raise ValueError("measurement ledger mismatch")
        tree = result["proposals"][result["winner"]]
        guards = result["guards"]
        exact = None
        if guards is not None:
            def output(x):
                return predict(tree, x) ^ any(x & mask == v for mask, v in guards)
            if any(output(x) != y for x, y in seen.items()):
                raise ValueError("inconsistent proposal")
            exact = all(output(x) == y for x, y in enumerate(truth))
        result.update(readings=list(seen.items()), exact=exact)
        return result

    def advance(self):
        if self.failed:
            raise RuntimeError("reopen after a failed tick")
        age = self.age + 1
        self.failed = True
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            if self.db.execute("SELECT coalesce(max(age),0) FROM ticks").fetchone()[0] != self.age:
                raise RuntimeError("another writer advanced this clock")
            prior = self.frontier.published.get(self.age) if self.age else None
            table = None
            if self.exchange and prior is not None:
                table = tuple(max(0, min(12, value(prior, i, 0))) for i in range(-6, 7))
            self.lab.advance(table)
            study = self.frontier.advance(embedded=True)
            ring = Universe(self.seed, age - 1)
            probes = 12 if self.state.get("pressure") else 24
            model, trace = self.ring.study(ring.step, "coverage", probes)
            exact = ring.audit(model)
            offers = exports(self.lab, self.frontier, model, exact)
            imports = list(dict.fromkeys(offers.values())) if self.exchange else []
            # Charge a fixed reservation per composite lab and one per interaction.
            costs = dict(observatory=5, frontier=1, ring=probes, binary=self.budget-6-probes)
            binary = self.measure(age, imports, costs["binary"])
            state = dict(binary=binary.pop("state"), pressure=bool(binary["contradictions"]))
            evidence = dict(age=age, costs=costs, frontier=study, offers=offers, imports=imports,
                            ring=dict(model=model, trace=trace, exact=exact), binary=binary)
            self.db.execute("INSERT INTO ticks VALUES(?,?,?)", (age, encode(evidence), encode(state)))
        self.age, self.state, self.failed = age, state, False
        return evidence


class Habitat:
    """The unguided mode uses the v9 ledger without launching any research workers."""
    def __init__(self, path, seed=42, budget=CAPACITY, regime="volatile"):
        if not 1 <= budget <= CAPACITY:
            raise ValueError(f"turn budget must be between 1 and {CAPACITY}")
        self.seed, self.budget, self.regime = seed, budget, regime
        self.lifetime = regime in lifetime.REGIMES
        self.adaptive = regime in morphology.ARMS
        self.society = self.adaptive or regime in society.ARMS
        if self.society and budget < 24:
            raise ValueError("society requires a turn budget of at least 24")
        self.db = sqlite3.connect(path)
        try:
            tables = {r[0] for r in self.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if tables and "runtime_settings" not in tables:
                raise ValueError("use a separate habitat database")
            self.db.execute("PRAGMA journal_mode=WAL")
            self.db.executescript(SCHEMA)
            settings = encode(dict(mode="habitat", version=20 if self.adaptive else 19 if self.society else 11 if self.lifetime else 10, seed=seed, budget=budget, regime=regime))
            with self.db:
                self.db.execute("INSERT OR IGNORE INTO runtime_settings VALUES(1,?)", (settings,))
                if self.db.execute("SELECT settings FROM runtime_settings").fetchone()[0] != settings:
                    raise ValueError("use matching habitat settings or a new database")
            self.age = self.db.execute("SELECT coalesce(max(age),0) FROM ticks").fetchone()[0]
        except BaseException:
            self.close()
            raise

    def close(self):
        self.db.close()

    def advance(self):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            last = self.db.execute("SELECT age,checkpoint FROM ticks ORDER BY age DESC LIMIT 1").fetchone()
            if self.age != (last[0] if last else 0):
                raise RuntimeError("another writer advanced this clock")
            create = morphology.founders if self.adaptive else society.founders if self.society else lifetime.founders if self.lifetime else founders
            state = json.loads(last[1]) if last else create(self.seed)
            if not state["agents"]:
                raise StopIteration("extinct")
            transition = society.advance if self.society else lifetime.advance if self.lifetime else advance
            tick = transition(state, self.seed, self.age+1, self.regime, self.budget)
            self.db.execute("INSERT INTO ticks VALUES(?,?,?)",
                            (self.age+1, encode(tick), encode(state)))
        self.age += 1
        return tick


def inspect(path, age):
    """Read one consistent checkpoint without launching workers or advancing time."""
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.execute("BEGIN")
        if not age:
            age = db.execute("SELECT max(age) FROM ticks").fetchone()[0]
        row = db.execute("SELECT evidence, checkpoint FROM ticks WHERE age=?", (age,)).fetchone()
        if row is None:
            raise ValueError("no checkpoint for this age")
        evidence, state = map(json.loads, row)
        if "stones" in state:
            return dict(evidence=evidence, world=state)
        if "marks" in evidence:
            return dict(age=age, population=evidence["population"], births=evidence["births"],
                        deaths=evidence["deaths"], costs=evidence["costs"], marks=evidence["marks"],
                        agents=[dict(a, choices=a["genome"][:4], transitions=a["genome"][4:])
                                for a in state["agents"]])
        if "agents" in state:
            return dict(age=age, population=evidence["population"], births=evidence["births"],
                        deaths=evidence["deaths"], costs=evidence["costs"], mark=state["mark"],
                        agents=[dict(a, genome=[OPS[op] for op in a["genome"]])
                                for a in state["agents"]])
        binary = evidence["binary"]
        return dict(age=age, costs=evidence["costs"], offers=evidence["offers"],
                    frontier=evidence["frontier"], ring=evidence["ring"]["exact"],
                    winner=binary["winner"], losses=binary["losses"], exact=binary["exact"],
                    guards=binary["guards"], turnover=binary["birth"],
                    journal=state["binary"]["journal"], next_pressure=state["pressure"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db")
    parser.add_argument("--guided", action="store_true", help="run the v9 research scheduler")
    parser.add_argument("--regime", choices=("fixed", "volatile", "seasonal", "decoy", *lifetime.REGIMES, *society.ARMS, *morphology.ARMS))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--rounds", type=int, default=24)
    parser.add_argument("--budget", type=int)
    parser.add_argument("--portable", action="store_true")
    parser.add_argument("--no-exchange", action="store_true")
    parser.add_argument("--inspect", nargs="?", const=0, type=int, metavar="AGE")
    args = parser.parse_args()
    guided = args.guided or args.portable or args.no_exchange
    if not guided and args.regime is None:
        args.regime = "private"
    habitat_path = "lifetime.sqlite" if args.regime in lifetime.REGIMES else "habitat.sqlite"
    if args.regime in society.ARMS:
        habitat_path = "society.sqlite"
    if args.regime in morphology.ARMS:
        habitat_path = "adaptive.sqlite"
    args.db = args.db or ("unified.sqlite" if guided else habitat_path)
    if args.budget is None:
        args.budget = 112 if guided else CAPACITY
    if args.inspect is not None:
        print(json.dumps(inspect(args.db, args.inspect), indent=2))
        return
    if args.rounds < 0:
        parser.error("rounds must be nonnegative")
    if not guided:
        with closing(Habitat(args.db, args.seed, args.budget, args.regime)) as lab:
            stop = lab.age + args.rounds
            while not args.rounds or lab.age < stop:
                try:
                    tick = lab.advance()
                except StopIteration:
                    print("extinct", lab.age)
                    break
                print(tick["age"], tick["population"], tick["births"], tick["deaths"], flush=True)
        return
    if args.regime:
        parser.error("--regime only applies to the habitat")
    with closing(Runtime(args.db, args.seed, args.budget, args.portable, not args.no_exchange)) as lab:
        stop = lab.age + args.rounds
        while not args.rounds or lab.age < stop:
            tick = lab.advance()
            print(tick["age"], tick["costs"], tick["frontier"], tick["ring"]["exact"],
                  tick["binary"]["winner"], tick["binary"]["exact"], flush=True)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
