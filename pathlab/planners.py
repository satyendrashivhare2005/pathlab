"""
Graph-search path planners on an occupancy grid.

Each planner returns a SearchResult carrying the path, the order in which
nodes were expanded (for visualization), and stats for benchmarking.
"""

from collections import deque
from dataclasses import dataclass, field
import math
import time

from .heap import IndexedHeap


@dataclass
class SearchResult:
    path: list = field(default_factory=list)        # [(r, c), ...] start->goal, [] if none
    expanded_order: list = field(default_factory=list)  # nodes popped, in order
    nodes_expanded: int = 0
    path_cost: float = 0.0
    elapsed_ms: float = 0.0

    @property
    def found(self):
        return len(self.path) > 0


def _reconstruct(came_from, goal):
    path = [goal]
    while path[-1] in came_from:
        path.append(came_from[path[-1]])
    path.reverse()
    return path


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def octile(a, b):
    dr, dc = abs(a[0] - b[0]), abs(a[1] - b[1])
    return (dr + dc) + (math.sqrt(2) - 2) * min(dr, dc)


HEURISTICS = {"manhattan": manhattan, "euclidean": euclidean, "octile": octile}


def bfs(grid, start, goal, connectivity=8):
    t0 = time.perf_counter()
    frontier = deque([start])
    came_from = {}
    seen = {start}
    expanded = []
    while frontier:
        cur = frontier.popleft()
        expanded.append(cur)
        if cur == goal:
            break
        for nxt, _ in grid.neighbors(*cur, connectivity):
            if nxt not in seen:
                seen.add(nxt)
                came_from[nxt] = cur
                frontier.append(nxt)
    return _finish(grid, start, goal, came_from, expanded, t0, weighted=False)


def dijkstra(grid, start, goal, connectivity=8):
    return _best_first(grid, start, goal, connectivity, h=lambda a, b: 0.0)


def astar(grid, start, goal, connectivity=8, heuristic="octile"):
    return _best_first(grid, start, goal, connectivity, h=HEURISTICS[heuristic])


def _best_first(grid, start, goal, connectivity, h):
    t0 = time.perf_counter()
    g = {start: 0.0}
    came_from = {}
    open_heap = IndexedHeap()
    open_heap.push(start, h(start, goal))
    closed = set()
    expanded = []
    while open_heap:
        cur, _ = open_heap.pop()
        if cur in closed:
            continue
        closed.add(cur)
        expanded.append(cur)
        if cur == goal:
            break
        for nxt, step in grid.neighbors(*cur, connectivity):
            if nxt in closed:
                continue
            tentative = g[cur] + step
            if tentative < g.get(nxt, math.inf):
                g[nxt] = tentative
                came_from[nxt] = cur
                open_heap.push(nxt, tentative + h(nxt, goal))
    res = _finish(grid, start, goal, came_from, expanded, t0, weighted=True)
    if res.found:
        res.path_cost = g.get(goal, 0.0)
    return res


def _finish(grid, start, goal, came_from, expanded, t0, weighted):
    res = SearchResult(expanded_order=expanded, nodes_expanded=len(expanded))
    if goal in came_from or start == goal:
        path = _reconstruct(came_from, goal)
        res.path = path
        if not weighted:
            cost = 0.0
            for a, b in zip(path, path[1:]):
                cost += math.hypot(a[0] - b[0], a[1] - b[1])
            res.path_cost = cost
    res.elapsed_ms = (time.perf_counter() - t0) * 1000
    return res


PLANNERS = {"bfs": bfs, "dijkstra": dijkstra, "astar": astar}
