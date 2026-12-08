#!/usr/bin/env python
# https://adventofcode.com/2026/day/8

import fileinput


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


def step(seed: str, n: int) -> str:
    seq = seed[n-1:n-1+n]
    seq = ''.join(reversed(seq))
    return seed + seq

init_seed = seed
print(seed)
for i in range(1, 1000):
    seed = step(seed, i)
    print(i, seed)

    if len(seed) >= start + length:
        print(seed[start-1:start+length-1])
        break

# 100 trillion
# 100_000_000_000_000

seed = init_seed
init_start = start
start = start + 100_000_000_000_000
ranges = [((0, len(seed)), (0, len(seed) - 1))]
n = 1
while True:
    src = (n-1+n, n-1)
    dst_start = ranges[-1][0][1]
    dst = (dst_start, dst_start + n)
    ranges.append((dst, src))
    print(dst_start + n, start + length)
    if dst_start + n > start + length:
        break
    n += 1

print(len(ranges))
print(ranges[-1])
print(ranges[0:10])

def read(n: int):
    if n < len(init_seed):
        return init_seed[n]
    for (start, end), (src_start, src_end) in ranges:
        if n >= start and n < end:
            offset = n - start
            pos = src_start - offset - 1
            return read(pos)
    assert False, n

# for i in range(20):
#     print(i, read(i))

password = ''
for n in range(init_start - 1, init_start + length - 1):
    password += read(n)
print(password)

password = ''
for n in range(start - 1, start + length - 1):
    password += read(n)
print(password)
