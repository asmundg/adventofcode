"""Day 09: Peaceful Parlor

Part 1 requires us to check all squares for neighbours where we know
what the wire has to look like. This happens when two neighbours of a
square either connect to it or do not connect to it. This lets us
figure out what the shape of that square's wire must look like. We can
then add that square to the set of squares to check for new determined
neighbours, until the system is stable.

Part 2 reuses part 1, but now also requies us to fill in the remaining
blanks. This requires us to try possible candidates for tiles and
eliminate all candidates that produce an invalid circuit. This
eventually leaves us with a single valid candidate, which we add. We
can then recompress the circuit by running part 1 again, and keep
looking, until we have filled all squares.

"""

import os
from collections import deque
from textwrap import dedent

from . import cartesian

type Grid = dict[tuple[int, int], str]


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


def parse(data: str) -> Grid:
    grid: Grid = {}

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

    return grid


valid = {
    "|": ({cartesian.UP: "|F7", cartesian.DOWN: "|LJ"}, {cartesian.RIGHT: "#|FL", cartesian.LEFT: "#|7J"}),
    "-": ({cartesian.RIGHT: "-7J", cartesian.LEFT: "-FL"}, {cartesian.UP: "#-LJ", cartesian.DOWN: "#-F7"}),
    "F": ({cartesian.RIGHT: "-7J", cartesian.DOWN: "|LJ"}, {cartesian.UP: "#-LJ", cartesian.LEFT: "#|7J"}),
    "7": ({cartesian.DOWN: "|LJ", cartesian.LEFT: "-FL"}, {cartesian.UP: "#-LJ", cartesian.RIGHT: "#|FL"}),
    "L": ({cartesian.UP: "|F7", cartesian.RIGHT: "7J-"}, {cartesian.DOWN: "#F-7", cartesian.LEFT: "#|7J"}),
    "J": ({cartesian.UP: "|F7", cartesian.LEFT: "-FL"}, {cartesian.RIGHT: "#|FL", cartesian.DOWN: "#-F7"}),
}


def is_valid(node: tuple[int, int], grid: Grid) -> bool:
    val = grid.get(node, None)
    if val is None:
        return True
    if val == "#":
        return True

    for t in (0, 1):
        for direction in valid[val][t]:
            neighbour = cartesian.move(node, direction)
            if neighbour in grid and grid[neighbour] not in valid[val][t][direction]:
                return False

    return True


def should_add(node: tuple[int, int], val: str, grid: Grid) -> bool:
    conn_count = 0
    blocked_count = 0
    for direction in valid[val][0]:
        if known := grid.get(cartesian.move(node, direction), ""):
            if known in valid[val][0][direction]:
                conn_count += 1
    for direction in valid[val][1]:
        if known := grid.get(cartesian.move(node, direction), ""):
            if known in valid[val][1][direction]:
                blocked_count += 1

    if conn_count > 1 or blocked_count > 1:
        return True
    else:
        return False


def can_add(node: tuple[int, int], val: str, grid: Grid) -> bool:
    invalid = 0
    for direction in valid[val][0]:
        if known := grid.get(cartesian.move(node, direction), ""):
            if not known in valid[val][0][direction]:
                invalid += 1
    for direction in valid[val][1]:
        if known := grid.get(cartesian.move(node, direction), ""):
            if not known in valid[val][1][direction]:
                invalid += 1

    return not invalid


def compress(grid: Grid, to_check: set[tuple[int, int]]) -> Grid:
    grid = grid.copy()
    while to_check:
        c = to_check.pop()
        for check in cartesian.neighbors(c):
            if check in grid:
                continue

            for cand in "|-F7LJ":
                if should_add(check, cand, grid):
                    grid[check] = cand
                    to_check.add(check)
                    break
    return grid


def part1(grid: Grid) -> int:
    grid = compress(grid, set(grid.keys()))
    cost = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    return sum(cost.get(n, 0) * (1 + y + x * 1000) for (y, x), n in grid.items())


def loop_length(grid: Grid, start: tuple[int, int]) -> tuple[bool, set[tuple[int, int]]]:
    START_DIRECTIONS = {
        "|": cartesian.DOWN,
        "-": cartesian.RIGHT,
        "F": cartesian.UP,
        "7": cartesian.UP,
        "L": cartesian.DOWN,
        "J": cartesian.DOWN,
    }

    TURNS = {
        "|": {cartesian.UP: cartesian.UP, cartesian.DOWN: cartesian.DOWN},
        "-": {cartesian.RIGHT: cartesian.RIGHT, cartesian.LEFT: cartesian.LEFT},
        "F": {cartesian.UP: cartesian.RIGHT, cartesian.LEFT: cartesian.DOWN},
        "7": {cartesian.RIGHT: cartesian.DOWN, cartesian.UP: cartesian.LEFT},
        "L": {cartesian.DOWN: cartesian.RIGHT, cartesian.LEFT: cartesian.UP},
        "J": {cartesian.RIGHT: cartesian.UP, cartesian.DOWN: cartesian.LEFT},
    }

    if grid.get(start, "#") == "#":
        return False, set()

    direction = START_DIRECTIONS[grid[start]]
    current = start
    visited: set[tuple[int, int]] = set()
    while current in grid and grid[current] in TURNS:
        next_direction = TURNS[grid[current]].get(direction)
        if next_direction is None:
            return False, visited
        else:
            direction = next_direction
        current = cartesian.move(current, direction)
        visited.add(current)

        if current == start:
            return True, visited

    return False, visited


def part2(grid: Grid) -> int:
    TILES = "|-F7LJ"

    goal = 0
    search: deque[tuple[tuple[int, int], set[str]]] = deque()
    grid = compress(grid, set(grid.keys()))

    max_y = max(node[0] for node in grid.keys())
    max_x = max(node[1] for node in grid.keys())
    for y in range(max_y):
        for x in range(max_x):
            if grid.get((y, x), "") != "#":
                goal += 1
            if grid.get((y, x), None) is None:
                if any(n for n in cartesian.neighbors((y, x)) if n in grid):
                    search.append(((y, x), set(TILES)))

    while search:
        node, candidates = search.popleft()
        if node in grid:
            continue

        eliminated: set[str] = set()
        for candidate in candidates:
            if not can_add(node, candidate, grid):
                eliminated.add(candidate)
                continue

            next_grid = grid.copy()
            next_grid[node] = candidate
            next_grid = compress(next_grid, {node})

            loop_checked = set()
            valid: bool = True
            for yx in next_grid.keys() - grid.keys():
                if not is_valid(yx, next_grid):
                    valid = False
                    break
                if yx not in loop_checked:
                    has_loop, nodes = loop_length(next_grid, yx)
                    loop_checked.update(nodes)
                    if has_loop and len(nodes) < goal:
                        valid = False
                        break

            if not valid:
                eliminated.add(candidate)

        remaining_candidates = candidates - eliminated
        assert remaining_candidates

        if len(remaining_candidates) == 1:
            grid[node] = remaining_candidates.pop()
            grid = compress(grid, {node})

            for neigh in cartesian.neighbors(node):
                if neigh not in grid:
                    search.append((neigh, set(TILES)))
        else:
            search.append((node, remaining_candidates))

    cost = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}
    return sum(cost.get(n, 0) * (1 + y + x * 1000) for (y, x), n in grid.items())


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
        F-7#F7
        L.....
        F..JF.
        L..7..
        F.....
        L-J#LJ
        """
    ).strip()
    assert part2(parse(data)) == 662985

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
    assert part2(parse(data)) == 2663193


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data())))
