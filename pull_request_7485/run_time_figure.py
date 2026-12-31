"""Run time of the large tests with cp2k/cp2k#7485, without (before) and with (after) its last commit, read from */*/run.out."""
import re
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

plt.rcParams.update({"font.family": "Liberation Sans", "mathtext.fontset": "custom", "mathtext.it": "Liberation Sans:italic", "mathtext.rm": "Liberation Sans", "font.size": 9})
CASES = [("1nodes", "Si110H90", "Si$_{110}$H$_{90}$\n1 node"), ("4nodes", "Si110H90", "Si$_{110}$H$_{90}$\n4 nodes"), ("4nodes", "Si244H144", "Si$_{244}$H$_{144}$\n4 nodes")]
fig, ax = plt.subplots(figsize=(3.6, 2.6))
for version, dx, color, label in (("before", -0.2, "0.6", "Before"), ("after", 0.2, "tab:blue", "After")):
    for i, (nodes, system, _) in enumerate(CASES):
        text = open(f"{nodes}_{version}/LARGE_PBE0_{system}_TZVP/run.out", errors="replace").read()
        t = float(re.search(r"^ CP2K +\d+ .* ([\d.]+)$", text, re.M).group(1))
        ax.bar(i + dx, t, 0.38, color=color, label=label if i == 0 else None)
        ax.text(i + dx, t + 8, f"{t:.0f}", ha="center", va="bottom", fontsize=8, bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
ax.set_xticks(range(len(CASES)), [name for *_, name in CASES])
ax.set(ylim=(0, 460), ylabel="Run time (s)")
ax.yaxis.set_major_locator(MultipleLocator(100))
ax.grid(True, color="0.85", linewidth=0.5)
ax.set_axisbelow(True)
ax.legend(loc="upper left", frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
fig.tight_layout()
fig.savefig("run_time.png", dpi=200)
