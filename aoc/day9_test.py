# Tests for https://adventofcode.com/2026/day/9
# Run from the repo root with:
#   uv run pytest aoc/day9_test.py
import pytest

from aoc.day9 import PIPES, candidates, follow


def parse(text):
    grid = {}
    for y, line in enumerate(text.strip().splitlines()):
        for x, c in enumerate(line.strip()):
            grid[(x, y)] = c
    return grid


def cands(text, pos):
    return sorted(candidates(parse(text), pos))


ALL = sorted(PIPES.keys())


def test_unconstrained_center():
    grid = """
    ...
    ...
    ...
    """
    assert cands(grid, (1, 1)) == ALL


def test_corners_and_edges():
    grid = """
    ...
    ...
    ...
    """
    # Edges of the grid act like '#'.
    assert cands(grid, (0, 0)) == ["F"]
    assert cands(grid, (2, 0)) == ["7"]
    assert cands(grid, (0, 2)) == ["L"]
    assert cands(grid, (2, 2)) == ["J"]
    assert cands(grid, (1, 0)) == sorted(["-", "7", "F"])
    assert cands(grid, (0, 1)) == sorted(["|", "F", "L"])


def test_wall_neighbor():
    grid = """
    ...
    #..
    ...
    """
    # Can't connect left into a wall.
    assert cands(grid, (1, 1)) == sorted(["|", "F", "L"])


def test_neighbor_pointing_away():
    grid = """
    ...
    |..
    ...
    """
    # '|' on the left doesn't connect right, so we can't connect left.
    assert cands(grid, (1, 1)) == sorted(["|", "F", "L"])


def test_two_connecting_neighbors_straight():
    grid = """
    ...
    -.-
    ...
    """
    assert cands(grid, (1, 1)) == ["-"]


def test_two_connecting_neighbors_corner():
    grid = """
    ...
    -..
    .|.
    """
    assert cands(grid, (1, 1)) == ["7"]


def test_three_connecting_neighbors_is_impossible():
    grid = """
    .|.
    -.-
    ...
    """
    assert cands(grid, (1, 1)) == []


@pytest.mark.parametrize(
    "grid, expected",
    [
        # Left neighbor points at us: we must connect left.
        (
            """
            ...
            -..
            ...
            """,
            sorted(["-", "7", "J"]),
        ),
        # Upper neighbor points at us: we must connect up.
        (
            """
            .|.
            ...
            ...
            """,
            sorted(["|", "J", "L"]),
        ),
        # Right neighbor points at us: we must connect right.
        (
            """
            ...
            ..J
            ...
            """,
            sorted(["-", "F", "L"]),
        ),
        # Lower neighbor points at us: we must connect down.
        (
            """
            ...
            ...
            .L.
            """,
            sorted(["|", "7", "F"]),
        ),
    ],
)
def test_one_connecting_neighbor_must_be_used(grid, expected):
    """A neighbor that points at us has to be connected to.

    Otherwise that neighbor's pipe dead-ends into the side of ours, giving it
    only one real connection (and our pipe a third "incoming" one).
    """
    assert cands(grid, (1, 1)) == expected


def test_follow_proper_cycle():
    g = parse("""
    F-7
    |#|
    L-J
    """)
    seq, is_cyc = follow((0, 0), g)
    assert is_cyc
    assert len(seq) == 8
    assert len(set(seq)) == 8


def test_follow_open_path():
    g = parse("""
    F-.
    |#.
    L-.
    """)
    seq, is_cyc = follow((1, 0), g)
    assert not is_cyc
