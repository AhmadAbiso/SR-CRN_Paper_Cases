# -*- coding: utf-8 -*-
"""Supplementary Figure S14: measured-area axial bubble-emulsion interchange profile."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
PKG = next(p for p in HERE.parents if (p / "06 Publication Outputs").is_dir())
DATA = PKG / "06 Publication Outputs" / "processed_data" / "axial_profile_cells.csv"
FIGDIR = PKG / "06 Publication Outputs" / "figures"
FIGDIR.mkdir(exist_ok=True)

BLUE = "#0072B2"
ORANGE = "#D55E00"
GREEN = "#009E73"
TEAL = "#176B87"
SLATE = "#496A81"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman"],
    "font.size": 12,
    "mathtext.fontset": "custom",
    "mathtext.rm": "Times New Roman",
    "mathtext.it": "Times New Roman:italic",
    "mathtext.bf": "Times New Roman:bold",
    "axes.labelsize": 12,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "legend.fontsize": 12,
    "xtick.labelsize": 12,
    "ytick.labelsize": 12,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.frameon": False,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "grid.alpha": 0.17,
    "grid.linestyle": "-",
    "grid.linewidth": 0.5,
    "savefig.facecolor": "white",
    "svg.fonttype": "none",
    "savefig.dpi": 300,
    "figure.dpi": 150,
})

rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
z = np.array([float(r["z_cm"]) for r in rows])
db = np.array([float(r["bubble_diameter_mm"]) for r in rows])
holdup = np.array([float(r["representative_bubble_fraction"]) for r in rows])

fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.75))

ax = axes[0]
ax.plot(z, db, color=TEAL, marker="o", ms=6, lw=1.8)
ax.set_title("(a) Bubble diameter", loc="left", pad=12)
ax.set_xlabel("Height above distributor (cm)")
ax.set_ylabel("Diameter (mm)")
ax.set_xlim(0, 26.5); ax.set_xticks([0, 5, 10, 15, 20, 25])
ax.set_ylim(0, 36); ax.set_yticks([0, 10, 20, 30])

ax = axes[1]
ax.plot(z, holdup, color=SLATE, marker="o", ms=6, lw=1.8)
ax.set_title("(b) Bubble holdup", loc="left", pad=12)
ax.set_xlabel("Height above distributor (cm)")
ax.set_ylabel("Volume fraction")
ax.set_xlim(0, 26.5); ax.set_xticks([0, 5, 10, 15, 20, 25])
ax.set_ylim(0, 0.4); ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4])

ax = axes[2]
ax.axhline(0.0, color="#8A8A8A", lw=0.8, zorder=1)
ax.plot(z, [float(r["CH4_transfer_umol_s"]) for r in rows], color=BLUE, marker="o", ms=6, lw=1.8, label="CH$_4$")
ax.plot(z, [float(r["CO2_transfer_umol_s"]) for r in rows], color=ORANGE, marker="o", ms=6, lw=1.8, label="CO$_2$")
ax.plot(z, [float(r["H2_transfer_umol_s"]) for r in rows], color=GREEN, marker="o", ms=6, lw=1.8, label="H$_2$")
ax.set_title("(c) Species interchange", loc="left", pad=12)
ax.set_xlabel("Height above distributor (cm)")
ax.set_ylabel("Bubble to emulsion (µmol s$^{-1}$)")
ax.set_xlim(0, 26.5); ax.set_xticks([0, 5, 10, 15, 20, 25])
ax.set_ylim(-30, 55); ax.set_yticks([-25, 0, 25, 50])
ax.legend(loc="upper center", bbox_to_anchor=(0.53, -0.24), ncol=3, handlelength=1.4, columnspacing=2.5)

fig.tight_layout(w_pad=2.0)
# Keep the common legend below the three axes and inside the saved canvas.
fig.subplots_adjust(bottom=0.26)
fig.savefig(FIGDIR / "Figure_S14_axial_exchange_measured_area.png", bbox_inches="tight", pad_inches=0.08)
fig.savefig(FIGDIR / "Figure_S14_axial_exchange_measured_area.svg", bbox_inches="tight", pad_inches=0.08)
plt.close(fig)
print("wrote", FIGDIR / "Figure_S14_axial_exchange_measured_area.png")
