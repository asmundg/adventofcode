"""Day 08:"""

import os
from dataclasses import dataclass
from textwrap import dedent

from . import cartesian


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


@dataclass(frozen=True)
class Grid:
    grid: dict[tuple[int, int], str]
    max_y: int
    max_x: int


def parse(data: str) -> Grid:
    grid: dict[tuple[int, int], str] = {}

    y, x = 0, 0
    for y, line in enumerate(data.strip().split("\n")):
        for x, char in enumerate(line):
            if char in "#|-F7LJ":
                grid[(y, x)] = char
    max_x = x
    max_y = y
    for x in range(-1, max_x + 2):
        grid[(-1, x)] = "#"
        grid[(max_y + 1, x)] = "#"
    for y in range(-1, max_y + 2):
        grid[(y, -1)] = "#"
        grid[(y, max_x + 1)] = "#"

    return Grid(grid, max_y, max_x)


valid = {
    "|": ({cartesian.UP: "|F7", cartesian.DOWN: "|LJ"}, {cartesian.RIGHT: "#|FL", cartesian.LEFT: "#|7J"}),
    "-": ({cartesian.RIGHT: "-7J", cartesian.LEFT: "-FL"}, {cartesian.UP: "#-LJ", cartesian.DOWN: "#-F7"}),
    "F": ({cartesian.RIGHT: "-7J", cartesian.DOWN: "|LJ"}, {cartesian.UP: "#-LJ", cartesian.LEFT: "#|7J"}),
    "7": ({cartesian.DOWN: "|LJ", cartesian.LEFT: "-FL"}, {cartesian.UP: "#-LJ", cartesian.RIGHT: "#|FL"}),
    "L": ({cartesian.UP: "|F7", cartesian.RIGHT: "7J-"}, {cartesian.DOWN: "#F-7", cartesian.LEFT: "#|7J"}),
    "J": ({cartesian.UP: "|F7", cartesian.LEFT: "-FL"}, {cartesian.RIGHT: "#|FL", cartesian.DOWN: "#-F7"}),
}


def validate(node: tuple[int, int], val: str, grid: Grid) -> bool:
    conn_count = 0
    blocked_count = 0
    for direction in valid[val][0]:
        if known := grid.grid.get(cartesian.move(node, direction), ""):
            if known in valid[val][0][direction]:
                conn_count += 1
    for direction in valid[val][1]:
        if known := grid.grid.get(cartesian.move(node, direction), ""):
            if known in valid[val][1][direction]:
                blocked_count += 1

    if conn_count > 1 or blocked_count > 1:
        return True
    else:
        return False


def part1(grid: Grid) -> int:
    to_check: set[tuple[int, int]] = set(grid.grid.keys())
    while to_check:
        c = to_check.pop()
        for check in cartesian.neighbors(c):
            if check in grid.grid:
                continue

            for cand in "|-F7LJ":
                if validate(check, cand, grid):
                    grid.grid[check] = cand
                    to_check.add(check)
                    break

    for y in range(-1, grid.max_y + 2):
        for x in range(-1, grid.max_x + 2):
            print(grid.grid.get((y, x), "."), end="")
        print("")

    cost = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    return sum(cost.get(n, 0) * (1 + y + x * 1000) for (y, x), n in grid.grid.items())


def part2(grid: Grid) -> int:
    return -1


def test_part1() -> None:
    data = dedent(
        """
        F-7
        |#|
        L-J
        """
    )
    assert part1(parse(data)) == 50104

    data = dedent(
        """
        ...#..
        ......
        F...F.
        L..7..
        ......
        ...#..
        """
    )
    assert part1(parse(data)) == 290521

    data = dedent(
        """
        ..........
        .|.F..|...
        ..|....-..
        ...L.F-..J
        L...#...-.
        .....-...|
        ..7#L..|..
        |.........
        ..||..-.-.
        ..........
        """
    ).strip()
    assert part1(parse(data)) == 1853455


def test_part2() -> None:
    data = dedent(
        """
        Seed: abcde
        Password start: 60
        Password length: 8
        """
    ).strip()
    # assert part2(parse(data)) == "edebcaac"


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data())))
