#!/usr/bin/env python
# https://adventofcode.com/2026/day/12
import fileinput
import heapq
import sys


def parse_grid(lines):
    grid = {}
    for y, line in enumerate(lines):
        line = line.strip()
        for x, c in enumerate(line):
            grid[(x, y)] = c
    return grid


def print_grid(g):
    maxx, maxy = max(g.keys())
    for y in range(maxy+1):
        for x in range(maxx+1):
            print(g[(x, y)], end='')
        print()


def dijkstra(starts: set, nexts, ctx):
    distances = {}
    parents = {}  # TODO: could ditch parents if need be
    fringe = [(0, s, None) for s in starts]
    heapq.heapify(fringe)
    while fringe:
        d0, s, parent = heapq.heappop(fringe)
        d_prev = distances.get(s)
        if d_prev is not None and d_prev <= d0:
            continue  # already found a shorter path
        distances[s] = d0
        parents[s] = parent

        # could check for termination here.
        for n, dn in nexts(ctx, s):
            d = d0 + dn
            # could add early out for max distance here
            d_prev = distances.get(n)
            if d_prev is None or d < d_prev:
                heapq.heappush(fringe, (d, n, s))

    return distances, parents


def trace(parents, ds, stop):
    seq = [(ds.get(stop), stop)]
    p = stop
    while p:
        p = parents.get(p)
        if p:
            seq.append((ds.get(p), p))
    seq.reverse()
    return seq


DXDYs = [
    (-1, 0),
    (+1, 0),
    (0, -1),
    (0, +1)
]


def open_edges_mundane(g):
    maxx, maxy = max(g.keys())
    edges = []
    for x in range(maxx+1):
        if g.get((x, 0)) == '.':
            edges.append((('top', x), (x, 0)))
        if g.get((x, maxy)) == '.':
            edges.append((('bottom', x), (x, maxy)))
    for y in range(maxy):
        if g.get((0, y)) == '.':
            edges.append((('left', y), (0, y)))
        if g.get((maxx, y)) == '.':
            edges.append((('right', y), (maxx, y)))
    return edges


def mundane_neighbors(g, pos):
    x, y = pos
    for dx, dy in DXDYs:
        n = x + dx, y + dy
        if g.get(n) == '.':
            yield (n, 1)


def solve_mundane(g):
    """Find all paths across a mundane grid."""
    entries = open_edges_mundane(g)
    out = {}
    for name, coord in entries:
        ds, _parents = dijkstra({coord}, mundane_neighbors, g)
        outs = {}
        for name2, coord2 in entries:
            d = ds.get(coord2)
            if d:
                outs[name2] = d
        if outs:
            out[name] = outs
    return out


def open_edges_rec1(g, mundanes):
    # returns a list of:
    # ((side, expanded offset), ((cell x, cell y), (side in cell, coord in cell)))
    edges = []
    maxx, maxy = max(g.keys())
    w, h = 1 + maxx, 1 + maxy
    assert w == h
    for x in range(w):
        edges.append((('top', x), (x, 0)))
        edges.append((('bottom', x), (x, maxy)))
    for y in range(h):
        edges.append((('left', y), (0, y)))
        edges.append((('right', y), (maxx, y)))
    # print(edges)
    rec_edges = []
    for (side, side_pos), coord in edges:
        p = g.get(coord)
        rg = mundanes[p]
        # print(side, side_pos, coord, p, rg)
        for (r_side, r_pos) in rg:
            if r_side == side:
                x, y = coord
                rec_edges.append(((side, side_pos * w + r_pos), (coord, (r_side, r_pos))))
    # rec_edges.sort()
    return rec_edges


OPPOSITE_SIDE = {
    'left': 'right',
    'right': 'left',
    'top': 'bottom',
    'bottom': 'top'
}


def neighbors_rec1(ctx, pos):
    g, mundanes = ctx
    # pos is ((cell x, cell y), (side in cell, offset on side in cell))
    (cx, cy), (side, offset) = pos

    # possible paths are:
    # move across cells in g at cost 1 if the sides line up.
    # take all paths across the current cell.

    # all paths across current cell
    c1 = g[(cx, cy)]
    paths = mundanes[c1][(side, offset)]
    for (new_side, new_offset), d in paths.items():
        yield (((cx, cy), (new_side, new_offset)), d)

    # go from this cell to the next one over at cost 1.
    if side == 'left':
        dx, dy = -1, 0
    elif side == 'right':
        dx, dy = +1, 0
    elif side == 'top':
        dx, dy = 0, -1
    elif side == 'bottom':
        dx, dy = 0, +1
    else:
        raise ValueError(side)

    n = cx + dx, cy + dy
    c1 = g.get(n)
    if c1:
        paths = mundanes[c1]
        opp_side = OPPOSITE_SIDE[side]
        opp_pair = (opp_side, offset)
        if opp_pair in paths:
            yield ((n, (opp_side, offset)), 1)



