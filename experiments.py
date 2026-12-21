#!/usr/bin/env python3
# Saidov D.E., IUK6-31. Lab 4, variant 15.
from __future__ import annotations

import json
import platform
import random
import sys
from pathlib import Path

from solution import (Maze, WALL, PASS, START, EXIT, dfs, dfs_recursive, bfs,
                      weighted_search, cost_grid, path_cost, path_vertices,
                      draw, load_maze, write_maze)

SEED, ROWS, COLS, ORDER, P = 121389, 25, 20, "DLRU", 0.05
ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def make_maze(rows, cols, seed, order=ORDER, p=P):
    """Own generator: randomized DFS spanning tree on odd cells, then open
    each eligible separating wall independently with probability p."""
    rng = random.Random(seed)
    cells = [WALL] * (rows * cols)
    s = cols + 1
    cells[s] = PASS
    stack = [s]
    while stack:
        v = stack[-1]
        r, c = divmod(v, cols)
        candidates = []
        for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            nr, nc = r + dr, c + dc
            if 1 <= nr < rows - 1 and 1 <= nc < cols - 1:
                u = nr * cols + nc
                if cells[u] == WALL:
                    candidates.append((u, (r + dr // 2) * cols + c + dc // 2))
        if not candidates:
            stack.pop()
            continue
        u, middle = rng.choice(candidates)
        cells[u] = cells[middle] = PASS
        stack.append(u)
    eligible = []
    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            v = r * cols + c
            if cells[v] != WALL:
                continue
            if ((r % 2 == 1 and c % 2 == 0 and
                 cells[v-1] == PASS and cells[v+1] == PASS) or
                (r % 2 == 0 and c % 2 == 1 and
                 cells[v-cols] == PASS and cells[v+cols] == PASS)):
                eligible.append(v)
    for v in eligible:
        if rng.random() < p:
            cells[v] = PASS
    goal = max(i for i, x in enumerate(cells) if x == PASS and
               (i // cols) % 2 and (i % cols) % 2)
    cells[s], cells[goal] = START, EXIT
    return Maze(rows, cols, cells, order, s, goal)


def open_room(rows, cols, unreachable=False):
    a = [PASS] * (rows * cols)
    s, g = 0, len(a) - 1
    if unreachable:
        a[g-1] = a[g-cols] = WALL
    a[s], a[g] = START, EXIT
    return Maze(rows, cols, a, ORDER, s, g)


def snake(rows, cols):
    a = [WALL] * (rows * cols)
    path = []
    for r in range(0, rows, 2):
        seq = range(cols) if (r // 2) % 2 == 0 else range(cols-1, -1, -1)
        for c in seq:
            path.append(r*cols+c)
        if r + 2 < rows:
            path.append((r+1)*cols + (cols-1 if (r//2)%2 == 0 else 0))
    for v in path:
        a[v] = PASS
    a[path[0]], a[path[-1]] = START, EXIT
    return Maze(rows, cols, a, ORDER, path[0], path[-1])


def reference(maze, costs):
    # Independent Bellman-Ford relaxation; no production search functions.
    n = len(maze.cells)
    edges = []
    for v in range(n):
        if maze.cells[v] == WALL:
            continue
        r, c = divmod(v, maze.cols)
        for dr, dc in ((1,0),(-1,0),(0,1),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < maze.rows and 0 <= nc < maze.cols:
                u = nr*maze.cols+nc
                if maze.cells[u] != WALL:
                    edges.append((v,u,costs[u]))
    dist = [float('inf')]*n
    dist[maze.start] = 0
    for _ in range(n-1):
        changed = False
        for v,u,w in edges:
            if dist[v]+w < dist[u]:
                dist[u] = dist[v]+w
                changed = True
        if not changed:
            break
    return None if dist[maze.goal] == float('inf') else dist[maze.goal]


def check(name, condition):
    print(f"{name}: {'PASS' if condition else 'FAIL'}")
    checks.append(bool(condition))


checks = []


def summarize(maze):
    d, b = dfs(maze), bfs(maze)
    costs = cost_grid(maze, SEED)
    dj, a = weighted_search(maze, costs), weighted_search(maze, costs, True)
    expected = reference(maze, costs)
    shortest = reference(maze, [1]*len(maze.cells))
    print(f"\nMaze: {maze.rows}x{maze.cols}, order={maze.order}, seed={SEED}")
    print(f"Reference cost: {expected}; reference length: {shortest}")
    print(f"{'Algorithm':<12}{'Length':>10}{'Visited':>12}{'Cost':>10}")
    results = {}
    for name,res in (("DFS",d),("BFS",b),("Dijkstra",dj),("A*",a)):
        valid = True
        try:
            actual = path_cost(maze,res,costs)
        except (ValueError, KeyError, IndexError):
            actual = None
            valid = False
        valid = valid and ((res.path is None) == (expected is None))
        if name == 'BFS':
            valid = valid and res.length == (-1 if shortest is None else shortest)
        if name in ('Dijkstra','A*'):
            valid = valid and actual == expected and res.cost == expected
        print(f"{name:<12}{res.length:>10}{res.visited:>12}{str(actual):>10}")
        check(name, valid)
        results[name] = dict(path=res.path,length=res.length,visited=res.visited,peak=res.peak,cost=actual)
    try:
        recursive = dfs_recursive(maze)
    except RecursionError:
        print('Recursive DFS comparison: SKIP (RecursionError)')
    else:
        check('Recursive DFS == iterative DFS', recursive == d)
    return results


def run(official_personal=None):
    RESULTS.mkdir(exist_ok=True)
    personal_name = ROOT / "personal_demo.in"
    if official_personal:
        maze = load_maze(official_personal)
    else:
        maze = make_maze(ROWS,COLS,SEED)
        write_maze(maze, personal_name)
    d,b = dfs(maze),bfs(maze)
    (RESULTS / ("personal.out" if official_personal else "personal_demo.out")).write_text(d.output("DFS")+"\n"+b.output("BFS")+"\n", encoding="utf-8")
    draw(maze,[("DFS",d,"#e07c21"),("BFS",b,"#1976d2")],RESULTS/"personal_paths.png")
    personal = summarize(maze)
    (RESULTS / "personal_weighted.txt").write_text("\n".join(
        f"{name}: длина {r['length']}, просмотрено {r['visited']}, стоимость {r['cost']}, путь {r['path']}"
        for name,r in personal.items())+"\n", encoding="utf-8")
    costs = cost_grid(maze,SEED)
    (RESULTS / "costs.txt").write_text("\n".join(" ".join(map(str,costs[r*maze.cols:(r+1)*maze.cols]))
        for r in range(maze.rows))+"\n", encoding="utf-8")

    weighted = [{"name":"Personal", "results":personal}]
    for title,m in [("Комната 30×30",open_room(30,30)), ("Недостижимый выход",open_room(10,10,True)),
                    ("Лабиринт 31×31",make_maze(31,31,SEED+1))]:
        weighted.append({"name":title,"results":summarize(m)})
    memory = []
    for size in (16,32,64,128,256):
        s,room = snake(size,size),open_room(size,size)
        sd,sb,rd,rb = dfs(s),bfs(s),dfs(room),bfs(room)
        memory.append({"size":size,"snake_v":sum(x!=WALL for x in s.cells),"snake_dfs":sd.peak,
                       "snake_bfs":sb.peak,"room_v":size*size,"room_dfs":rd.peak,"room_bfs":rb.peak})
    # Recursion threshold: default limit, one-dimensional corridor, binary search.
    lo,hi = 2,sys.getrecursionlimit()+5
    def corridor(n):
        cells = [PASS]*n
        cells[0],cells[-1]=START,EXIT
        return Maze(1,n,cells,ORDER,0,n-1)
    while lo+1<hi:
        mid=(lo+hi)//2
        try:
            dfs_recursive(corridor(mid))
        except RecursionError:
            hi=mid
        else:
            lo=mid
    large=dfs(corridor(262144))
    data={"official_personal":bool(official_personal),
          "personal":{"rows":maze.rows,"cols":maze.cols,"order":maze.order,
                      "vertices":sum(v!=WALL for v in maze.cells),"results":personal},
          "weighted":weighted,"memory":memory,"recursion_limit":sys.getrecursionlimit(),
          "recursion_max":lo,"recursion_first_fail":hi,"iterative_demo":large.peak,
          "python":platform.python_version(),"system":platform.platform()}
    (RESULTS/"experiment.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    print("\n=== ADVANCED LEVEL: Saidov D.E., IUK6-31, variant 15 ===")
    print("Personal input:", "official" if official_personal else "generated demo (not official)")
    print("\n1. Explicit DFS stack")
    try:
        dfs_recursive(corridor(hi))
    except RecursionError:
        failed = True
    else:
        failed = False
    check("Recursive DFS threshold", failed and dfs_recursive(corridor(lo)).length == lo-1)
    check("Iterative corridor path", large.path == "R" * (262144-1))
    print(f"Python recursion limit: {data['recursion_limit']}")
    print(f"Recursive DFS: largest successful corridor = {lo} cells")
    print(f"Recursive DFS: first failure = {hi} cells")
    print(f"Iterative DFS: corridor = 262144 cells, peak stack = {large.peak}")
    print("\n3. Peak stack and queue sizes")
    print(f"{'Size':>8}{'Snake DFS':>12}{'Snake BFS':>12}{'Room DFS':>12}{'Room BFS':>12}")
    for r in memory:
        print(f"{r['size']:>8}{r['snake_dfs']:>12}{r['snake_bfs']:>12}{r['room_dfs']:>12}{r['room_bfs']:>12}")
    print("\nSaved: results/experiment.json, results/personal_weighted.txt, results/personal_paths.png")
    print(f"Checks: {sum(checks)}/{len(checks)} PASS")
    return all(checks)


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--personal")
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--rows", type=int, default=ROWS)
    parser.add_argument("--cols", type=int, default=COLS)
    opts=parser.parse_args()
    if not (5 <= opts.rows <= 60 and 5 <= opts.cols <= 60):
        parser.error("rows and cols must be 5..60")
    SEED, ROWS, COLS = opts.seed, opts.rows, opts.cols
    sys.exit(0 if run(opts.personal) else 1)
