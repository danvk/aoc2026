#!/usr/bin/env python

import fileinput
from collections import Counter
import math
import itertools

c = Counter()
for line in fileinput.input():
    line = int(line.strip())
    c[line] += 1

ns = c.most_common(3)
print(ns)
print(math.prod(n for n, _cnt in ns))

rns = [*reversed(c.most_common())][:3]
print(rns)
print(math.prod(n for n, _cnt in rns))
