from __future__ import annotations
import csv, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = HERE.parent / "cases"
PKG = next(p for p in HERE.parents if (p / "06 Publication Outputs").is_dir())
OUT = PKG / "06 Publication Outputs" / "processed_data"
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, r"C:\Users\Administrator\NetSMOKE\validation\paper4\_rerun\_final")
from paper4_core import parse_summary, parse_kinetics_xml

# Recompute conversions from each raw StreamSummary.out (do not rely on campaign log only).
def boundary_ids_from_summary(summary_rows):
    # boundary_streams needs the input files; use the same helper as the validation campaign.
    from paper4_core import boundary_streams
    return

def metrics(wd):
    ss = parse_summary(wd / "output/StreamSummary.out")
    from paper4_core import boundary_streams
    ins, outs = boundary_streams(wd)
    def flux(ids, sp):
        return sum(r["mf"] * r["w"][sp] for r in ss["rows"] if r["id"] in ids)
    mw = parse_kinetics_xml(wd / "kinetics/kinetics.xml")["mw"]
    co = flux(outs, "CO") / mw["CO"]
    return dict(CH4=100.0 * (1 - flux(outs, "CH4") / flux(ins, "CH4")),
                CO2=100.0 * (1 - flux(outs, "CO2") / flux(ins, "CO2")),
                H2CO=(flux(outs, "H2") / mw["H2"]) / co if co > 0 else None), ss, ins, outs

# ---------------- axial profile at the measured-area nominal case ----------------
base = CASES / "axial_baseline"
bm, ss, ins, outs = metrics(base)
rows = {r["id"]: r for r in ss["rows"]}
mw = parse_kinetics_xml(base / "kinetics/kinetics.xml")["mw"]
log = (base / "run.log").read_text(encoding="utf-8-sig", errors="replace")
delta = float(re.search(r"delta_bubble\s*=\s*([0-9.eE+\-]+)", log).group(1))
ex = list(csv.DictReader((base / "fluidization_exchange.csv").open(encoding="utf-8-sig")))
# Exchanger bubble-side inlet -> bubble-side outlet. Positive means bubble -> emulsion.
pairs = [(2, 1005), (1006, 1015), (1016, 1025), (1026, 1035), (1036, 1045)]
species = ["CH4", "CO2", "H2", "CO", "H2O", "N2"]
profile = []
for i, (e, (bi, bo)) in enumerate(zip(ex, pairs)):
    rec = dict(segment=i, z_m=float(e["z_m"]), z_cm=100.0 * float(e["z_m"]),
               bubble_diameter_mm=1000.0 * float(e["db_m"]), bubble_rise_velocity_m_s=float(e["ub_m_s"]),
               D_m2_s=float(e["D_m2_s"]), Kbc_s_inv=float(e["Kbc_s_inv"]), Kce_s_inv=float(e["Kce_s_inv"]),
               Kbe_s_inv=float(e["Kbe_s_inv"]), V_bubble_m3=float(e["Vbubble_m3"]),
               representative_bubble_fraction=delta, diffusivity_model=e["diffusivity_model"])
    for sp in species:
        fin = rows[bi]["mf"] * rows[bi]["w"][sp] / mw[sp]
        fout = rows[bo]["mf"] * rows[bo]["w"][sp] / mw[sp]
        rec[sp + "_transfer_umol_s"] = (fin - fout) * 1e9
    profile.append(rec)
