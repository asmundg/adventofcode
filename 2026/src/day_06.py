"""Day 06: Obscured Airfield

The classic geometry tracing problem strikes again! Part 1 requires us
to realize that we can model the problem as a set of concentric boxes,
where every node on the inside has four connections. This means we can
recognize all nodes in the outmost box by filtering for 3 or two
connections (on the corners). After that, the next box in consists of
all nodes connected to the previous box. Repeat until we reach a box
with size 1.

In part 2, we need to extend this and figure out _where_ the nodes
are. We use the concentric boxes again. Because we can flip and rotate
the figure to place any corner and direction in the top left, we
select each corner in the outmost box as the top left corner and then
trace right into the chosen connection (we know which connections are
part of the same box). For the remaining nodes in the box, there will
only be one unvisited connection in the same box, so we can continue
tracing right until we get back to the starting point. Along the way,
we note the (y,x) offsets, taking care to turn right at corners. We
also track which direction faces "into" the figure from the given
node.

Once the outer box is traced, we can trace the next box inwards. This
just requires visiting all nodes in that box, look at the facing we
saved from the connected node in the previous shell, and updating
coordinates and facing.

Finally, we can pick the validation set, compute (dy,dx) offsets for
the first node and check if the other nodes match. If they don't, the
orientation is wrong, and we continue to the next candidate. If they
do, we have the correct layout and are done.
"""

import os
from textwrap import dedent

from . import cartesian


def read_data() -> str:
    day = os.path.basename(__file__).split(".")[0].split("_")[1]
    fname = os.path.join(os.path.dirname(__file__), "input", f"{day}.input")

    with open(fname, encoding="utf-8") as handle:
        return handle.read().strip()


def parse(data: str) -> dict[int, set[int]]:
    connections: dict[int, set[int]] = {}
    for line in data.strip().split("\n"):
        a, b = line.split("-")
        for n in b.split(","):
            connections.setdefault(int(a), set()).add(int(n))
            connections.setdefault(int(n), set()).add(int(a))
    return connections


def find_shells(connections: dict[int, set[int]]) -> list[set[int]]:
    visited: set[int] = set()
    s: list[set[int]] = []
    s.append({n for n, c in connections.items() if len(c) <= 3})
    while len(s[-1]) > 1:
        visited.update(s[-1])
        s.append({n for n, c in connections.items() if n not in visited and c.intersection(s[-1])})
    return s


def part1(connections: dict[int, set[int]]) -> int:
    return find_shells(connections)[-1].pop()


def part2(connections: dict[int, set[int]], target: int, validation: dict[int, tuple[int, int]]) -> str:
    shells = find_shells(connections)
    corners = {n for n in shells[0] if len(connections[n]) == 2}
    for start_corner in corners:
        for right_hand in connections[start_corner]:
            cursor = (0, 0)
            direction = cartesian.RIGHT
            coordinates: dict[int, tuple[int, int]] = {start_corner: cursor}
            facing: dict[int, tuple[int, int]] = {}
            next_nodes = [right_hand]
            while next_nodes:
                assert len(next_nodes) == 1, coordinates
                node = next_nodes[0]
                cursor = cartesian.move(cursor, direction)
                coordinates[node] = cursor
                facing[node] = cartesian.RIGHT_TURN[direction]
                if len(connections[node]) == 2:
                    direction = cartesian.RIGHT_TURN[direction]
                next_nodes = [n for n in connections[node] if n in shells[0] and n not in coordinates]

            for last_shell, shell in zip(shells[:-1], shells[1:]):
                for node in shell:
                    from_last_shell = next(n for n in connections[node] if n in last_shell)
                    coordinates[node] = cartesian.move(coordinates[from_last_shell], facing[from_last_shell])
                    facing[node] = facing[from_last_shell]

            a_node, a_coord = next(iter(validation.items()))
            dy, dx = a_coord[0] - coordinates[a_node][0], a_coord[1] - coordinates[a_node][1]
            for v_node, v_coord in list(validation.items())[1:]:
                if (coordinates[v_node][0] + dy, coordinates[v_node][1] + dx) != v_coord:
                    break
            else:
                return ",".join((str(coordinates[target][1] + dx), str(coordinates[target][0] + dy)))

    assert False


def test_part1() -> None:
    data = dedent(
        """
        7-8
        6-9,8
        1-4,6
        5-7,6,2
        9-2,4
        3-1
        8-3
        """
    ).strip()
    assert part1(parse(data)) == 6


def test_part2() -> None:
    data = dedent(
        """
        7-8
        6-9,8
        1-4,6
        5-7,6,2
        9-2,4
        3-1
        8-3
        """
    ).strip()
    assert part2(parse(data), 7, {1: (20, 11), 2: (22, 10), 3: (20, 12)}) == "12,22"


if __name__ == "__main__":
    print(part1(parse(read_data())))
    print(part2(parse(read_data()), 2026, {1: (30, 47), 2: (59, 29), 3: (35, 56)}))
