"""Day 10: Icy Expanse

BFS town. Part 2 is more involved because the number of superpositions
becomes way too large for some of the inputs. We can prune the search
paths there by using an A* pattern to prioritize moves that take us
closer to the goal, where the estimate is based on the max bfs-based
length from each position to the goal. This lets us quickly find _a_
path that works for all robots, after which we can start pruning all
search paths where steps + max_remaining is more than the current
best.
"""

import os
from dataclasses import dataclass
from functools import cache
from heapq import heappop, heappush
from textwrap import dedent

from . import cartesian


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


@dataclass(frozen=True)
class Grid:
    walls: set[tuple[int, int]]
    robots: list[tuple[int, int]]
    shelters: list[tuple[int, int]]


def parse(data: str) -> list[Grid]:
    regions: list[Grid] = []

    for region in data.strip().split("\n\n"):
        walls: set[tuple[int, int]] = set()
        robots: list[tuple[int, int]] = []
        shelters: list[tuple[int, int]] = []
        for y, line in enumerate(region.split("\n")):
            for x, char in enumerate(line):
                match char:
                    case "@":
                        robots.append((y, x))
                    case "#":
                        walls.add((y, x))
                    case "S":
                        shelters.append((y, x))

        regions.append(Grid(walls, robots, shelters))

    return regions


def bfs(walls: set[tuple[int, int]], start: tuple[int, int], end: tuple[int, int]) -> int:
    visited = {start}
    search = [(start, 0)]
    while search:
        node, steps = search.pop(0)
        if node == end:
            return steps

        for direction in cartesian.neighbors((0, 0)):
            n = cartesian.move(node, direction)
            if n not in walls and n not in visited:
                search.append((n, steps + 1))
                visited.add(n)

    raise ValueError()


def part1(regions: list[Grid]) -> int:
    res = 1
    for region in regions:
        res *= sum(bfs(region.walls, robot, shelter) for robot, shelter in zip(region.robots, region.shelters))
    return res


def multi_bfs(walls: set[tuple[int, int]], robots: list[tuple[int, int]], shelters: list[tuple[int, int]]) -> int:
    @cache
    def cached_bfs(start: tuple[int, int], end: tuple[int, int]) -> int:
        return bfs(walls, start, end)

    visited = {tuple(robots): 0}
    search = [(max(cached_bfs(node, shelter) for node, shelter in zip(robots, shelters)), 0, tuple(robots))]

    best = float("inf")
    while search:
        _, steps, nodes = heappop(search)
        if steps + max(cached_bfs(node, end) for node, end in zip(nodes, shelters)) >= best:
            continue

        if all(node in shelters for node in nodes):
            best = min(best, steps)
            continue

        for n in cartesian.neighbors((0, 0)):
            moved = tuple(
                [(cartesian.move(node, n) if cartesian.move(node, n) not in walls else node) for node in nodes]
            )
            if visited.get(moved, float("inf")) > steps + 1:
                heappush(
                    search, (max(steps + cached_bfs(node, end) for node, end in zip(moved, shelters)), steps + 1, moved)
                )
                visited[moved] = steps + 1

    return int(best)


def part2(regions: list[Grid]) -> int:
    res = 1
    for region in regions:
        res *= multi_bfs(region.walls, region.robots, region.shelters)
    return res


def test_part1() -> None:
    data = dedent(
        """
        ###################
        #@#...#@....#@....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

        #########################
        #@..#.#@....#@..#.#@....#
        #.###.#.#####.#.#.#####.#
        #.....#.#...#.#.#.#.#...#
        #####.#.#.###.###.#.#.###
        #....S#....S#....S#....S#
        #########################

        #########################
        #@..#...#@....#.#@......#
        #.#.#.#.#.#####.#.#.#####
        #.#...#.#.#.....#.#.....#
        #.#######.#.###.#.#####.#
        #...#...#.#...#.#.#...#.#
        #.#.#.###.###.#.#.###.#.#
        #.#....S#.....#S#...#..S#
        #########################
        """
    )
    assert part1(parse(data)) == 48384


def test_part2() -> None:
    data = dedent(
        """
        ###################
        #@#...#@....#@....#
        #.#.#.#.###.#.#####
        #...#.#.#.#.#.#...#
        #.#####.#.#.#.#.#.#
        #....S#...#S#...#S#
        ###################

        #########################
        #@..#.#@....#@..#.#@....#
        #.###.#.#####.#.#.#####.#
        #.....#.#...#.#.#.#.#...#
        #####.#.#.###.###.#.#.###
        #....S#....S#....S#....S#
        #########################

        #########################
        #@..#...#@....#.#@......#
        #.#.#.#.#.#####.#.#.#####
        #.#...#.#.#.....#.#.....#
        #.#######.#.###.#.#####.#
        #...#...#.#...#.#.#...#.#
        #.#.#.###.###.#.#.###.#.#
        #.#....S#.....#S#...#..S#
        #########################
        """
    )
    assert part2(parse(data)) == 21 * 16 * 34


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data())))
