# Tests for https://adventofcode.com/2026/day/11
# Run from the repo root with:
#   uv run --with pytest python -m pytest aoc/day11_test.py
from aoc.day11 import LinearRange, evaluate, invert, parse_instr


def test_evaluate():
    instrs = [
        parse_instr("acc = acc + 100"),
        parse_instr("acc = 50 - acc"),
    ]

    assert -50 == evaluate(instrs, 0)
    assert 0 == evaluate(instrs, -50)


def test_invert():
    instr = parse_instr("acc = acc + 100")
    range = LinearRange(domain=(0, 10), range=(10, 20))
    pre_range = invert(instr, range)
    assert pre_range == [LinearRange(domain=(-100, -90), range=(10, 20))]

    instr2 = parse_instr("acc = 100 - acc")
    pre_range2 = invert(instr2, range)
    assert pre_range2 == [LinearRange(domain=(90, 100), range=(20, 10))]

    instr3 = parse_instr("acc = acc + 100 if acc < 1000")
    pre_range3 = invert(instr3, range)
    assert pre_range3 == [LinearRange(domain=(-100, -90), range=(10, 20))]

# []
# acc = acc + 10 if acc < 20  [MIN - 100, 19] -> []
# acc = acc + 100             [MIN - 100, MAX - 100] -> [MIN, MAX]
#                             [MIN, MAX] -> [MIN, MAX]


# acc = acc + 10 if acc < 20 [(MIN, 19) -> (MIN+10, 29), (20, MAX) -> (20, MAX)]
# acc = acc + 100
#