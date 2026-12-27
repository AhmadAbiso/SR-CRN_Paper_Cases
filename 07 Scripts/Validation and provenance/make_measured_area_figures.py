# -*- coding: utf-8 -*-
"""Measured-area / FBR-fitted publication figures in the Paper 4 house style.

Style follows validation/paper4/06_publication_outputs/figureCodes/figure_common.py:
Times New Roman serif text, 12 pt for all figure text (including mathtext), the
Okabe-Ito BLUE/ORANGE/GREEN palette, white background, y-only light grid,
and bold subplot headings. Figures 8 and 10 have complete panel borders as
specified for the temperature-resolved revision. All plotted values are read
from on-disk processed CSV tables built from validation campaign outputs.
"""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
PKG = next(p for p in HERE.parents if (p / "06 Publication Outputs").is_dir())
DATA = PKG / "06 Publication Outputs" / "processed_data" / "fbr_fit_source_yu_comparison.csv"
FIGDIR = PKG / "06 Publication Outputs" / "figures"
FIGDIR.mkdir(exist_ok=True)

BLUE = "#0072B2"
ORANGE = "#D55E00"
GREEN = "#009E73"
LBLUE = "#56B4E9"
GOLD = "#E69F00"
GRAY = "#555555"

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
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "savefig.dpi": 300,
    "figure.dpi": 150,
})

rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
T = [600, 700, 800]

def row(Tc, u):
    for r in rows:
        if int(r["T_C"]) == Tc and abs(float(r["u_m_s"]) - u) < 1e-9:
            return r
    raise KeyError((Tc, u))

def f(r, k):
    v = r[k]
    return None if v in ("", "nan", "NaN") else float(v)

# ---------------------------------------------------------------------------
# Figure 8: calibration / velocity validation at measured area 74.0664 m2
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12.8, 5.3))
for ax, u, title in zip(axes, [0.1, 0.2],
        ["(a) 0.1 m s$^{-1}$, single cPSR", "(b) 0.2 m s$^{-1}$, generated bubble–emulsion network"]):
    x = np.arange(len(T)); w = 0.19
    m_ch4 = [f(row(t, u), "FBRfit_CH4_pct") for t in T]
    y_ch4 = [f(row(t, u), "Yu_CH4_pct") for t in T]
    m_co2 = [f(row(t, u), "FBRfit_CO2_pct") for t in T]
    y_co2 = [f(row(t, u), "Yu_CO2_pct") for t in T]
    ax.bar(x - 1.5*w, m_ch4, w, color=BLUE, label="Model CH$_4$")
    ax.bar(x - 0.5*w, y_ch4, w, color=LBLUE, edgecolor=BLUE, hatch="//", linewidth=0.6, label="Yu CH$_4$")
    ax.bar(x + 0.5*w, m_co2, w, color=ORANGE, label="Model CO$_2$")
    ax.bar(x + 1.5*w, y_co2, w, color=GOLD, edgecolor=ORANGE, hatch="//", linewidth=0.6, label="Yu CO$_2$")
    ax.set_yscale("log"); ax.set_ylim(0.01, 200)
    ax.set_xticks(x); ax.set_xticklabels([str(t) for t in T])
    ax.set_xlabel("Temperature (°C)")
    ax.set_title(title + "\n(Yu at 600 °C: nil)", loc="left")
    if u == 0.1: ax.set_ylabel("CH$_4$ / CO$_2$ conversion (%)")
    ax2 = ax.twinx(); ax2.grid(False)
    h2m = [f(row(t, u), "FBRfit_H2CO") for t in T]
    h2y = [f(row(t, u), "Yu_H2CO") for t in T]
    ax2.plot(x, h2m, color=GREEN, marker="o", ms=6, lw=1.5, label="Model H$_2$/CO")
    ax2.plot(x, [np.nan if v is None else v for v in h2y], color=GREEN, marker="s", ms=6, lw=0,
             markerfacecolor="white", markeredgecolor=GREEN, label="Yu H$_2$/CO")
    ax2.set_ylim(0, 1.05); ax2.set_ylabel("H$_2$/CO", color=GREEN); ax2.tick_params(axis="y", colors=GREEN)
    handles, labels = ax.get_legend_handles_labels(); h2h, h2l = ax2.get_legend_handles_labels()
    ax.legend(handles + h2h, labels + h2l, loc="upper left", ncol=2, frameon=False)
