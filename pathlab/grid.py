"""2D occupancy grid: 0 = free, 1 = occupied."""

import numpy as np


class Grid:
    def __init__(self, cells):
        self.cells = np.asarray(cells, dtype=np.uint8)
        self.h, self.w = self.cells.shape

    @classmethod
    def from_random(cls, h, w, obstacle_density=0.25, seed=0):
        rng = np.random.default_rng(seed)
        cells = (rng.random((h, w)) < obstacle_density).astype(np.uint8)
        cells[0, 0] = 0
        cells[h - 1, w - 1] = 0
        return cls(cells)

    @classmethod
    def from_pgm(cls, path, occ_threshold=128):
        with open(path, "rb") as f:
            assert f.readline().strip() == b"P5", "only binary PGM (P5) supported"
            line = f.readline()
            while line.startswith(b"#"):
                line = f.readline()
            w, h = map(int, line.split())
            int(f.readline())  # maxval
            data = np.frombuffer(f.read(w * h), dtype=np.uint8).reshape(h, w)
        return cls((data < occ_threshold).astype(np.uint8))

    def in_bounds(self, r, c):
        return 0 <= r < self.h and 0 <= c < self.w

    def is_free(self, r, c):
        return self.cells[r, c] == 0

    def neighbors(self, r, c, connectivity=8):
        if connectivity == 4:
            steps = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0)]
        else:
            d = 2 ** 0.5
            steps = [
                (-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0),
                (-1, -1, d), (-1, 1, d), (1, -1, d), (1, 1, d),
            ]
        for dr, dc, cost in steps:
            nr, nc = r + dr, c + dc
            if self.in_bounds(nr, nc) and self.is_free(nr, nc):
                yield (nr, nc), cost
