"""Render search frontier and final path; export PNG or animated GIF."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import animation
import numpy as np


def _base_image(grid):
    img = np.ones((grid.h, grid.w, 3))
    img[grid.cells == 1] = [0.12, 0.12, 0.15]   # obstacles dark
    return img


def render_static(grid, result, start, goal, path="result.png", title=""):
    img = _base_image(grid)
    for (r, c) in result.expanded_order:
        img[r, c] = [0.7, 0.85, 1.0]            # explored light blue
    for (r, c) in result.path:
        img[r, c] = [1.0, 0.45, 0.0]            # path orange
    img[start] = [0.0, 0.8, 0.2]
    img[goal] = [0.9, 0.0, 0.3]
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.imshow(img, interpolation="nearest")
    ax.set_title(title or f"expanded={result.nodes_expanded}  cost={result.path_cost:.1f}")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)
    return path


def render_gif(grid, result, start, goal, path="result.gif", stride=None, title=""):
    expanded = result.expanded_order
    stride = stride or max(1, len(expanded) // 60)
    frames = list(range(0, len(expanded), stride)) + [len(expanded)]

    fig, ax = plt.subplots(figsize=(6, 6))
    ax.axis("off")
    ax.set_title(title)
    im = ax.imshow(_base_image(grid), interpolation="nearest")

    def update(k):
        img = _base_image(grid)
        for (r, c) in expanded[:k]:
            img[r, c] = [0.7, 0.85, 1.0]
        if k >= len(expanded):
            for (r, c) in result.path:
                img[r, c] = [1.0, 0.45, 0.0]
        img[start] = [0.0, 0.8, 0.2]
        img[goal] = [0.9, 0.0, 0.3]
        im.set_data(img)
        return [im]

    anim = animation.FuncAnimation(fig, update, frames=frames, interval=60, blit=True)
    anim.save(path, writer=animation.PillowWriter(fps=15))
    plt.close(fig)
    return path
