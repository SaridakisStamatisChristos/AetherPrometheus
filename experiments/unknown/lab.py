"""Resumable coordinator for the blind experiment."""
import argparse
import json
from pathlib import Path
import sqlite3
import sys
import time
from contextlib import closing

from blind import Observer
from campaign import check_terms
from universe import Universe, rollout

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from observatory import SCHEMA, serve

ENGINES = {"active": 12, "random": 13, "coverage": 14}


def initialize(db, seed, mode, budget):
    db.executescript(SCHEMA)
    config = (seed, f"{mode}/{budget}", 3)
    saved = db.execute("SELECT * FROM config").fetchone()
    if saved and tuple(saved) != config:
        raise ValueError("Choose a separate database for different settings")
    with db:
        if not saved:
            db.execute("INSERT INTO config VALUES (?,?,?)", config)
        db.execute("""CREATE TABLE IF NOT EXISTS trials(
            id INTEGER PRIMARY KEY, transcript TEXT, model TEXT, rollout INTEGER)""")


def advance(db, learner, seed, mode, budget):
    with db:
        db.execute("BEGIN IMMEDIATE")
        index = db.execute("SELECT coalesce(max(id),0) FROM trials").fetchone()[0]
        world = Universe(seed, index)
        model, trace = learner.study(world.step, mode, budget)
        age = index + 1
        db.execute("INSERT INTO trials VALUES (?,?,?,NULL)",
                   (age, json.dumps(trace), json.dumps(model)))
        exact = world.audit(model)
        status = {None: "abstained", True: "verified", False: "rejected"}[exact]
        reply = model["status"]
        if exact is not None:
            passed = rollout(world, model, seed * 100 + index)
            db.execute("UPDATE trials SET rollout=? WHERE id=?", (passed, age))
            reply = (f"Offsets {model['offsets']} · table {model['outputs']} · "
                     f"64 steps {'passed' if passed else 'failed'}")
            if exact:
                reply += f" · {check_terms(model)} identities"
        db.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                   (age, age, "rings", world.family, ENGINES[mode], str(index),
                    reply, status, "[]", None, f"{budget} probes"))
        claim = f"claim:{age}"
        db.executemany("INSERT INTO edges VALUES (?,?,?)",
                       [(claim, "tests", world.family), (claim, "uses", mode)])
    return age, world.family, status


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="unknown.sqlite")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--mode", choices=ENGINES, default="coverage")
    parser.add_argument("--budget", type=int, default=32)
    parser.add_argument("--rounds", type=int, default=20)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--port", type=int, default=8765)
    opts = parser.parse_args()
    if opts.budget < 1 or opts.rounds < 0:
        parser.error("Use a positive budget and nonnegative rounds")
    settings = opts.seed, opts.mode, opts.budget
    with closing(sqlite3.connect(opts.db)) as db, closing(Observer()) as learner:
        initialize(db, *settings)
        if opts.live:
            serve(opts.db, opts.port)
        count = 0
        while not opts.rounds or count < opts.rounds:
            print(*advance(db, learner, *settings), flush=True)
            count += 1
            if opts.live:
                time.sleep(.5)
        while opts.live:
            time.sleep(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