fig.tight_layout()
fig.savefig(FIGDIR / "Figure_S6_FBR_measured_area_calibration.png", bbox_inches="tight")
fig.savefig(FIGDIR / "Figure_S6_FBR_measured_area_calibration.svg", bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# Figure 9: temperature and velocity response at the measured area
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(12.4, 5.1))
for ax, species, idx, title in [
    (axes[0], "CH4", 0, "(a) CH$_4$ conversion"),
    (axes[1], "CO2", 1, "(b) CO$_2$ conversion")]:
    col = BLUE if species == "CH4" else ORANGE
    mkey = "FBRfit_CH4_pct" if species == "CH4" else "FBRfit_CO2_pct"
    ykey = "Yu_CH4_pct" if species == "CH4" else "Yu_CO2_pct"
    for u, ls, mk in [(0.1, "-", "o"), (0.2, "--", "s")]:
        ym = [f(row(t, u), mkey) for t in T]
        yy = [f(row(t, u), ykey) for t in T]
        ax.plot(T, ym, color=col, marker=mk, ms=6, lw=1.8, ls=ls, label=f"Model {u:.1f} m s$^{{-1}}$")
        pts = [(t, v) for t, v in zip(T, yy) if v is not None and v > 0]
        ax.plot([p[0] for p in pts], [p[1] for p in pts], marker=mk, ms=7.5, lw=0, linestyle="none",
                markerfacecolor="white", markeredgecolor=col, markeredgewidth=1.5,
                label=f"Yu {u:.1f} m s$^{{-1}}$")
    ax.set_yscale("log"); ax.set_ylim(0.01, 150)
    ax.set_xticks(T); ax.set_xlabel("Temperature (°C)")
    ax.set_title(title, loc="left"); ax.set_ylabel(f"{species[:-1] if False else ('CH$_4$' if species=='CH4' else 'CO$_2$')} conversion (%)")
    ax.text(600, 0.0125, "Yu: nil", ha="center", va="bottom", fontsize=12, color=GREEN)
    ax.legend(loc="upper left", frameon=False)