def solve_rec1(g, mundanes):
    edges1 = open_edges_rec1(g, mundanes)
    ctx = (g, mundanes)
    out = {}
    for name, coord in edges1:
        ds, _parents = dijkstra({coord}, neighbors_rec1, ctx)
        outs = {}
        for name2, coord2 in edges1:
            d = ds.get(coord2)
            if d:
                outs[name2] = d
        if outs:
            out[name] = outs
    return out


def min_distance(ds):
    candidates = []
    for (side, offset), targets in ds.items():
        if side != 'left':
            continue
        for (side, offset2), d in targets.items():
            if side == 'right':
                candidates.append((d, offset, offset2))
    return min(candidates)


def grid_size(g):
    maxx, maxy = max(g.keys())
    return maxx + 1, maxy + 1


def expand_grid(rooms, root, level):
    """Manually expand the room to the given recursion level.

    level 0 = root's mundane grid; level n = root's recursive grid expanded
    n-1 more times, with each letter finally replaced by its mundane grid.
    """
    letters = {(0, 0): root}
    for _ in range(level):
        new = {}
        for (x, y), c in letters.items():
            rg = rooms[c][1]
            w, h = grid_size(rg)
            for (rx, ry), rc in rg.items():
                new[(x * w + rx, y * h + ry)] = rc
        letters = new
    out = {}
    for (x, y), c in letters.items():
        mg = rooms[c][0]
        w, h = grid_size(mg)
        for (mx, my), mc in mg.items():
            out[(x * w + mx, y * h + my)] = mc
    return out


def solve_expanded(rooms, root, level):
    """Brute-force shortest left->right path across the fully expanded grid."""
    g = expand_grid(rooms, root, level)
    w, h = grid_size(g)
    starts = {(0, y) for y in range(h) if g.get((0, y)) == '.'}
    ds, _parents = dijkstra(starts, mundane_neighbors, g)
    ends = [ds[(w - 1, y)] for y in range(h) if (w - 1, y) in ds]
    return (w, h), min(ends) if ends else None



if __name__ == '__main__':
    chunks = [[]]
    for line in fileinput.input():
        line = line.strip()
        if not line:
            chunks += [[]]
        else:
            chunks[-1].append(line)

    rooms = {}
    for i in range(0, len(chunks), 4):
        chunk = chunks[i:i+4]
        room_chunk = chunk[0]
        assert len(room_chunk) == 1
        room = room_chunk[0][-3:-2]
        recursive = parse_grid(chunk[1])
        mundane = parse_grid(chunk[2])
        rooms[room] = (mundane, recursive)

    mundanes = {}
    for room, (mundane, _recursive) in rooms.items():
        paths = solve_mundane(mundane)
        mundanes[room] = paths
    print(min_distance(mundanes['T']))

    prevs = mundanes
    levels = [mundanes]
    for i in range(9):
        rec1s = {}
        for room in rooms:
            rec1 = solve_rec1(rooms[room][1], prevs)
            rec1s[room] = rec1
        prevs = rec1s
        levels.append(rec1s)
        print(i, min_distance(rec1s['T']))

    sys.exit(0)

    # Cross-check every room's level 1 (25x25 in the sample) grid.
    print('level 1, all rooms: room solver brute')
    for room in rooms:
        try:
            mine = min_distance(levels[1][room])[0]
        except ValueError:
            mine = None
        _size, brute = solve_expanded(rooms, room, 1)
        flag = '' if mine == brute else '  <-- MISMATCH'
        print(f'  {room}: {mine} {brute}{flag}')
        g = expand_grid(rooms, room, 1)
        # print_grid(g)
        # print('----')

    print('----')

    room = 't'
    t1 = levels[1][room]
    g = expand_grid(rooms, room, 1)
    print('mine:', t1)

    # Brute-force cross-check: expand the grid manually at each level.
    # Stops once the expanded grid would exceed ~1M cells.
    # level = 0
    # while True:
    #     mw, mh = grid_size(rooms['T'][0])
    #     rw, rh = grid_size(rooms['T'][1])
    #     if (mw * rw ** level) * (mh * rh ** level) > 1_000_000:
    #         break
    #     size, d = solve_expanded(rooms, 'T', level)
    #     print(f'brute force level {level} ({size[0]}x{size[1]}): {d}')
    #     level += 1
    # print(rec1s)
    # sample: all 40s
    # input: all 1306s

    # sample: all 204s
    # input: all 24832s





# Idea:
# x For each "mundane" grid, find the shortest paths between
#   each entry/exit using BFS. Label these (left, Y), (right, Y),
#   (top, X), (bottom, X).
# - For each first-level recursive grid, do the same but using
#   Dijkstra. State is (x, y, side+coord). For cells that are
#   touching, there's a cost 1 path from (right, Y) <-> (left, Y).
# - Relabel the entrance/exits so that they're "flat", i.e. the
#   same (left, Y) or (top, X) scheme.
# - Rinse & repeat and hope it doesn't blow up too much.

# Notes
# - Significant variance in connectivity by room.
#   Some have full, some have limited, some have none.
#   That gives me some hope that this won't blow up.


# 22197516894586 is too low

# 16015624 (me) vs
# 19472200 (AoC)
