#!/usr/bin/env python3
# Saidov D.E., IUK6-31. Lab 4, variant 15.
"""Pure algorithm timing: all loads, reporting, plots and inspection are outside timer."""
import argparse
import csv
import json
import platform
from pathlib import Path
from statistics import median
from time import perf_counter_ns

from solution import dfs, bfs, load_maze, Maze, PASS, WALL, START, EXIT

ROOT = Path(__file__).resolve().parent
REPEATS = 7

def measure(algorithm, maze):
    algorithm(maze)  # warm-up, not measured
    times = []
    for _ in range(REPEATS):
        start = perf_counter_ns()
        result = algorithm(maze)
        end = perf_counter_ns()
        times.append((end - start) / 1_000_000)
        del result  # release outside timer
    result = algorithm(maze)  # metrics outside timer
    return dict(median=median(times), min=min(times), max=max(times),
                samples=times, visited=result.visited, peak=result.peak)

def inputs(directory, control):
    if control:
        for k in range(6, 19):
            rows, cols = 2**((k+1)//2), 2**(k//2)
            cells = [PASS]*(rows*cols)
            goal = len(cells)-1
            cells[0], cells[goal] = START, EXIT
            cells[goal-1] = cells[goal-cols] = WALL
            yield f'{rows}x{cols}', Maze(rows, cols, cells, "DLRU", 0, goal)
    else:
        files = sorted(directory.glob("maze_*.txt"))
        if not files:
            raise SystemExit(f"No maze_*.txt in {directory}")
        for filename in files:
            yield filename.name, load_maze(filename)

def plot(rows, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family":"DejaVu Sans", "font.size":11})
    n = [r["n"] for r in rows]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.1), constrained_layout=True)
    for name, color, mark, line in (("DFS","#222222","o","-"),("BFS","#666666","s","--")):
        y = [r[name]["median"] for r in rows]
        axes[0].errorbar(n, y, yerr=[[v-r[name]["min"] for v,r in zip(y,rows)],
                                    [r[name]["max"]-v for v,r in zip(y,rows)]],
                         color=color, marker=mark, linestyle=line, capsize=3, label=name)
        axes[1].plot(n, [t*1e6/k for t,k in zip(y,n)], color=color,
                     marker=mark, linestyle=line, label=name)
    axes[0].set(xscale="log", yscale="log", xlabel="Число клеток N",
                ylabel="Время, мс", title="Медиана и диапазон")
    axes[1].set(xscale="log", xlabel="Число клеток N",
                ylabel="t(N)/N, нс/клетку", title="Нормировка")
    for ax in axes:
        ax.grid(alpha=.25)
        ax.legend()
    fig.savefig(output/"benchmark.png", dpi=200)
    plt.close(fig)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=ROOT/"bench")
    parser.add_argument("--control", action="store_true", help="full reachable area")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--no-plot", action="store_true")
    args = parser.parse_args()
    output = args.output or ROOT/"results"/("control" if args.control else "benchmark")
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    print("N       DFS median/min/max (ms)           BFS median/min/max (ms)", flush=True)
    for name,m in inputs(args.input, args.control):
        row = dict(name=name, rows=m.rows, cols=m.cols, n=len(m.cells))
        for alg,fn in (("DFS",dfs),("BFS",bfs)):
            row[alg] = measure(fn, m)
        rows.append(row)
        print(f'{row["n"]:7d}  ' + "  ".join(
            "/".join(f'{row[a][k]:10.3f}' for k in ("median","min","max"))
            for a in ("DFS","BFS")), flush=True)
    with (output/"benchmark.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        w=csv.writer(fp, delimiter=";")
        w.writerow(["rows","cols","N"]+[f"{a}_{k}" for a in ("DFS","BFS")
                   for k in ("median_ms","min_ms","max_ms","ns_per_cell","visited","peak")])
        for r in rows:
            w.writerow([r["rows"],r["cols"],r["n"]]+[v for a in ("DFS","BFS")
                  for v in (r[a]["median"],r[a]["min"],r[a]["max"],
                            r[a]["median"]*1e6/r["n"],r[a]["visited"],r[a]["peak"])])
    (output/"benchmark.json").write_text(json.dumps(dict(
        python=platform.python_version(),system=platform.platform(),
        repeats=REPEATS,warmup=1,control=args.control,bench=rows),ensure_ascii=False,indent=2),
        encoding="utf-8")
    if not args.no_plot:
        plot(rows,output)
    print("Saved:", output)

if __name__=="__main__":
    main()