with (OUT / "axial_profile_cells.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(profile[0])); w.writeheader(); w.writerows(profile)

# ---------------- exchange-strength sweep ----------------
strength = []
for factor, name in [("0", "axial_kbe0"), ("0.1", "axial_kbe0p1"), ("0.5", "axial_kbe0p5"), ("1", "axial_baseline"), ("2", "axial_kbe2")]:
    m, _, _, _ = metrics(CASES / name)
    strength.append(dict(case=name, KbeFactor=float(factor), CH4_pct=m["CH4"], CO2_pct=m["CO2"], H2CO=m["H2CO"],
                         delta_CH4_vs_nominal_pp=m["CH4"] - bm["CH4"], delta_CO2_vs_nominal_pp=m["CO2"] - bm["CO2"]))
with (OUT / "axial_exchange_strength.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(strength[0])); w.writeheader(); w.writerows(strength)

# ---------------- series resistance / diffusivity controls ----------------
def sumKV(wd, key):
    ee = list(csv.DictReader((wd / "fluidization_exchange.csv").open(encoding="utf-8-sig")))
    return sum(float(r[key]) * float(r["Vbubble_m3"]) for r in ee)

nom_series = sumKV(base, "Kbe_s_inv")
# Single-resistance case used the bubble-cloud coefficient Kbc as its exchange coefficient.
kbc_only = sumKV(base, "Kbc_s_inv")
cl = []
for name, closure, model in [("axial_baseline", "Kbc and Kce in series", "MixtureAveraged molecular"),
                             ("axial_kbc_only", "Kbc only", "MixtureAveraged molecular"),
                             ("axial_kinematic", "Kbc and Kce in series", "KinematicViscosity proxy")]:
    m, _, _, _ = metrics(CASES / name)
    wd = CASES / name
    table_dir = base if name == "axial_kbc_only" else wd
    ee = list(csv.DictReader((table_dir / "fluidization_exchange.csv").open(encoding="utf-8-sig")))
    D = float(ee[0]["D_m2_s"])
    cap = kbc_only if name == "axial_kbc_only" else sumKV(wd, "Kbe_s_inv")
    cl.append(dict(case=name, resistance_closure=closure, diffusivity_model=model, D_m2_s=D,
                   sum_Kbe_Vb_m3_s=cap, capacity_ratio_to_Kbc_only=cap / kbc_only,
                   CH4_pct=m["CH4"], CO2_pct=m["CO2"], H2CO=m["H2CO"],
                   delta_CH4_vs_nominal_pp=m["CH4"] - bm["CH4"], delta_CO2_vs_nominal_pp=m["CO2"] - bm["CO2"]))
with (OUT / "axial_closure_controls.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(cl[0])); w.writeheader(); w.writerows(cl)

# ---------------- bubble-number / mesh refinement ----------------
mesh = []
for n in (1, 3, 5, 9, 15, 20):
    name = "axial_baseline" if n == 5 else "axial_nb%d" % n
    m, _, _, _ = metrics(CASES / name)
    mesh.append(dict(bubble_cells=n, case=name, CH4_pct=m["CH4"], CO2_pct=m["CO2"], H2CO=m["H2CO"]))
with (OUT / "axial_mesh_resolution.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(mesh[0])); w.writeheader(); w.writerows(mesh)

# ---------------- splash catalyst sensitivity ----------------
splash = []
for frac, name in [("0.05", "axial_baseline"), ("0", "axial_splash0")]:
    m, _, _, _ = metrics(CASES / name)
    splash.append(dict(case=name, splash_catalyst_fraction=float(frac), CH4_pct=m["CH4"], CO2_pct=m["CO2"], H2CO=m["H2CO"],
                       delta_CH4_vs_nominal_pp=m["CH4"] - bm["CH4"], delta_CO2_vs_nominal_pp=m["CO2"] - bm["CO2"]))
with (OUT / "axial_splash_sensitivity.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(splash[0])); w.writeheader(); w.writerows(splash)

# ---------------- minimum-fluidisation velocity sensitivity at fixed measured area and kinetics ----------------
umf = []
for label, name in [("0.07", "umf_0p07"), ("0.08", "umf_0p08"), ("0.09", "umf_0p09"), ("0.095", "umf_0p095"), ("0.10", "umf_0p10")]:
    m, _, _, _ = metrics(CASES / name)
    umf.append(dict(case=name, umf_m_s=float(label), u0_m_s=0.2, CH4_pct=m["CH4"], CO2_pct=m["CO2"], H2CO=m["H2CO"],
                    delta_CH4_vs_nominal_pp=m["CH4"] - bm["CH4"], delta_CO2_vs_nominal_pp=m["CO2"] - bm["CO2"]))
with (OUT / "axial_umf_sensitivity.csv").open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(umf[0])); w.writeheader(); w.writerows(umf)

print("nominal", bm, "delta", delta)
for r in profile: print({k: r[k] for k in ("segment", "z_cm", "bubble_diameter_mm", "Kbe_s_inv", "CH4_transfer_umol_s", "CO2_transfer_umol_s", "H2_transfer_umol_s")})
print("strength"); [print(r) for r in strength]
print("controls"); [print(r) for r in cl]
print("mesh"); [print(r) for r in mesh]
print("splash"); [print(r) for r in splash]
