#!/usr/bin/env python3
# Saidov D.E., IUK6-31. Lab 4, variant 15.
import itertools
import random
import subprocess
import sys
import tempfile
from pathlib import Path
from solution import *
from experiments import make_maze, open_room, snake

EXAMPLE = """ORDER RDLU
4 4 4 4 4 4 4
4 10 2 2 2 2 4
4 2 4 4 4 2 4
4 2 2 2 4 2 4
4 4 4 2 2 9 4
4 4 4 4 4 4 4
"""
m = parse_maze(EXAMPLE)
assert dfs(m).output("DFS") == "DFS 7 8 RRRRDDD"
assert bfs(m).output("BFS") == "BFS 7 14 RRRRDDD"
print("PASS: exact example from PDF")
for p in itertools.permutations("UDLR"):
    m.order = "".join(p)
    assert dfs(m) == dfs_recursive(m)
    assert bfs(m).length == 7
print("PASS: all 24 neighbor orders")
room = parse_maze("ORDER DLRU\n10 2 2\n2 2 2\n2 2 9\n")
assert bfs(room).length == 4 and dfs(room) == dfs_recursive(room)
assert bfs(parse_maze("ORDER DLRU\n10 4 9")).path is None
assert dfs(parse_maze("ORDER DLRU\n10 4 9")).path is None
print("PASS: open boundary, room, unreachable exit")
invalid = ["", "RDLU\n10 9", "ORDER RDDR\n10 9", "ORDER RDLU\n10 2\n9",
           "ORDER DLRU\n10 10 9", "ORDER DLRU\n10 2", "ORDER DLRU\n5 9 10",
           "ORDER DLRU\n10 9 9", "ORDER DLRU\n10\n\n2"]
for s in invalid:
    try:
        parse_maze(s)
    except ValueError:
        pass
    else:
        raise AssertionError(f"invalid input accepted: {s!r}")
with tempfile.TemporaryDirectory() as folder:
    directory = Path(folder)
    inp, out = directory/"binary.in", directory/"output.txt"
    inp.write_bytes(b"\xff\xfe\x00\x80")
    cmd = [sys.executable,str(Path(__file__).with_name("solution.py")),str(inp),str(out)]
    assert subprocess.run(cmd, check=False).returncode == 0
    assert out.read_text() == "ERROR 1 bad_header\n"
    inp.write_text(EXAMPLE)
    subprocess.run(cmd+["--draw",str(directory/"paths.png"),"--bench"],check=True,capture_output=True)
    assert out.read_text()=="DFS 7 8 RRRRDDD\nBFS 7 14 RRRRDDD\n"
    assert (directory/"paths.png").is_file()
print("PASS: 9 invalid formats, binary input, CLI output isolation")
for i in range(25):
    m = make_maze(13,15,121389+i)
    d,b=dfs(m),bfs(m)
    assert d==dfs_recursive(m)
    path_vertices(m,d.path)
    path_vertices(m,b.path)
    assert b.length<=d.length
    costs = cost_grid(m,i)
    dj,a=weighted_search(m,costs),weighted_search(m,costs,True)
    assert dj.cost==a.cost
    assert dj.cost==path_cost(m,dj,costs)==path_cost(m,a,costs)
    assert dj.cost<=path_cost(m,b,costs)
    uniform=[1]*len(m.cells)
    assert weighted_search(m,uniform).path==b.path
print("PASS: 25 generated mazes; paths valid; weighted optimum; BFS=Dijkstra at unit costs")
rng=random.Random(15)
h=MinHeap()
values=[(rng.randrange(100),i) for i in range(1000)]
for v in values:
    h.push(v)
assert [h.pop() for _ in values]==sorted(values)
print("PASS: custom min-heap sort invariant")
large = open_room(512,512,True)
assert dfs(large).visited==262141
assert bfs(large).visited==262141
assert dfs(large).path is None and bfs(large).path is None
assert dfs(snake(256,256)).peak==32895
print("PASS: large 512x512 maze, deep DFS snake")
print("ALL LOCAL TESTS PASSED (official checker not supplied)")
