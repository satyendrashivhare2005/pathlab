"""
Benchmark BFS / Dijkstra / A* across map sizes and obstacle densities.

Usage: python -m examples.benchmark
"""
import time
from pathlab import Grid, PLANNERS


def run():
    sizes = [100, 250, 500, 1000]
    density = 0.25
    print(f"{'algo':<10}{'size':>8}{'expanded':>12}{'cost':>10}{'ms':>10}")
    print("-" * 50)
    for n in sizes:
        grid = Grid.from_random(n, n, density, seed=1)
        start, goal = (0, 0), (n - 1, n - 1)
        for name in ("bfs", "dijkstra", "astar"):
            # time over a couple of runs for stability
            best = None
            for _ in range(2):
                res = PLANNERS[name](grid, start, goal)
                best = res if best is None or res.elapsed_ms < best.elapsed_ms else best
            print(f"{name:<10}{n:>8}{best.nodes_expanded:>12}"
                  f"{best.path_cost:>10.1f}{best.elapsed_ms:>10.1f}")
        print()


if __name__ == "__main__":
    run()
