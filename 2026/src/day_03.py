"""Day 03: Foggy Forest

Geometry is hard! This is mostly a pairwise comparison, where for each
pair of trees, you're looking for another pair of trees with the same
spacing. As usual, lookups are fast if we just store the coordinates
of the trees and ignore the empty spaces.

For the rotation in part 2, the next pair starts at the offset you get
by adding dx and subtracting dy to the origin's y and x
coordinates. And obviously, part 1 is actually just a special case of
this where there is never any dy in the initial pair.
"""

import os
from textwrap import dedent


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


def parse(data: str) -> set[tuple[int, int]]:
    trees: set[tuple[int, int]] = set()
    for y, line in enumerate(data.split("\n")):
        for x, char in enumerate(line):
            if char == "#":
                trees.add((y, x))

    return trees


def part1(trees: set[tuple[int, int]], rotate=False) -> int:
    count = 0
    for y1, x1 in trees:
        for y2, x2 in trees:
            if (y2 < y1 if rotate else y2 != y1) or x2 <= x1:
                continue
            yd = y2 - y1
            xd = x2 - x1
            if (y1 + xd, x1 - yd) in trees and (y1 + xd + yd, x1 - yd + xd) in trees:
                count += 1
    return count


def part2(trees: set[tuple[int, int]]) -> int:
    return part1(trees, rotate=True)


def test_part1() -> None:
    data = dedent(
        """
        #...#
        .....
        .....
        .....
        #...#
        """
    ).strip()
    assert part1(parse(data)) == 1

    data = dedent(
        """
        #####
        #####
        #####
        #####
        #####
        """
    ).strip()
    assert part1(parse(data)) == 30


def test_part2() -> None:
    data = dedent(
        """
        #...#
        .....
        .....
        .....
        #...#
        """
    ).strip()
    assert part2(parse(data)) == 1

    data = dedent(
        """
        .#...
        ....#
        .....
        #....
        ...#.
        """
    ).strip()
    assert part2(parse(data)) == 1

    data = dedent(
        """
        ..#....
        ....#..
        .#....#
        ...#...
        #....#.
        ..#....
        ....#..
        """
    ).strip()
    assert part2(parse(data)) == 6

    data = dedent(
        """
        #.###
        .##.#
        ##.##
        .#.#.
        .##.#
        """
    ).strip()
    assert part2(parse(data)) == 5


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data())))