fig.tight_layout()
fig.savefig(FIGDIR / "Figure_9_FBR_temperature_velocity_response.png", bbox_inches="tight")
fig.savefig(FIGDIR / "Figure_9_FBR_temperature_velocity_response.svg", bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# Figures 13 and 14: dedicated 600 C and 700 C simulation comparisons
# ---------------------------------------------------------------------------
def temp_figure(Tc, number):
    fig, axes = plt.subplots(1, 3, figsize=(15.8, 5.2))
    us = [0.1, 0.2]
    # (a) FBR-fitted vs Yu measured
    ax = axes[0]
    x = np.arange(2)
    m_ch4 = [f(row(Tc, u), "FBRfit_CH4_pct") for u in us]
    m_co2 = [f(row(Tc, u), "FBRfit_CO2_pct") for u in us]
    y_ch4 = [f(row(Tc, u), "Yu_CH4_pct") for u in us]
    y_co2 = [f(row(Tc, u), "Yu_CO2_pct") for u in us]
    if Tc == 600:
        ax.bar(x - 0.18, m_ch4, 0.34, color=BLUE, label="FBR-fit CH$_4$")
        ax.bar(x + 0.18, m_co2, 0.34, color=ORANGE, label="FBR-fit CO$_2$")
        ax.set_ylim(0, max(m_ch4 + m_co2) * 1.25)
        ax.text(0.02, 0.97, "Yu et al.: nil conversion\nat both velocities", transform=ax.transAxes,
                ha="left", va="top", color=GREEN)
        for i, (a, b) in enumerate(zip(m_ch4, m_co2)):
            ax.text(i - 0.18, a, f"{a:.3f}", ha="center", va="bottom")
            ax.text(i + 0.18, b, f"{b:.3f}", ha="center", va="bottom")
    else:
        ax.bar(x - 1.5*0.19, m_ch4, 0.19, color=BLUE, label="FBR-fit CH$_4$")
        ax.bar(x - 0.5*0.19, y_ch4, 0.19, color=LBLUE, edgecolor=BLUE, hatch="//", lw=0.6, label="Yu CH$_4$")
        ax.bar(x + 0.5*0.19, m_co2, 0.19, color=ORANGE, label="FBR-fit CO$_2$")
        ax.bar(x + 1.5*0.19, y_co2, 0.19, color=GOLD, edgecolor=ORANGE, hatch="//", lw=0.6, label="Yu CO$_2$")
        ax.set_ylim(0, max(m_ch4 + m_co2 + y_ch4 + y_co2) * 1.30)
        for i, (a, b) in enumerate(zip(m_ch4, m_co2)):
            ax.text(i - 1.5*0.19, a, f"{a:.2f}", ha="center", va="bottom")
            ax.text(i + 1.5*0.19, b, f"{b:.2f}", ha="center", va="bottom")
    ax.set_xticks(x); ax.set_xticklabels([f"{u:.1f} m s$^{{-1}}$" for u in us])
    ax.set_ylabel("Conversion (%)"); ax.set_title(f"(a) FBR-fitted vs measured, {Tc} °C", loc="left")
    if Tc == 600:
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), frameon=False, ncol=2)
    else:
        ax.legend(loc="upper right", frameon=False, ncol=1, fontsize=12)

    # (b) source Delgado at measured area vs FBR-fitted (log scale)
    ax = axes[1]
    x4 = np.arange(4); labels4 = ["CH$_4$\n0.1", "CO$_2$\n0.1", "CH$_4$\n0.2", "CO$_2$\n0.2"]
    s_vals = []; f_vals = []; s_cols = []; f_cols = []
    for u in us:
        s_vals += [f(row(Tc, u), "sourceDelgado_CH4_pct"), f(row(Tc, u), "sourceDelgado_CO2_pct")]
        f_vals += [f(row(Tc, u), "FBRfit_CH4_pct"), f(row(Tc, u), "FBRfit_CO2_pct")]
        s_cols += [LBLUE, GOLD]; f_cols += [BLUE, ORANGE]
    w = 0.36
    b1 = ax.bar(x4 - w/2, s_vals, w, color=s_cols, edgecolor=GRAY, hatch="..", linewidth=0.5, label="Source Delgado")
    b2 = ax.bar(x4 + w/2, f_vals, w, color=f_cols, label="FBR-fitted")
    ax.set_yscale("log"); ax.set_ylim(0.01, 180)
    for xi, sv, fv in zip(x4, s_vals, f_vals):
        ax.text(xi - w/2, sv*1.15, f"{sv:.1f}", ha="center", va="bottom", fontsize=12, rotation=90)
        ax.text(xi + w/2, fv*1.15, f"{fv:.3g}", ha="center", va="bottom", fontsize=12, rotation=90)
    ax.set_xticks(x4); ax.set_xticklabels(labels4)
    ax.set_ylabel("Conversion (%)"); ax.set_title(f"(b) Source vs fitted kinetics, {Tc} °C", loc="left")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.28), frameon=False, ncol=2)

    # (c) H2/CO source vs fitted vs Yu
    ax = axes[2]
    x = np.arange(2); w = 0.26
    src_h = [f(row(Tc, u), "sourceDelgado_H2CO") for u in us]
    fit_h = [f(row(Tc, u), "FBRfit_H2CO") for u in us]
    yu_h = [f(row(Tc, u), "Yu_H2CO") for u in us]
    ax.bar(x - w, src_h, w, color=GRAY, alpha=0.75, label="Source Delgado")
    ax.bar(x, fit_h, w, color=GREEN, label="FBR-fitted")
    if any(v is not None for v in yu_h):
        ax.bar(x + w, [np.nan if v is None else v for v in yu_h], w, color="#9ED9C0", edgecolor=GREEN, hatch="//", label="Yu reported")
        for xi, v in zip(x, yu_h):
            if v is not None: ax.text(xi + w, v, f"{v:.2f}", ha="center", va="bottom", fontsize=12)
    else:
        ax.text(0.5, 0.82, "Yu: H$_2$/CO not reported", transform=ax.transAxes, ha="center", va="top", color=GREEN)
    for xi, v in zip(x, src_h): ax.text(xi - w, v, f"{v:.3f}", ha="center", va="bottom", fontsize=12)
    for xi, v in zip(x, fit_h): ax.text(xi, v, f"{v:.3f}", ha="center", va="bottom", fontsize=12)
    ax.set_xticks(x); ax.set_xticklabels([f"{u:.1f} m s$^{{-1}}$" for u in us])
    ax.set_ylim(0, 1.18); ax.set_ylabel("H$_2$/CO"); ax.set_title(f"(c) H$_2$/CO, {Tc} °C", loc="left")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.24), frameon=False, ncol=3, fontsize=12)
    fig.tight_layout()
    name = f"Figure_{number}_{Tc}C_simulations"
    fig.savefig(FIGDIR / f"{name}.png", bbox_inches="tight")
    fig.savefig(FIGDIR / f"{name}.svg", bbox_inches="tight")
    plt.close(fig)

