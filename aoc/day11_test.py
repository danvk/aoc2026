# Tests for https://adventofcode.com/2026/day/11
# Run from the repo root with:
#   uv run --with pytest python -m pytest aoc/day11_test.py
from aoc.day11 import LinearRange, evaluate, forward, merge_ranges, parse_instr


def test_evaluate():
    instrs = [
        parse_instr("acc = acc + 100"),
        parse_instr("acc = 50 - acc"),
    ]

    assert -50 == evaluate(instrs, 0)
    assert 0 == evaluate(instrs, -50)


def test_forward():
    instr = parse_instr("acc = acc + 100")
    instr2 = parse_instr("acc = acc + 10 if acc < 20")

    range = LinearRange(domain=(0, 100), range=(0, 100))
    assert forward(instr, range) == [LinearRange(domain=(0, 100), range=(100, 200))]

    assert forward(instr2, range) == [
        LinearRange(domain=(0, 19), range=(10, 29)),
        LinearRange(domain=(20, 100), range=(20, 100)),
    ]

    instr3 = parse_instr("acc = 10 - acc if acc > 10")
    assert forward(instr3, range) == [
        LinearRange(domain=(0, 10), range=(0, 10)),
        LinearRange(domain=(11, 100), range=(-1, -90))
    ]


def test_merge_ranges():
    assert merge_ranges([
        LinearRange(domain=(0, 9), range=(0, 9)),
        LinearRange(domain=(10, 10), range=(10, 10)),
        LinearRange(domain=(11, 100), range=(-1, -90))
    ]) == [
        LinearRange(domain=(0, 10), range=(0, 10)),
        LinearRange(domain=(11, 100), range=(-1, -90))
    ]

    # Merging single-value ranges is tricky
    assert (
        merge_ranges(
            [
                LinearRange(domain=(415, 415), range=(2385, 2385)),
                LinearRange(domain=(416, 416), range=(2385, 2385)),
                LinearRange(domain=(417, 419), range=(2386, 2388)),
            ]
        )
        ==
            [
                LinearRange(domain=(415, 415), range=(2385, 2385)),
                LinearRange(domain=(416, 419), range=(2385, 2388)),
            ]
    )


def test_range_forward_reverse():
    range = LinearRange(domain=(0, 100), range=(100, 200))
    assert range.forward(0) == 100
    assert range.forward(50) == 150
    assert range.forward(100) == 200

    range2 = LinearRange(domain=(0, 100), range=(200, 100))
    assert range2.forward(0) == 200
    assert range2.forward(50) == 150
    assert range2.forward(100) == 100

    assert range.reverse(100) == 0
    assert range.reverse(150) == 50
    assert range.reverse(200) == 100

    assert range2.reverse(200) == 0
    assert range2.reverse(150) == 50
    assert range2.reverse(100) == 100


def test_range1():
    range = LinearRange(domain=(0, 100), range=(200, 100))
    instr = parse_instr("acc = 200 - acc if acc > 100")
    assert evaluate([instr], 100) == 100
    assert evaluate([instr], 101) == 99
    assert forward(instr, range) == [
        LinearRange(domain=(0, 99), range=(0, 99)),
        LinearRange(domain=(100, 100), range=(100, 100))
    ]


# []
# acc = acc + 10 if acc < 20  [MIN - 100, 19] -> []
# acc = acc + 100             [MIN - 100, MAX - 100] -> [MIN, MAX]
#                             [MIN, MAX] -> [MIN, MAX]


# acc = acc + 10 if acc < 20 [(MIN, 19) -> (MIN+10, 29), (20, MAX) -> (20, MAX)]
# acc = acc + 100            [(MIN, 19) -> (MIN+10, 29), (20, MAX) -> (20, MAX)]
#
