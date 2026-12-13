#!/usr/bin/env python
# https://adventofcode.com/2026/day/9
import fileinput
import sys

from tqdm import tqdm

DXDYs = [
    (-1, 0),
    (+1, 0),
    (0, -1),
    (0, +1)
]

PIPES = {
    '-': [(-1, 0), (+1, 0)],
    '|': [(0, -1), (0, +1)],
    '7': [(-1, 0), (0, +1)],
    'J': [(-1, 0), (0, -1)],
    'F': [(+1, 0), (0, +1)],
    'L': [(+1, 0), (0, -1)],
}
PIECES = ['.','#']+list(PIPES.keys())

grid = {}

for y, line in enumerate(fileinput.input()):
    line = line.strip()
    for x, c in enumerate(line):
        grid[(x, y)] = c
        assert c in PIECES


def print_grid(g):
    maxx, maxy = max(g.keys())
    for y in range(maxy+1):
        for x in range(maxx+1):
            print(g[(x, y)], end='')
        print()


print_grid(grid)
print('---')

def candidates(g, pos):
    x, y = pos
    if g[pos] != '.':
        return g[pos]

    # Does the neighbor at (dx, dy) have a connection to us?
    # yes, no, maybe
    ns = {}
    n_yes = 0
    for dx, dy in DXDYs:
        c = g.get((x + dx, y + dy), '#')
        if c == '#':
            ns[(dx, dy)] = 'no'
        elif c == '.':
            ns[(dx, dy)] = 'maybe'
        else:
            if (-dx, -dy) in PIPES[c]:
                ns[(dx, dy)] = 'yes'
                n_yes += 1
            else:
                ns[(dx, dy)] = 'no'

    if n_yes == 2:
        # cells have at most two neighbors
        for d, v in ns.items():
            if v != 'yes':
                ns[d] = 'no'
    if n_yes > 2:
        # impossible
        return []

    cands = []
    for sym, ds in PIPES.items():
        is_cand = True
        for dx, dy in ds:
            n = ns[(dx, dy)]
            if n == 'no':
                is_cand = False
                break
        if is_cand:
            cands.append(sym)
    return cands


def complete_grid(g):
    fringe = set(g.keys())
    while fringe:
        pos = next(iter(fringe))
        fringe.remove(pos)

        c = g[pos]
        if c != '.':
            continue

        cs = candidates(g, pos)
        if len(cs) == 1:
            c = cs[0]
            x, y = pos
            # print(f'{x, y} is {c}')
            g[pos] = c
            for dx, dy in DXDYs:
                nx, ny = x + dx, y + dy
                if g.get((nx, ny), '#') == '.':
                    fringe.add((nx, ny))

complete_grid(grid)
print_grid(grid)
# print(candidates(grid, (1, 0)))

SCORES = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}

"""
F-7
|#|
L-J
"""

def grid_score(g):
    total = 0
    for (x, y), c in g.items():
        score = SCORES.get(c)
        if not score:
            continue
        pos_factor = 1 + y + 1000*x
        total += score * pos_factor
        # print(f'{c}@{x},{y}: {score}*{pos_factor}={score*pos_factor}')
    return total


print(grid_score(grid))

def is_complete(g):
    for v in g.values():
        if v == '.':
            return False
    return True


def follow(pos, g):
    seq = [pos]
    prev_pos = None
    counter = 0
    while True:
        counter += 1
        if counter > 2 * len(g):
            print(f'infinite loop in follow {seq[0]}')
            for i, p in enumerate(seq):
                print(f'  {i} {p} {g[p]}')
            print_grid(g)
            assert False
        x, y = pos
        c = g[pos]
        if c not in PIPES:
            return seq, False
        ds = PIPES[c]
        nexts = []
        for dx, dy in ds:
            nx, ny = x + dx, y + dy
            if (nx, ny) == prev_pos:
                continue
            nexts.append((nx, ny))

        if len(nexts) == 1:
            n = nexts[0]
            # if n == seq[0]:
            if n in seq:
                return seq, True
            else:
                seq.append(n)
                prev_pos = pos
                pos = n
        else:
            # must be initial, pick a random one
            n = nexts[0]
            seq.append(n)
            prev_pos = pos
            pos = n


def has_short_cycle(g):
    # look for a short cycle in g
    visited = set()
    for pos in g:
        if pos in visited:
            continue
        seq, is_cyc = follow(pos, g)
        visited.update(seq)
        if is_cyc:
            num_pipes = sum(1 for c in g.values() if c in PIPES)
            if len(seq) + 1 < num_pipes:
                print(f'{len(seq)} vs. {num_pipes}')
                return True
    return False

def num_open(g):
    return sum(1 for v in g.values() if v == '.')


def is_possible(g):
    for p, ch in g.items():
        if ch == '.' and candidates(g, p) == []:
            return False
    return True


def force(g, pos):
    """Try every candidate for pos. Returns the list of possible resulting grids."""
    results = []
    for c in candidates(g, pos):
        ng = {**g}
        ng[pos] = c
        complete_grid(ng)
        if is_possible(ng):
            results.append(ng)
    return results


def step(g):
    open_cells = [pos for pos, c in g.items() if c == '.']
    if not open_cells:
        return [g]
    made_progress = False
    best = None  # (num cells forced, pos, results) for the fallback
    for pos in tqdm(open_cells):
        if g[pos] != '.':
            continue  # filled in by an earlier forced cell
        results = force(g, pos)
        if len(results) == 0:
            return []  # no possible pipe for this cell; g is impossible
        if len(results) == 1:
            g = results[0]
            print(f'Cell {pos} has only one possibility!')
            made_progress = True
            continue
        n_forced = sum(num_open(g) - num_open(r) for r in results)
        if best is None or n_forced > best[0]:
            best = (n_forced, pos, results)

    if made_progress:
        return [g]

    # No cell had a single possibility; branch on the one that forces the most other cells.
    assert best
    _, pos, results = best
    return results


grids = [grid]
next_grids = []
i = 0
while True:
    print(f'{i} {len(grids)}')
    i += 1
    next_grids = []
    for j, g in enumerate(grids):
        ngs = step(g)
        print(f'  {j}/{len(grids)} -> {len(ngs)}')
        oks = []
        for ng in ngs:
            if has_short_cycle(ng):
                # print('Tossing grid with short cycle:')
                # print_grid(ng)
                # print('---')
                continue
            if is_complete(ng):
                print('complete grid!')
                print_grid(ng)
                print(grid_score(ng))
                sys.exit(0)
            n_open = num_open(ng)
            n_set = len(ng) - n_open
            print(f'    {n_open=} {n_set=}')
            oks.append(ng)
        next_grids += oks
    grids = next_grids
