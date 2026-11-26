"""Matplotlib helpers: route map, DP heat-map, console 'screenshots'."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COLORS = ["#d62728", "#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd", "#8c564b", "#e377c2", "#17becf"]


def plot_routes(graph, trips, path, title="Delivery routes"):
    fig, ax = plt.subplots(figsize=(9, 7))
    for u, v, w in graph.edges():
        (x1, y1), (x2, y2) = graph.coords[u], graph.coords[v]
        ax.plot([x1, x2], [y1, y2], color="#cccccc", lw=0.8, zorder=1)
    xs, ys = zip(*graph.coords)
    ax.scatter(xs, ys, s=18, color="#777777", zorder=2)
    for idx, t in enumerate(trips):
        c = COLORS[idx % len(COLORS)]
        pts = [graph.coords[n] for n in t.full_path]
        ax.plot(*zip(*pts), color=c, lw=2.2, alpha=0.85, zorder=3,
                label=f"Trip {t.number} ({t.distance:.1f} km)")
        for k, s in enumerate(t.stops[1:], start=1):
            x, y = graph.coords[s]
            ax.scatter([x], [y], s=60, color=c, zorder=4, edgecolor="white")
            ax.annotate(str(k), (x, y), fontsize=7, color="white", ha="center", va="center", zorder=5)
    dx, dy = graph.coords[trips[0].stops[0]]
    ax.scatter([dx], [dy], marker="*", s=380, color="gold", edgecolor="black", zorder=6, label="Depot")
    if graph.n <= 15:
        for i, (x, y) in enumerate(graph.coords):
            ax.annotate(graph.names[i], (x, y), fontsize=7, xytext=(4, 5), textcoords="offset points")
    ax.set_title(title); ax.set_xlabel("x (km)"); ax.set_ylabel("y (km)")
    ax.legend(loc="best", fontsize=8); ax.set_aspect("equal", adjustable="datalim")
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def plot_dp_heatmap(table, path, title="DP table"):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    im = ax.imshow(table, aspect="auto", cmap="viridis", origin="lower")
    ax.set_xlabel("Capacity w (kg)"); ax.set_ylabel("Items considered i")
    ax.set_title(title); fig.colorbar(im, label="Best value")
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


def text_to_image(text, path, title="Console output"):
    """Render console text as a terminal-style PNG (used as output evidence)."""
    lines = text.rstrip("\n").split("\n")
    h = max(1.6, 0.158 * len(lines) + 0.75)
    fig = plt.figure(figsize=(11, h), facecolor="#1e1e1e")
    fig.text(0.01, 1 - 0.25 / h, f"$ {title}", color="#7ee787", family="monospace", fontsize=8, va="top")
    fig.text(0.01, 1 - 0.55 / h, "\n".join(lines), color="#d4d4d4", family="monospace",
             fontsize=7.5, va="top", linespacing=1.35)
    fig.savefig(path, dpi=140, facecolor=fig.get_facecolor()); plt.close(fig)
