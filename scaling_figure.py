"""Run time per routine before and after each pull request, read from the timing reports in scaling/*/*.out (slowest process)."""
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

plt.rcParams.update({"font.family": "Liberation Sans", "mathtext.fontset": "custom", "mathtext.it": "Liberation Sans:italic", "mathtext.rm": "Liberation Sans", "font.size": 9})
PANELS = [("Si110H90_1nodes_16x8", "(a) Si$_{110}$H$_{90}$, 1 node", 100), ("Si110H90_4nodes_16x8", "(b) Si$_{110}$H$_{90}$, 4 nodes", 50),
          ("Si244H144_1nodes_16x8", "(c) Si$_{244}$H$_{144}$, 1 node", 500), ("Si244H144_4nodes_16x8", "(d) Si$_{244}$H$_{144}$, 4 nodes", 200)]


def seconds(case, version, routine):
    """Inclusive time of a routine, slowest process; 0 if the routine is not called"""
    text = open(f"scaling/{case}/{version}.out", errors="replace").read()
    line = re.search(rf"^ {routine} +\d+ .* ([\d.]+)$", text, re.M)
    return float(line.group(1)) if line else 0.0


def draw(file, before, after, rows, height):
    fig, axes = plt.subplots(2, 2, figsize=(7.2, height), sharey=True)
    for ax, (case, title, tick) in zip(axes.flat, PANELS):
        top = 1.25 * seconds(case, before, "CP2K")
        for i, (name, routine) in enumerate(rows):
            for version, dy, color, label in ((before, -0.2, "0.6", "Before"), (after, 0.2, "tab:blue", "After")):
                t = seconds(case, version, routine)
                print(file, case, name, label, t)
                ax.barh(i + dy, t, 0.38, color=color, label=label if i == 0 else None)
                ax.text(t + 0.015 * top, i + dy, f"{t:.0f}", va="center", fontsize=8, bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
        ax.set_yticks(range(len(rows)), [name for name, _ in rows])
        ax.set_ylim(len(rows) - 0.5, -0.6)
        ax.set(xlim=(0, top), xlabel="Run time (s)")
        ax.set_title(title, loc="left", fontsize=9, fontweight="bold")
        ax.xaxis.set_major_locator(MultipleLocator(tick))
        ax.grid(True, axis="x", color="0.85", linewidth=0.5)
        ax.set_axisbelow(True)
    axes[0, 1].legend(loc="lower right", frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
    fig.tight_layout()
    fig.savefig(file, dpi=200)


draw("ri_rs_setup_scaling.png", "before", "after_1",
     [("Total", "CP2K"), ("Fit: $d_{lP}$, slowest process", "compute_d_lp"), ("Inverse of the RI metric", "compute_M_pq_inv"), ("Sums over all processes", "mp_sum_dm")], 4.8)
draw("ri_rs_fit_scaling.png", "after_1", "after_2",
     [("Total", "CP2K"), ("Fit of $Z_{lP}$", "fit_Z_lP_on_all_grid_points"), ("Sums over all processes", "mp_sum_dm")], 4.2)
