"""Run with: python -m pytest  (or python tests/test_core.py)"""
import math
import random
from pathlab import Grid, bfs, dijkstra, astar
from pathlab.heap import IndexedHeap


def test_heap_orders_and_decrease_key():
    h = IndexedHeap()
    for i, p in [("a", 5), ("b", 3), ("c", 9), ("d", 7)]:
        h.push(i, p)
    h.decrease_key("c", 1)            # c should now come out first
    n = len(h)
    out = [h.pop()[0] for _ in range(n)]
    assert out[0] == "c"
    assert out == sorted(out, key={"c": 1, "b": 3, "a": 5, "d": 7}.get)


def test_heap_matches_sorted_random():
    h = IndexedHeap()
    vals = random.sample(range(1000), 200)
    for v in vals:
        h.push(f"n{v}", v)
    n = len(h)
    popped = [h.pop()[1] for _ in range(n)]
    assert popped == sorted(vals)


def test_astar_matches_dijkstra_cost():
    grid = Grid.from_random(40, 40, 0.25, seed=3)
    s, g = (0, 0), (39, 39)
    d = dijkstra(grid, s, g)
    a = astar(grid, s, g)
    assert d.found and a.found
    assert math.isclose(d.path_cost, a.path_cost, rel_tol=1e-9)


def test_astar_expands_no_more_than_dijkstra():
    grid = Grid.from_random(60, 60, 0.2, seed=7)
    s, g = (0, 0), (59, 59)
    assert astar(grid, s, g).nodes_expanded <= dijkstra(grid, s, g).nodes_expanded


def test_bfs_finds_path_when_one_exists():
    grid = Grid([[0, 0, 0], [1, 1, 0], [0, 0, 0]])
    r = bfs(grid, (0, 0), (2, 0), connectivity=4)
    assert r.found and r.path[0] == (0, 0) and r.path[-1] == (2, 0)


def test_no_path_returns_empty():
    grid = Grid([[0, 1, 0], [0, 1, 0], [0, 1, 0]])
    assert not astar(grid, (0, 0), (0, 2), connectivity=4).found


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("all tests passed")
