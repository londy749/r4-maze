#!/usr/bin/env python3
# Saidov D.E., IUK6-31. Lab 4, variant 15.
from __future__ import annotations

import argparse
import sys
from collections import deque
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter_ns

WALL, PASS, START, EXIT = 4, 2, 10, 9
DR = {"U": -1, "D": 1, "L": 0, "R": 0}
DC = {"U": 0, "D": 0, "L": -1, "R": 1}


@dataclass
class Maze:
    rows: int
    cols: int
    cells: list[int]
    order: str
    start: int
    goal: int

    def neighbor(self, v, d):
        r, c = divmod(v, self.cols)
        r += DR[d]
        c += DC[d]
        if 0 <= r < self.rows and 0 <= c < self.cols:
            u = r * self.cols + c
            if self.cells[u] != WALL:
                return u
        return -1

    def neighbors(self, v):
        for d in self.order:
            u = self.neighbor(v, d)
            if u != -1:
                yield u, d


@dataclass
class Result:
    path: str | None
    visited: int
    peak: int
    cost: int | None = None

    @property
    def length(self):
        return len(self.path) if self.path is not None else -1

    def output(self, name):
        if self.path is None:
            return f"{name} NO {self.visited}"
        return f"{name} {self.length} {self.visited} {self.path}"


class InputError(ValueError):
    def __init__(self, line, code):
        self.line = line
        self.code = code
        super().__init__(f"ERROR {line} {code}")


def parse_maze(text):
    # The specification says only newline separates rows. Other ASCII
    # whitespace is allowed within rows; empty lines still count.
    lines = text.split("\n")
    if lines[-1] == "":
        lines.pop()
    order = None
    cols = None
    rows = 0
    cells = []
    start = goal = -1
    for line_no, line in enumerate(lines, 1):
        tokens = line.translate(str.maketrans({"\t":" ","\r":" ","\v":" ","\f":" "})).split(" ")
        tokens = [t for t in tokens if t]
        if not tokens:
            continue
        if order is None:
            if len(tokens) != 2 or tokens[0] != "ORDER":
                raise InputError(line_no, "bad_header")
            order = tokens[1]
            if len(order) != 4 or set(order) != set("UDLR"):
                raise InputError(line_no, "bad_header")
            continue
        if cols is None:
            cols = len(tokens)
        elif len(tokens) != cols:
            raise InputError(line_no, "bad_row")
        if any(t not in {"2", "4", "9", "10"} for t in tokens):
            raise InputError(line_no, "bad_row")
        for t in tokens:
            v = int(t)
            if v == START:
                if start != -1:
                    raise InputError(line_no, "bad_markers")
                start = len(cells)
            elif v == EXIT:
                if goal != -1:
                    raise InputError(line_no, "bad_markers")
                goal = len(cells)
            cells.append(v)
        rows += 1
    if order is None:
        raise InputError(len(lines) + 1, "bad_header")
    if start == -1 or goal == -1:
        raise InputError(len(lines) + 1, "bad_markers")
    return Maze(rows, cols, cells, order, start, goal)


def load_maze(filename):
    # latin-1 preserves all raw bytes; unexpected binary tokens fail validation.
    return parse_maze(Path(filename).read_bytes().decode("latin-1"))


def write_maze(maze, filename):
    rows = [" ".join(map(str, maze.cells[r * maze.cols:(r + 1) * maze.cols]))
            for r in range(maze.rows)]
    Path(filename).write_text("ORDER " + maze.order + "\n" + "\n".join(rows) + "\n",
                              encoding="utf-8")


def dfs_recursive(maze):
    seen = bytearray(len(maze.cells))
    path = []
    visited = 0
    peak = 0

    def visit(v):
        nonlocal visited, peak
        seen[v] = 1
        visited += 1
        peak = max(peak, len(path) + 1)
        if v == maze.goal:
            return True
        for u, d in maze.neighbors(v):
            if not seen[u]:
                path.append(d)
                if visit(u):
                    return True
                path.pop()
        return False

    found = visit(maze.start)
    return Result("".join(path) if found else None, visited, peak)


