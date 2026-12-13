#!/usr/bin/env python
# https://adventofcode.com/2026/day/9
import fileinput
import sys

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


def print_grid(g):
    maxx, maxy = max(g.keys())
    for y in range(maxy+1):
        for x in range(maxx+1):
            print(g[(x, y)], end='')
        print()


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
        # Every neighbor that points at us must be connected to.
        for d, v in ns.items():
            if v == 'yes' and d not in ds:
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
            if n == seq[0]:
                return seq, True
            else:
                seq.append(n)
                prev_pos = pos
                pos = n
        else:
            # must be initial, pick a random one
            assert prev_pos is None, f'{pos} ({c}) was entered from {prev_pos}, which it does not connect to'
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

def step(g):
    choices = []
    for pos, c in g.items():
        if c != '.':
            continue

        cs = candidates(g, pos)
        # if len(cs) == 2:
        # print(f'{pos} is one of {cs}')
        choices.append((len(cs), pos, cs))

    choices.sort()

    _, pos, choices = choices[0]
    # print(f'forcing {pos} to {choices}')
    results = []
    in_g = g
    for c in choices:
        g = {**in_g}
        g[pos] = c
        # print_grid(g)
        # print(' ')
        complete_grid(g)
        # print_grid(g)
        # print('----')
        any_impossible = False
        for p, ch in g.items():
            if ch == '.' and candidates(g, p) == []:
                any_impossible = True
                break
        if not any_impossible:
            results.append(g)
            # print('possible')
        # else:
        #     print('impossible')
        # print(candidates(g, (1, 4)))
        # look for a small cycle
    return results

if __name__ == '__main__':
    grid = {}

    for y, line in enumerate(fileinput.input()):
        line = line.strip()
        for x, c in enumerate(line):
            grid[(x, y)] = c
            assert c in PIECES

    print_grid(grid)
    print('---')

    complete_grid(grid)
    print_grid(grid)
    # print(candidates(grid, (1, 0)))

    print(grid_score(grid))

    # TODO: try each choice for one cell, fill what you can, then repeat.
    # hopefully you wind up with a unique grid without contradictions.
    # it would be nice if I don't have to implement a cycle detector.
    # while not is_complete(grid):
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
                num_open, num_set = 0, 0
                for v in ng.values():
                    if v == '.':
                        num_open += 1
                    else:
                        num_set += 1
                print(f'    {num_open=} {num_set=}')
                oks.append(ng)
            next_grids += oks
        grids = next_grids

# print(len(g1))
# assert len(g1) == 1
# grid = g1[0]
# print_grid(grid)

# print_grid(grid)

# New idea:
# - Try forcing _every_ possible pipe on an open cell.
# - If, for any cell, only one pipe produces a possible grid, then that's progress.
# - If not, explore the cell that forces the most other cells.
