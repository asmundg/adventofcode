"""Day 02: Fulminating Farmland

We can count our way to success here, using a cycling iterator to find
the distance to the next waypoint. Part 2 just requires sorting the
remaining waypoints by the part 1 value for a program just containing
that waypoint (and our current position), then taking the highest
value, remembering to update the position.
"""

import os
from itertools import cycle


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


def parse(data: str) -> str:
    return data.strip()


def part1(program: str, start: str = "r") -> int:
    waypoints = cycle("roygbv")
    while next(waypoints) != start:
        continue

    steps = 0
    for step in program:
        steps += 1
        while next(waypoints) != step:
            steps += 1
    return steps


def part2(program: str) -> int:
    waypoints: dict[str, int] = {}
    for w in program:
        waypoints[w] = waypoints.setdefault(w, 0) + 1

    steps = 0
    current = "r"
    while waypoints:
        w, s = sorted([(k, part1(k, current)) for k in waypoints.keys()], key=lambda t: t[1])[-1]

        steps += s
        current = w
        waypoints[w] -= 1
        if waypoints[w] == 0:
            waypoints.pop(w)

    return steps


def test_part1() -> None:
    assert part1(parse("obbvb")) == 16
    assert part1(parse("roygbv")) == 11
    assert part1(parse("vbgyor")) == 30
    assert part1(parse("vvvvvv")) == 35


def test_part2() -> None:
    assert part2(parse("rybryb")) == 32
    assert part2(parse("vrvbvg")) == 33
    assert part2(parse("groovyyoyo")) == 55
    assert part2(parse("roygbvroygbvroygbv")) == 103


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data())))
