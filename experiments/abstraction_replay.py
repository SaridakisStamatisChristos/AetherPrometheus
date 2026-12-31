"""Independent Python graph VM and exact audit of the C++ population log."""
import json
import sys
from collections import Counter
from multiprocessing import Pool

ARMS = ("ordinary", "withheld", "valves", "long", "silent", "no cells",
        "static", "no calls", "reset")
CODES = ("0011", "1100", "0101", "1010", "0110", "1001")
SIZE, DAYS = 64, 256


def worlds(seed, arm):
    state = seed + 1000000

    def draw(n):
        nonlocal state
        state = state*48271 % 2147483647
        return state % n

    days = []
    for day in range(DAYS):
        if not day or draw(16) == 0:
            i = draw(4)
        code = CODES[4+i%2 if arm == 1 else i]
        # Column j is the result of injecting from port j.
        device = [(int(x), int(x) if arm == 2 and k < 2 else 1-int(x))
                  for k, x in enumerate(code)]
        route = [draw(4)]
        while (len(route) < 5 if arm == 3 else draw(3) == 0):
            route.append(draw(4))
        side = 0
        for glyph in route:
            side = device[glyph][side]
        days.append((device, route, side))
    return days


def simulate(program, mode, days, arm, meal_feedback=False):
    roots = program[0]
    table = program[1][0] if mode >= 3 else 0
    graph = program[2 if mode >= 3 else 1:]
    regs = [0]*11
    cells, edges = {}, {}
    meals = tests = writes = calls = edits = 0

    def fire(event, value):
        nonlocal writes, calls, edits
        regs[6:8] = value, 1
        pc = roots[event]
        stack = []
        for _ in range(12):
            op, a, b, ordinary, alt = graph[pc]
            target = edges.get(pc, ordinary)
            left, right = regs[a], regs[b]
            if op == 0:
                break
            if op == 1:
                regs[a] = right
            elif op == 2:
                regs[a] = left ^ right
            elif op == 3:
                regs[a] = (left+right) % 256
            elif op == 4:
                regs[a] = b
            elif op == 5:
                regs[a] = cells.get(right, 0)
            elif op == 6 and arm != 5:
                cells[left] = right
                writes += 1
            elif op == 7 and left == right:
                target = alt
            elif op == 8 and arm != 7:
                calls += 1
                stack.append(target)
                target = alt
            elif op == 9:
                if not stack:
                    break
                target = stack.pop()
            elif op == 10 and arm != 6:
                node, dest = left % len(graph), right % len(graph)
                edits += edges.get(node, graph[node][3]) != dest
                edges[node] = dest
            elif op == 11:
                regs[a] = int(bool(table & (1 << (left%4*4+right%4))))
            pc = target
        return regs[0]

    for device, route, goal in days:
        if arm == 8:
            regs = [0]*11
            edges.clear()
            cells.clear()
        test = fire(0, 0) % 9
        if arm == 4:
            test = 0
        tests += bool(test)
        observed = device[(test-1)%4][int(test > 4)] if test else 2
        if mode == 4:
            regs[8:10] = test, observed
        fire(1, observed)
        for symbol in route:
            if mode == 4:
                regs[10] = symbol
            fire(2, symbol)
        success = fire(3, 0) % 2 == goal
        meals += success
        if meal_feedback:
            regs[10] = 40*success
    return tests, meals, meals*40-tests, writes, calls, edits


def load(path):
    with open(path) as log:
        rows = list(map(json.loads, log))
    assert [(r["mode"], r["seed"]) for r in rows] == [
        (mode, b+i+2000*(mode >= 3)) for mode in range(5)
        for b in (161000, 162000) for i in range(24)]
    return rows


def audit(row):
    mode, seed = row["mode"], row["seed"]
    assert len(row["pop"]) == SIZE and len(row["scores"]) == len(ARMS)
    counts = Counter(tuple(map(tuple, g)) for g in row["pop"])
    for g in counts:
        graph = g[2 if mode >= 3 else 1:]
        n = len(graph)
        assert n and (mode != 1 or n == 12)
        assert len(g[0]) == 4 and all(0 <= i < n for i in g[0])
        if mode >= 3:
            assert len(g[1]) == 1 and 0 <= g[1][0] < 65536
        for op, a, b, nxt, alt in graph:
            assert op in range(12 if mode >= 3 else 11)
            assert a in range(6) and b in range(11 if mode >= 3 else 8)
            assert nxt in range(n) and alt in range(n)
    for arm, expected in enumerate(row["scores"]):
        days = worlds(seed, arm)
        result = [0]*6
        for g, count in counts.items():
            for i, x in enumerate(simulate(g, mode, days, arm)):
                result[i] += count*x
        assert result == expected, (seed, mode, arm, result, expected)
    return SIZE*len(ARMS)


if __name__ == "__main__":
    with Pool(4) as pool:
        print("Replayed", sum(pool.imap(audit, load(sys.argv[1]))), "trajectories")
