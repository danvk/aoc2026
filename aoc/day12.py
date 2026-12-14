#!/usr/bin/env python
# https://adventofcode.com/2026/day/12
import fileinput
import heapq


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
        if s == ((0, 2), ('right', 2)):
            print(f'Setting d[{s}] =  {d0}, {d_prev=}')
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
    print(edges)
    rec_edges = []
    for (side, side_pos), coord in edges:
        p = g.get(coord)
        rg = mundanes[p]
        print(side, side_pos, coord, p, rg)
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
    # find all the open edges
    pass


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


    for room, (mundane, recursive) in rooms.items():
        print(f'Room {room}:')
        print('Mundane:')
        print_grid(mundane)
        print('Recursive:')
        print_grid(recursive)

    print('---')
    g = rooms['T'][0]
    starts = {(0, 2)}
    ds, parents = dijkstra(starts, mundane_neighbors, g)
    print(ds)
    dg = {}
    for p, c in g.items():
        d = ds.get(p)
        dg[p] = str(d) if d is not None else c

    print_grid(dg)
    # print(open_edges(g))
    mundanes = {}
    for room, (mundane, _recursive) in rooms.items():
        paths = solve_mundane(mundane)
        mundanes[room] = paths
        print(room, paths)

    print('---')
    print_grid(rooms['T'][1])
    edges1 = open_edges_rec1(rooms['T'][1], mundanes)
    print(edges1)
    ctx = (rooms['T'][1], mundanes)
    left_edges = {
        pos for (side, full_offset), pos in edges1 if side == 'left'
    }
    right_edges = {
        pos for (side, full_offset), pos in edges1 if side == 'right'
    }
    for (side, full_offset), pos in edges1:
        if side != 'left':
            continue
        starts.add(pos)

    print('---')
    print(left_edges)
    print('---')
    paths, parents = dijkstra(left_edges, neighbors_rec1, ctx)
    # (('right', 22), ((4, 4), ('right', 2)))
    for k, v in paths.items():
        if k in right_edges:
            print(k, ': ', v)
    print('---')
    for t in trace(parents, paths, ((4, 2), ('right', 2))):
        print(t)

    print('---')
    print([*neighbors_rec1(ctx, ((0, 2), ('left', 2)))])
    print([*neighbors_rec1(ctx, ((0, 2), ('right', 2)))])

    print(paths[((0, 2), ('right', 2))])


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