def dfs(maze):
    # A frame stores the vertex and the index of the next neighbor to inspect.
    seen = bytearray(len(maze.cells))
    seen[maze.start] = 1
    stack = [[maze.start, 0]]
    path = []
    visited = peak = 1

    while stack:
        v, i = stack[-1]
        if v == maze.goal:
            return Result("".join(path), visited, peak)
        if i == 4:
            stack.pop()
            if path:
                path.pop()
            continue
        stack[-1][1] += 1
        d = maze.order[i]
        u = maze.neighbor(v, d)
        if u != -1 and not seen[u]:
            seen[u] = 1
            visited += 1
            stack.append([u, 0])
            path.append(d)
            if len(stack) > peak:
                peak = len(stack)
    return Result(None, visited, peak)


def restore(maze, parent, moves):
    v = maze.goal
    path = []
    while v != maze.start:
        path.append(moves[v])
        v = parent[v]
    return "".join(reversed(path))


def bfs(maze):
    n = len(maze.cells)
    parent = [-1] * n
    moves = [""] * n
    parent[maze.start] = maze.start
    queue = deque([maze.start])
    visited = 0
    peak = 1
    while queue:
        v = queue.popleft()
        visited += 1
        if v == maze.goal:
            return Result(restore(maze, parent, moves), visited, peak)
        for u, d in maze.neighbors(v):
            if parent[u] == -1:
                parent[u] = v
                moves[u] = d
                queue.append(u)
        if len(queue) > peak:
            peak = len(queue)
    return Result(None, visited, peak)


class MinHeap:
    """Binary min-heap. Pairs/triples are compared lexicographically."""
    def __init__(self):
        self.items = []

    def __bool__(self):
        return bool(self.items)

    def push(self, x):
        a = self.items
        a.append(x)
        i = len(a) - 1
        while i:
            p = (i - 1) // 2
            if a[p] <= x:
                break
            a[i] = a[p]
            i = p
        a[i] = x

    def pop(self):
        a = self.items
        root = a[0]
        x = a.pop()
        if a:
            i = 0
            while 2 * i + 1 < len(a):
                child = 2 * i + 1
                if child + 1 < len(a) and a[child + 1] < a[child]:
                    child += 1
                if a[child] >= x:
                    break
                a[i] = a[child]
                i = child
            a[i] = x
        return root

    def __len__(self):
        return len(self.items)


def weighted_search(maze, costs, astar=False):
    if len(costs) != len(maze.cells) or any(c < 1 for v, c in zip(maze.cells, costs) if v != WALL):
        raise ValueError("every passable cell must cost at least 1")
    n = len(costs)
    dist = [float("inf")] * n
    parent = [-1] * n
    moves = [""] * n
    processed = bytearray(n)
    gr, gc = divmod(maze.goal, maze.cols)

    def heuristic(v):
        if not astar:
            return 0
        r, c = divmod(v, maze.cols)
        return abs(r - gr) + abs(c - gc)

    dist[maze.start] = 0
    parent[maze.start] = maze.start
    heap = MinHeap()
    serial = 0
    heap.push((heuristic(maze.start), serial, 0, maze.start))
    visited = 0
    peak = 1

    while heap:
        _, _, g, v = heap.pop()
        if g != dist[v] or processed[v]:
            continue
        processed[v] = 1
        visited += 1
        if v == maze.goal:
            return Result(restore(maze, parent, moves), visited, peak, g)
        for u, d in maze.neighbors(v):
            new_g = g + costs[u]
            if new_g < dist[u]:
                dist[u] = new_g
                parent[u] = v
                moves[u] = d
                serial += 1
                heap.push((new_g + heuristic(u), serial, new_g, u))
        peak = max(peak, len(heap))
    return Result(None, visited, peak)


def path_vertices(maze, path):
    if path is None:
        return []
    v = maze.start
    vertices = [v]
    for d in path:
        v = maze.neighbor(v, d)
        if v == -1:
            raise ValueError("path crosses a wall or field boundary")
        vertices.append(v)
    if v != maze.goal:
        raise ValueError("path does not reach exit")
    return vertices


def path_cost(maze, result, costs):
    if result.path is None:
        return None
    return sum(costs[v] for v in path_vertices(maze, result.path)[1:])


def cost_grid(maze, seed=121389):
    from random import Random
    rng = Random(seed)
    return [rng.randint(1, 9) if x != WALL else 0 for x in maze.cells]


