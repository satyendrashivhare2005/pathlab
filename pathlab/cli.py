"""
Command-line interface.

  python -m pathlab.cli --size 80 --density 0.28 --algo astar --gif out.gif
"""
import argparse
from .grid import Grid
from .planners import PLANNERS
from .viz import render_static, render_gif


def main():
    p = argparse.ArgumentParser(description="PathLab grid path planner")
    p.add_argument("--size", type=int, default=80)
    p.add_argument("--density", type=float, default=0.28)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--algo", choices=list(PLANNERS), default="astar")
    p.add_argument("--pgm", type=str, default=None, help="load map from PGM instead of random")
    p.add_argument("--png", type=str, default=None)
    p.add_argument("--gif", type=str, default=None)
    args = p.parse_args()

    if args.pgm:
        grid = Grid.from_pgm(args.pgm)
    else:
        grid = Grid.from_random(args.size, args.size, args.density, args.seed)
    start, goal = (0, 0), (grid.h - 1, grid.w - 1)

    res = PLANNERS[args.algo](grid, start, goal)
    status = "FOUND" if res.found else "NO PATH"
    print(f"{args.algo}: {status}  expanded={res.nodes_expanded}  "
          f"cost={res.path_cost:.1f}  time={res.elapsed_ms:.1f}ms")

    if args.png:
        render_static(grid, res, start, goal, args.png)
        print("wrote", args.png)
    if args.gif:
        render_gif(grid, res, start, goal, args.gif)
        print("wrote", args.gif)


if __name__ == "__main__":
    main()
