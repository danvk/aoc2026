#!/usr/bin/env python
from collections import Counter
import fileinput

inp = next(line.strip() for line in fileinput.input())
print(inp)

pat = 'roygbv'
let_to_idx = {let: i for i, let in enumerate(pat)}

pos = 0
part1 = 0
for let in inp:
    np = let_to_idx[let]
    delta = (np - pos + 6) % 6
    if delta == 0:
        delta = 6
    # print(delta)
    part1 += delta
    pos = np

print(part1)

let_cnts = Counter(inp)
print(let_cnts)
pos = 0
part2 = 0
while sum(let_cnts.values()) > 0:
    picked = None
    delta = 6
    while not picked:
        np = (pos + delta) % 6
        nlet = pat[np]
        if let_cnts.get(nlet):
            picked = nlet
        else:
            delta -= 1
            assert delta > 0
    part2 += delta
    pos = np
    # print(f'pick {nlet} with {delta=}')
    let_cnts[nlet] -= 1

print(part2)
