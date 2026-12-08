#!/usr/bin/env python
# https://adventofcode.com/2026/day/8

import fileinput


def step(seed: str, n: int) -> str:
    seq = seed[n-1:n-1+n]
    seq = ''.join(reversed(seq))
    return seed + seq


seed = None
start = None
length = None
for line in fileinput.input():
    line = line.strip()
    print(line)
    if 'Seed' in line:
        seed = line.split(': ')[1]
    elif 'start' in line:
        start = int(line.split(': ')[1])
    elif 'length' in line:
        length = int(line.split(': ')[1])
    else:
        raise ValueError(line)

assert seed
assert start
assert length
print(seed, start, length)

print(seed)
for i in range(1, 1000):
    seed = step(seed, i)
    print(i, seed)

    if len(seed) >= start + length:
        print(seed[start-1:start+length-1])
        break

# 100 trillion
# 100_000_000_000_000
