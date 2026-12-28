"""One look for all figures: a strategy always has the same colour."""

from pathlib import Path

import matplotlib.pyplot as plt

FIGURES = Path(__file__).resolve().parents[2] / "docs" / "figures"
INK, MUTED, GRID = "#191919", "#666666", "#e7e7e7"
COLOR = {
    "optimal": "#257de0", "AS": "#f47230", "fixed + limit": "#00b894", "fixed": "#6a4ce2",
    "stationary": "#f2a600", "aware": INK, "AS, no skew": "#ee7fac",
}


def style():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight",
        "figure.constrained_layout.use": True, "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#c2c2c2",
        "axes.labelcolor": MUTED, "axes.titlecolor": INK, "axes.titlesize": 11,
        "axes.titlelocation": "left", "axes.grid": True, "grid.color": GRID,
        "grid.linewidth": 0.7, "axes.axisbelow": True, "xtick.color": MUTED,
        "ytick.color": MUTED, "lines.linewidth": 2, "legend.frameon": False,
    })


def lines(ax, table, names=None):
    """Plot the columns of a table of scores with the colour of each strategy."""
    for name in names or table.columns:
        ax.plot(table.index, table[name], label=name, color=COLOR[name],
                ls="--" if name == "aware" else "-", marker="o", ms=3.5)


def plain_ticks(ax, ticks):
    """Ordinary numbers instead of powers on a logarithmic x axis."""
    ax.set_xticks(ticks, [f"{t:g}" for t in ticks])
    ax.minorticks_off()


def save(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / f"{name}.png")
