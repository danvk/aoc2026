#!/usr/bin/env python
# https://adventofcode.com/2026/day/10
from collections import defaultdict
import fileinput
import itertools
import math


PIECES = [' ', '#', '@', 'S', '.']

DXDYs = [
    (-1, 0),
    (+1, 0),
    (0, -1),
    (0, +1)
]

chunks = [[]]
for line in fileinput.input():
    line = line.strip()
    if not line:
        chunks += [[]]
    else:
        chunks[-1].append(line)


def parse_grid(lines):
    grid = {}
    sources = []
    sinks = []
    for y, line in enumerate(lines):
        line = line.strip()
        for x, c in enumerate(line):
            grid[(x, y)] = c
            assert c in PIECES
            if c == '@':
                sources.append((x, y))
            elif c == 'S':
                sinks.append((x, y))
    return grid, sources, sinks


def search(start, g):
    """Find the sink from the start."""
    ds = {start: 0}
    fringe = [start]
    while fringe:
        p = fringe[0]
        fringe = fringe[1:]
        d = ds[p]
        x, y = p
        for dx, dy in DXDYs:
            nx, ny = x + dx, y + dy
            n = (nx, ny)
            c = g.get(n)
            if c == 'S':
                return 1 + d
            if c == '.' and n not in ds:
                ds[n] = 1 + d
                fringe.append(n)
    return None

# scores = []
# for chunk in chunks:
#     grid, sources, sinks = parse_grid(chunk)
#
#     score = 0
#     for source in sources:
#         x, y = source
#         s = search(source, grid)
#         assert s is not None
#         score += s
#     scores.append(score)
#
# print(scores)
# print('part 1', math.prod(scores))


OPEN = '.S@'


def build_tables(grid):
    """Precompute per-cell move tables for one grid.

    Each cell (x, y) gets the integer index y * W + x, and a state packs one
    cell index per robot into a single int (robot i in bits [i*B, (i+1)*B)).
    This uses ~90 bytes per stored state, versus ~1 KB for a tuple of tuples.

    nxt[d][cell]: where a robot on `cell` ends up after a move in direction d.
    prv[d][cell]: every cell a robot could have been on before a move in
        direction d that left it on `cell`.
    """
    W = max(x for x, _ in grid) + 1
    H = max(y for _, y in grid) + 1
    idx = lambda x, y: y * W + x
    is_open = lambda p: grid.get(p) in OPEN

    nxt = []
    prv = []
    for dx, dy in DXDYs:
        fwd = list(range(W * H))  # default: stay put
        back = [[] for _ in range(W * H)]
        for (x, y), c in grid.items():
            if c not in OPEN:
                continue
            here = idx(x, y)
            if is_open((x + dx, y + dy)):
                fwd[here] = idx(x + dx, y + dy)
            # TODO: understand this
            # Moves aren't reversible: a robot blocked by a wall stays put, so
            # after the move you can't tell whether it was blocked or not.
            # Undoing a move therefore gives each robot up to two histories:
            if not is_open((x + dx, y + dy)):
                back[here].append(here)  # it was against a wall and stayed
            if is_open((x - dx, y - dy)):
                back[here].append(idx(x - dx, y - dy))  # it moved here from behind
            # If neither applies, no robot can be on this cell right after a
            # move in direction d.
        nxt.append(fwd)
        prv.append(back)
    return idx, (W * H).bit_length(), nxt, prv


def region(p0, grid):
    """Cells one robot can reach. Robots never block each other, so each
    robot stays in its own connected region for the whole search."""
    seen, todo = {p0}, [p0]
    while todo:
        x, y = todo.pop()
        for dx, dy in DXDYs:
            q = (x + dx, y + dy)
            if q not in seen and grid.get(q) in OPEN:
                seen.add(q)
                todo.append(q)
    return seen


def search2(grid, sources):
    """Bidirectional BFS over packed-int states.

    Forward search applies moves (nxt); backward search undoes them (prv),
    starting from every state with each robot on a sink in its own region.
    """
    idx, B, nxt, prv = build_tables(grid)
    mask = (1 << B) - 1
    shifts = [B * i for i in range(len(sources))]
    pack = lambda cells: sum(c << sh for c, sh in zip(cells, shifts))

    start = pack(idx(*p) for p in sources)
    sink_opts = [[idx(*q) for q in region(p, grid) if grid[q] == 'S'] for p in sources]
    goals = {pack(cs) for cs in itertools.product(*sink_opts)}
    if start in goals:
        return 0

    def forward(s):
        cs = [(s >> sh) & mask for sh in shifts]
        for t in nxt:
            n = 0
            for c, sh in zip(cs, shifts):
                n |= t[c] << sh
            yield n

    def backward(s):
        cs = [(s >> sh) & mask for sh in shifts]
        for t in prv:
            # Every combination of each robot's possible previous cells.
            partial = [0]
            for c, sh in zip(cs, shifts):
                opts = t[c]
                if not opts:
                    break  # this state can't follow a move in this direction
                partial = [q | (o << sh) for q in partial for o in opts]
            else:
                # The "nobody moved" combination is s itself, which is
                # already in `seen`, so the caller skips it.
                yield from partial

    sides = [
        dict(seen={start}, frontier=[start], depth=0, step=forward),
        dict(seen=set(goals), frontier=list(goals), depth=0, step=backward),
    ]
    fwd, bwd = sides
    while fwd['frontier'] and bwd['frontier']:
        # Grow whichever side has the smaller frontier. Backward branching is
        # far larger, so in practice this is mostly a forward search.
        me, other = (fwd, bwd) if len(fwd['frontier']) <= len(bwd['frontier']) else (bwd, fwd)
        seen, oseen = me['seen'], other['seen']
        new = []
        hit = False
        for s in me['frontier']:
            for n in me['step'](s):
                if n not in seen:
                    seen.add(n)
                    new.append(n)
                    if n in oseen:
                        hit = True
        me['frontier'] = new
        me['depth'] += 1
        if hit:
            # Nothing overlapped before this layer, so the shortest path is
            # longer than the old depth sum; any overlap now is exactly one more.
            return fwd['depth'] + bwd['depth']
    return None


scores2 = []
for chunk in chunks:
    grid, sources, sinks = parse_grid(chunk)
    s = search2(grid, sources)
    print(len(sources), 'robots:', s)
    assert s is not None
    scores2.append(s)

print(scores2)
print('part 2', math.prod(scores2))