def draw(maze, results, filename):
    # Optional visualization; does not alter the text output.
    from PIL import Image, ImageDraw, ImageFont
    scale = max(1, min(30, 1100 // max(maze.cols, maze.rows)))
    gap, head, pad = 24, 55, 20
    cell_w, cell_h = maze.cols * scale, maze.rows * scale
    panel_w = max(cell_w, 280)
    image = Image.new("RGB", (2 * panel_w + gap + 2 * pad, cell_h + head + 2 * pad), "#ffffff")
    d = ImageDraw.Draw(image)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 17)
        small = ImageFont.truetype("DejaVuSans.ttf", 13)
    except OSError:
        font = small = ImageFont.load_default()
    for i, (name, result, color) in enumerate(results):
        base_x = pad + i * (panel_w + gap)
        x0 = base_x + (panel_w - cell_w) // 2
        y0 = pad + head
        d.text((base_x, pad), name, fill="#17283c", font=font)
        d.text((base_x, pad + 25), f"Moves: {result.length} | Visited: {result.visited}", fill="#34495e", font=small)
        for v, val in enumerate(maze.cells):
            r, c = divmod(v, maze.cols)
            x, y = x0 + c * scale, y0 + r * scale
            fill = "#243445" if val == WALL else "#f1f5f8"
            d.rectangle((x, y, x + scale - 1, y + scale - 1), fill=fill,
                        outline="#cad4de" if scale >= 8 and val != WALL else fill)
        points = [(x0 + (v % maze.cols) * scale + scale // 2,
                   y0 + (v // maze.cols) * scale + scale // 2)
                  for v in path_vertices(maze, result.path)]
        if len(points) > 1:
            d.line(points, fill=color, width=max(1, scale // 3), joint="curve")
        for v, char, fill in [(maze.start, "S", "#16875d"), (maze.goal, "F", "#d34b42")]:
            r, c = divmod(v, maze.cols)
            x, y = x0 + c * scale, y0 + r * scale
            d.rectangle((x, y, x + scale - 1, y + scale - 1), fill=fill)
            if scale >= 15:
                d.text((x+scale/2, y+scale/2), char, fill="white", font=small, anchor="mm")
    image.save(filename)


def main():
    parser = argparse.ArgumentParser(description="DFS and BFS maze search")
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--draw", metavar="PNG")
    parser.add_argument("--bench", action="store_true", help="print search times to stderr")
    parser.add_argument("--weighted", metavar="TXT", help="compare BFS, Dijkstra and A* on costs 1..9")
    parser.add_argument("--costs", metavar="TXT", help="optional grid of integer entering costs")
    args = parser.parse_args()
    try:
        maze = load_maze(args.input)
    except (OSError, InputError) as err:
        try:
            msg = str(err) if isinstance(err, InputError) else "ERROR 1 bad_header"
            Path(args.output).write_text(msg + "\n", encoding="utf-8")
        except OSError:
            return 1
        return 0
    try:
        t = perf_counter_ns()
        d = dfs(maze)
        td = perf_counter_ns() - t
        t = perf_counter_ns()
        b = bfs(maze)
        tb = perf_counter_ns() - t
        Path(args.output).write_text(d.output("DFS") + "\n" + b.output("BFS") + "\n", encoding="utf-8")
        if args.bench:
            print(f"DFS {td / 1e6:.6f} ms\nBFS {tb / 1e6:.6f} ms", file=sys.stderr)
        if args.draw:
            draw(maze, [("DFS", d, "#e07c21"), ("BFS", b, "#1976d2")], args.draw)
        if args.weighted:
            if args.costs:
                rows = [line.split() for line in Path(args.costs).read_text().splitlines()]
                if len(rows) != maze.rows or any(len(row) != maze.cols for row in rows):
                    raise ValueError("cost grid has wrong shape")
                costs = [int(x) for row in rows for x in row]
            else:
                costs = cost_grid(maze)
            dj = weighted_search(maze, costs)
            a = weighted_search(maze, costs, astar=True)
            out = []
            for name, result in [("BFS", b), ("Dijkstra", dj), ("A*", a)]:
                out.append(f"{result.output(name)} cost={path_cost(maze, result, costs)}")
            Path(args.weighted).write_text("\n".join(out) + "\n", encoding="utf-8")
    except (OSError, ValueError, ImportError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