temp_figure(600, 13)
temp_figure(700, 14)

# ---------------------------------------------------------------------------
# Figure 8: reactor hierarchy at 600, 700 and 800 C with FBR-fitted kinetics
hier = list(csv.DictReader(open(HERE / "processed_data" / "hierarchy_temperature_FBRfit.csv", encoding="utf-8")))
levels = ["Single cPSR", "Single cPFR", "Series cPSR-cPFR-cPSR", "Bubble-emulsion network", "Generated network"]
xlabels = ["Single\ncPSR", "Single\ncPFR", "Series", "Bubble–\nemulsion", "Generated"]
fig, axes = plt.subplots(3, 2, figsize=(15.0, 15.4))
panel = 0
for tc in [600, 700, 800]:
    for u in [0.1, 0.2]:
        ax = axes.flat[panel]
        letter = chr(ord("a") + panel)
        panel += 1
        title = f"({letter}) {tc} °C, {u:.1f} m s$^{{-1}}$, 74.0664 m$^2$"
        x = np.arange(len(levels)); w = 0.25
        get = {r["level"]: r for r in hier if int(r["T_C"]) == tc and abs(float(r["u_m_s"]) - u) < 1e-9}
        ok = [get[l]["status"] == "PASS" for l in levels]
        ch4 = [f(get[l], "CH4_pct") if good else None for l, good in zip(levels, ok)]
        co2 = [f(get[l], "CO2_pct") if good else None for l, good in zip(levels, ok)]
        h2 = [f(get[l], "H2CO") if good else None for l, good in zip(levels, ok)]
        ax.bar(x - w, [np.nan if v is None else v for v in ch4], w, color=BLUE)
        ax.bar(x, [np.nan if v is None else v for v in co2], w, color=ORANGE)
        for xi, good, a, b in zip(x, ok, ch4, co2):
            if good:
                for xpos, val in [(xi - w, a), (xi, b)]:
                    txt = f"{val:.2f}" if val < 1 else f"{val:.1f}"
                    if val < 30:
                        ax.text(xpos, val + 1.5, txt, ha="center", va="bottom", rotation=90, fontsize=12)
                    else:
                        ax.text(xpos, val + 1.2, txt, ha="center", va="bottom", fontsize=12)
        ax.set_ylim(0, 100); ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_ylabel("Conversion (%)")
        ax.set_xticks(x); ax.set_xticklabels(xlabels)
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
        rr = row(tc, u)
        yu_ch4 = f(rr, "Yu_CH4_pct"); yu_co2 = f(rr, "Yu_CO2_pct"); yu_h2 = f(rr, "Yu_H2CO")
        if yu_ch4 is not None and yu_ch4 > 0:
            ax.axhline(yu_ch4, color=BLUE, ls="--", lw=1.2)
        if yu_co2 is not None and yu_co2 > 0:
            ax.axhline(yu_co2, color=ORANGE, ls="--", lw=1.2)
        if tc == 600:
            ax.text(0.03, 0.93, "Yu et al.: nil conversion;\nH$_2$/CO not reported", transform=ax.transAxes,
                    ha="left", va="top", fontsize=12, color=GRAY)
        ax2 = ax.twinx(); ax2.grid(False)
        ax2.bar(x + w, [np.nan if v is None else v for v in h2], w, color=GREEN)
        ax2.set_ylim(0, 1.15); ax2.set_ylabel("H$_2$/CO", color=GREEN); ax2.tick_params(axis="y", colors=GREEN)
        if yu_h2 is not None and yu_h2 > 0:
            ax2.axhline(yu_h2, color=GREEN, ls=":", lw=1.3)
        for xi, good, v in zip(x, ok, h2):
            if good and v is not None and v > 0:
                if v < 0.20:
                    ax2.text(xi + w, v + 0.025, f"{v:.2f}", ha="center", va="bottom", fontsize=12, color=GREEN)
                else:
                    ax2.text(xi + w, v - 0.02, f"{v:.2f}", ha="center", va="top", fontsize=12, color="white")
        for xi, l, good in zip(x, levels, ok):
            if not good:
                ax.text(xi - 0.05, 8, "not\nconverged", ha="center", va="bottom", fontsize=12, color=GRAY)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(True)
            ax2.spines[spine].set_visible(True)
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
legend8 = [Patch(color=BLUE, label="CH$_4$, model"), Patch(color=ORANGE, label="CO$_2$, model"),
           Patch(color=GREEN, label="H$_2$/CO, model"),
           Line2D([0], [0], color=BLUE, ls="--", lw=1.2, label="CH$_4$, Yu"),
           Line2D([0], [0], color=ORANGE, ls="--", lw=1.2, label="CO$_2$, Yu"),
           Line2D([0], [0], color=GREEN, ls=":", lw=1.3, label="H$_2$/CO, Yu")]
