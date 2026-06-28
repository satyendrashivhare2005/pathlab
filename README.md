# PathLab — Grid Path-Planning Toolkit

A from-scratch implementation and benchmark harness for classical grid path
planners (BFS, Dijkstra, A\*) on 2D occupancy grids. Built around a
hand-written **indexed binary heap with decrease-key** — the data structure that
makes A\*/Dijkstra correct and fast without `heapq`'s stale-entry problem.

> **Status: ongoing self-project.** Core planners, heap, tests, benchmarks, and
> visualization are complete. Sampling-based planners (RRT\*) and D\* Lite
> re-planning are in progress (see Roadmap).

![A\* search frontier](examples/astar_demo.gif)

## Why this exists

Most A\* tutorials lean on `heapq`, which has no `decrease-key`, so they either
leak duplicate nodes or pay extra bookkeeping. PathLab implements an indexed heap
that supports `decrease_key` in O(log n), then builds BFS / Dijkstra / A\* on a
shared occupancy-grid graph so the three can be benchmarked head-to-head.

## Results

Random maps, 25% obstacle density, 8-connected, start→goal across the diagonal.
A\* finds the **same optimal cost** as Dijkstra while expanding far fewer nodes:

| Map        | Algorithm | Nodes expanded | Path cost | Time (ms) |
|------------|-----------|---------------:|----------:|----------:|
| 500×500    | Dijkstra  | 187,332        | 735.0     | 1340.5    |
| 500×500    | A\*       | 25,924         | 735.0     | 242.8     |
| 1000×1000  | Dijkstra  | 750,316        | 1464.3    | 6703.9    |
| 1000×1000  | A\*       | 85,265         | 1464.3    | 954.9     |

On the 1000×1000 map, **A\* expands 8.8× fewer nodes and runs ~7× faster** than
Dijkstra for an identical-cost path. Reproduce with `python -m examples.benchmark`.

## Data structures & algorithms

- **Indexed binary min-heap** with `decrease_key` (`pathlab/heap.py`)
- **Occupancy grid** with 4/8-connectivity and bit-level PGM loading (`pathlab/grid.py`)
- **BFS, Dijkstra, A\*** with Manhattan / Euclidean / octile heuristics (`pathlab/planners.py`)
- Hash-map closed set and parent-pointer reconstruction

## Quick start

```bash
pip install -r requirements.txt

# run an A* search on a random map, save an animated GIF
python -m pathlab.cli --size 80 --density 0.28 --algo astar --gif demo.gif

# regenerate the comparison figures and demo GIF
python -m examples.demo

# benchmark all three planners across map sizes
python -m examples.benchmark

# tests
python -m pytest        # or: python tests/test_core.py
```

## Architecture

```
            +-------------+
  map ----> |    Grid     |  occupancy grid, neighbor expansion
            +------+------+
                   |
                   v
        +----------+-----------+
        |  planners (bfs/      |   shared graph-search loop
        |  dijkstra/astar)     |
        +----+-----------+-----+
             |           |
             v           v
      +------+----+  +---+-------+
      | IndexedHeap|  |   viz     |  PNG + animated GIF
      | (open set) |  +-----------+
      +-----------+
```

## Roadmap (in progress)

- [ ] RRT / RRT\* sampling planner with a k-d tree for nearest-neighbour
- [ ] D\* Lite incremental re-planning on map changes
- [ ] Path smoothing (shortcut algorithm)
- [ ] ROS 2 node wrapper to drive a simulated swerve-drive robot

## Design note

A\* and Dijkstra share one best-first loop; Dijkstra is just A\* with a zero
heuristic. The interesting correctness property — A\* never expanding more nodes
than Dijkstra given an admissible heuristic — is asserted directly in the test
suite (`test_astar_expands_no_more_than_dijkstra`), so the benchmark claim is
checked, not just measured.
