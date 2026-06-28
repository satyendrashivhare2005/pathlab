"""
Generate demo visuals. Usage: python -m examples.demo
Produces examples/astar_demo.gif and a 3-up comparison PNG.
"""
import os
from pathlab import Grid, bfs, dijkstra, astar
from pathlab.viz import render_static, render_gif

OUT = os.path.dirname(__file__)


def main():
    grid = Grid.from_random(80, 80, 0.28, seed=42)
    start, goal = (0, 0), (79, 79)

    a = astar(grid, start, goal)
    render_gif(grid, a, start, goal, os.path.join(OUT, "astar_demo.gif"),
               title="A* search frontier")
    print("wrote astar_demo.gif")

    for name, fn in [("bfs", bfs), ("dijkstra", dijkstra), ("astar", astar)]:
        res = fn(grid, start, goal)
        render_static(grid, res, start, goal,
                      os.path.join(OUT, f"{name}.png"),
                      title=f"{name.upper()}  expanded={res.nodes_expanded}  cost={res.path_cost:.1f}")
        print(f"wrote {name}.png  (expanded {res.nodes_expanded})")


if __name__ == "__main__":
    main()