fig.legend(handles=legend8, loc="lower center", bbox_to_anchor=(0.5, 0.006), ncol=6, frameon=False)
fig.tight_layout(rect=(0, 0.045, 1, 1))
fig.savefig(FIGDIR / "Figure_8_reactor_hierarchy_800C_FBRfit.png", bbox_inches="tight")
fig.savefig(FIGDIR / "Figure_8_reactor_hierarchy_800C_FBRfit.svg", bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# Figure 10: mechanism comparison at measured area, 600-800 C, both velocities
mech = list(csv.DictReader(open(HERE / "processed_data" / "mechanism_comparison_temperature_measured_area.csv", encoding="utf-8")))
mech_labels = ["Delgado (FBR-fitted)", "Delgado (source)", "Dehimi (bar)", "Dehimi (atm)", "Janardhanan", "Choi", "Appari"]
xlabels10 = ["Delgado\n(FBR-fitted)", "Delgado\n(source)", "Dehimi\n(bar)", "Dehimi\n(atm)", "Janardhanan", "Choi", "Appari"]
fig, axes = plt.subplots(3, 2, figsize=(17.0, 17.8))
panel = 0
for tc in [600, 700, 800]:
    for u in [0.1, 0.2]:
        ax = axes.flat[panel]
        letter = chr(ord("a") + panel)
        panel += 1
        kind = "single cPSR" if u == 0.1 else "generated network"
        title = f"({letter}) {tc} °C, {u:.1f} m s$^{{-1}}$, {kind}"
        x = np.arange(len(mech_labels)); w = 0.27
        panel_rows = {r["label"]: r for r in mech if int(r["T_C"]) == tc and abs(float(r["u_m_s"]) - u) < 1e-9}
        ok = [panel_rows[l]["status"] == "PASS" for l in mech_labels]
        ch4 = [f(panel_rows[l], "CH4_pct") if good else None for l, good in zip(mech_labels, ok)]
        co2 = [f(panel_rows[l], "CO2_pct") if good else None for l, good in zip(mech_labels, ok)]
        h2 = [f(panel_rows[l], "H2CO") if good else None for l, good in zip(mech_labels, ok)]
        ax.bar(x - w, [np.nan if v is None else v for v in ch4], w, color=BLUE)
        ax.bar(x, [np.nan if v is None else v for v in co2], w, color=ORANGE)
        for xi, good, a, b in zip(x, ok, ch4, co2):
            if good:
                for xpos, val in [(xi - w, a), (xi, b)]:
                    txt = f"{val:.2f}" if val < 1 else f"{val:.1f}"
                    if val < 30:
                        ax.text(xpos, val + 1.5, txt, ha="center", va="bottom", rotation=90, fontsize=12)
                    else:
                        ax.text(xpos, val + 1.2, txt, ha="center", va="bottom", fontsize=12)
        ax.set_ylim(0, 100); ax.set_yticks([0, 20, 40, 60, 80, 100]); ax.set_ylabel("Conversion (%)")
        ax.set_xticks(x); ax.set_xticklabels(xlabels10)
        ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
        rr = row(tc, u)
        yu_ch4 = f(rr, "Yu_CH4_pct"); yu_co2 = f(rr, "Yu_CO2_pct"); yu_h2 = f(rr, "Yu_H2CO")
        if yu_ch4 is not None and yu_ch4 > 0:
            ax.axhline(yu_ch4, color=BLUE, ls="--", lw=1.2)
        if yu_co2 is not None and yu_co2 > 0:
            ax.axhline(yu_co2, color=ORANGE, ls="--", lw=1.2)
        if tc == 600:
            ax.text(0.03, 0.93, "Yu et al.: nil conversion;\nH$_2$/CO not reported", transform=ax.transAxes,
                    ha="left", va="top", fontsize=12, color=GRAY)
        ax2 = ax.twinx(); ax2.grid(False)
        ax2.bar(x + w, [np.nan if v is None else v for v in h2], w, color=GREEN)
        ax2.set_ylim(0, 1.15); ax2.set_ylabel("H$_2$/CO", color=GREEN); ax2.tick_params(axis="y", colors=GREEN)
        if yu_h2 is not None and yu_h2 > 0:
            ax2.axhline(yu_h2, color=GREEN, ls=":", lw=1.3)
        for xi, good, v in zip(x, ok, h2):
            if good and v is not None and v > 0:
                if v < 0.20:
                    ax2.text(xi + w, v + 0.025, f"{v:.2f}", ha="center", va="bottom", fontsize=12, color=GREEN)
                else:
                    ax2.text(xi + w, v - 0.02, f"{v:.2f}", ha="center", va="top", fontsize=12, color="white")
        for xi, good in zip(x, ok):
            if not good:
                ax.text(xi, 8, "not\nconverged", ha="center", va="bottom", fontsize=12, color=GRAY)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(True)
            ax2.spines[spine].set_visible(True)
legend10 = [Patch(color=BLUE, label="CH$_4$, model"), Patch(color=ORANGE, label="CO$_2$, model"),
            Patch(color=GREEN, label="H$_2$/CO, model"),
            Line2D([0], [0], color=BLUE, ls="--", lw=1.2, label="CH$_4$, Yu"),
            Line2D([0], [0], color=ORANGE, ls="--", lw=1.2, label="CO$_2$, Yu"),
            Line2D([0], [0], color=GREEN, ls=":", lw=1.3, label="H$_2$/CO, Yu")]
fig.legend(handles=legend10, loc="lower center", bbox_to_anchor=(0.5, 0.006), ncol=6, frameon=False)
fig.tight_layout(rect=(0, 0.045, 1, 1))
fig.savefig(FIGDIR / "Figure_10_mechanism_comparison_800C_measured_area.png", bbox_inches="tight")
fig.savefig(FIGDIR / "Figure_10_mechanism_comparison_800C_measured_area.svg", bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# Figure 11: terminal surface states at measured area, 600-800 C, single cPSR
surf = list(csv.DictReader(open(HERE / "processed_data" / "surface_fractions_temperature_measured_area.csv", encoding="utf-8")))
import re as _re
def chem_sp(name):
    if name.endswith("(s)"):
        base = name[:-3] + "(s)"
    else:
        base = name
    return _re.sub(r"(\d+)", r"$_{\1}$", base)
surf_labels = [("Delgado FBR-fitted", "Delgado (FBR-fitted)"),
               ("Dehimi concentration bar", "Dehimi (bar)"),
               ("Janardhanan", "Janardhanan"),
               ("Appari", "Appari"),
               ("Choi", "Choi")]
fig, axes = plt.subplots(3, 5, figsize=(18.0, 13.2))
from matplotlib.ticker import NullLocator
for row_idx, tc in enumerate([600, 700, 800]):
    for col_idx, (key, short) in enumerate(surf_labels):
        ax = axes[row_idx, col_idx]
        letter = chr(ord("a") + row_idx * 5 + col_idx)
        rr = [r for r in surf if int(r["T_C"]) == tc and r["mechanism"] == key]
        rr_sorted = sorted(rr, key=lambda r: float(r["Z"]), reverse=True)
        top = rr_sorted[:8]
        ys = np.arange(len(top))[::-1]
        vals = [float(r["Z"]) for r in top]
        ax.barh(ys, vals, color=BLUE, height=0.62)
        ax.set_xscale("symlog", linthresh=1e-10, linscale=0.5)
        ax.set_xlim(0, 1.25)
        ax.set_xticks([0, 1e-9, 1e-6, 1e-3, 1])
        ax.set_xticklabels(["0", "10$^{-9}$", "10$^{-6}$", "10$^{-3}$", "1"])
        ax.xaxis.set_minor_locator(NullLocator())
        ax.set_yticks(ys); ax.set_yticklabels([chem_sp(r["species"]) for r in top], fontsize=12)
        ax.set_ylim(-0.7, len(top) - 0.3)
        ax.set_title(f"({letter}) {short}, {tc} °C", loc="left", fontsize=12, fontweight="bold")
        ax.set_xlabel("Site fraction, Z (symlog)")
fig.tight_layout()
fig.savefig(FIGDIR / "Figure_11_surface_states_800C_measured_area.png", bbox_inches="tight")
fig.savefig(FIGDIR / "Figure_11_surface_states_800C_measured_area.svg", bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------------------
# Figure 12: measured-area validation wall time and benchmark error
# ---------------------------------------------------------------------------
cost = list(csv.DictReader(open(HERE / "processed_data" / "validation_cost_error_measured_area.csv", encoding="utf-8")))
fig, axes = plt.subplots(1, 2, figsize=(14.4, 5.2))
ax = axes[0]
xs = np.arange(len(cost))
cols = []
for r in cost:
    if r["category"].startswith("FBR calibration"): cols.append(BLUE)
    elif r["category"].startswith("FBR velocity"): cols.append(ORANGE)
    else: cols.append(GREEN)
bars = ax.bar(xs, [float(r["elapsed_s"]) for r in cost], color=cols)
ax.bar_label(bars, fmt="%.3f", fontsize=12, padding=2)
def _short_label(r):
    s = r["label"].replace("FBR ", "").replace(" ref", "")
    s = s.replace(" 0.1", "\n0.1").replace(" 0.2", "\n0.2").replace(" 0°C", "\n0°C").replace(" 25°C", "\n25°C")
    return s
ax.set_xticks(xs); ax.set_xticklabels([_short_label(r) for r in cost], rotation=30, ha="right", fontsize=12)
ax.set_ylabel("Solver wall time (s)"); ax.set_ylim(0, 1.25)
ax.set_title("(a) Measured-area validation runs", loc="left")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=BLUE, label="FBR calibration (0.1 m s$^{-1}$)"),
                   Patch(color=ORANGE, label="FBR velocity holdout (0.2 m s$^{-1}$)"),
                   Patch(color=GREEN, label="PBR holdout")], loc="upper left", frameon=False, fontsize=12)
ax = axes[1]
for r in cost[:6]:
    idx = int(r["label"].split(".")[0])
    col = BLUE if r["category"].startswith("FBR calibration") else ORANGE
    mk = "o" if col == BLUE else "s"
    ax.plot(float(r["elapsed_s"]), float(r["MAE_pp"]), marker=mk, ms=9, lw=0, color=col)
    ax.annotate(str(idx), (float(r["elapsed_s"]), float(r["MAE_pp"])), xytext=(5, 4), textcoords="offset points", fontsize=12)
ax.set_xlabel("Recorded wall time (s)"); ax.set_ylabel("CH$_4$/CO$_2$ mean absolute error (pp)")
ax.set_title("(b) FBR benchmark error vs wall time", loc="left"); ax.set_ylim(0, 1.0)
ax.legend(handles=[Line2D([0], [0], marker="o", color=BLUE, lw=0, ms=8, label="Calibration 0.1 m s$^{-1}$"),
                   Line2D([0], [0], marker="s", color=ORANGE, lw=0, ms=8, label="Velocity holdout 0.2 m s$^{-1}$")],
          loc="upper right", frameon=False, fontsize=12)
ax.text(0.98, 0.04, "PBR holdout not shown:\nMAE 36.18 / 34.15 pp", transform=ax.transAxes, ha="right", va="bottom", fontsize=12)
fig.tight_layout()
fig.savefig(FIGDIR / "Figure_12_validation_cost_error.png", bbox_inches="tight")
fig.savefig(FIGDIR / "Figure_12_validation_cost_error.svg", bbox_inches="tight")
plt.close(fig)

print("figures written to", FIGDIR)
