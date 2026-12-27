"""Build the measured-area temperature-calibrated Delgado candidate.

Base: source-reconciled Delgado candidate (52 surface reactions) from
paper4/05_mechanisms/reconciliation_20261026/candidates/delgado.

The measured H2-pulse chemisorption area is fixed everywhere:
  FBR 486 g -> 74.0664 m2; PBR 7 g -> 1.0668 m2 (0.1524 m2/g).

Calibrated modifications (all empirical, preserving the base mechanism topology):
1. Global temperature activity scaling for every surface reaction line:
       k(T) -> k_base(T) * s800 * exp[-dE/R * (1/T - 1/1073 K)]
   implemented by A -> A*s800*exp[dE/(R*1073)] and Ea -> Ea + dE.
   s800 = 0.973809 / (74.0664/1.7236415863037111) = 0.0226621 is the exact
   uniform-rate equivalent of the previous fitted-area FBR calibration.
2. CO2(s) desorption `CO2(s) => CO2 + NI(s)`: additional constant prefactor f_CO2des.
3. H2O(s) desorption `H2O(s) => H2O + NI(s)`: additional factor
   f_H2O(T) = f_H2O_ref * exp[-dE_H2O/R * (1/T - 1/1073 K)].

The candidate is an empirical effective mechanism, not a newly derived
elementary mechanism. The packed-bed measured-area holdout is reported in the
validation campaign; it does not match Yu's approximate PBR value.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
P4 = HERE.parents[1]
BASE = P4 / "05_mechanisms/reconciliation_20261026/candidates/delgado/chemistry"
CAND = HERE / "candidate_delgado_Tfit_measured_area"
R = 8.314462618
TREF_K = 1073.0
FIT_AREA_M2 = 1.7236415863037111
MEASURED_AREA_M2 = 486.0 * 0.1524
AREA_RATIO = MEASURED_AREA_M2 / FIT_AREA_M2
S800 = 0.973809 / AREA_RATIO
DE = 314998.0
F_CO2DES = 1.033470
F_H2O_REF = 0.753436
DE_H2O = 125991.0


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def split_rx(line: str):
    m = re.match(r"^(.*?)(\s+)(\S+)(\s+)(\S+)(\s+)(\S+)(\s*)$", line)
    if not m:
        raise ValueError(f"unparsed reaction line: {line!r}")
    p, sp1, A, sp2, beta, sp3, E, trail = m.groups()
    return p, sp1, float(A), sp2, beta, sp3, float(E), trail


def main() -> None:
    if CAND.exists():
        shutil.rmtree(CAND)
    (CAND / "chemistry").mkdir(parents=True)
    for name in ("homogeneous.kin", "thermo.ckt", "transport.tra"):
        shutil.copy2(BASE / name, CAND / "chemistry" / name)

    lines = (BASE / "surface.kin").read_text(encoding="utf-8").splitlines()
    pre = S800 * math.exp(DE / (R * TREF_K))
    changes = []
    n_rx = 0
    for i, line in enumerate(lines):
        s = line.strip()
        if (not s or s.startswith("!") or s.startswith("SITE") or s.startswith("END")
                or s.startswith("MATERIAL") or s.startswith("REACTIONS") or s == "STICK"):
            continue
        if not (re.match(r"^[A-Za-z0-9()]+.*=>", s) and
                re.search(r"\s[-+0-9.eE]+\s+[-+0-9.eE]+\s+[-+0-9.eE]+\s*$", s)):
            continue
        p, sp1, A, sp2, beta, sp3, E, trail = split_rx(line)
        A2 = A * pre
        E2 = E + DE
        special = ""
        if s.startswith("CO2(s) => CO2 + NI(s)"):
            A2 *= F_CO2DES
            special = "CO2_desorption_extra_factor"
        elif s.startswith("H2O(s) => H2O + NI(s)"):
            A2 *= F_H2O_REF * math.exp(DE_H2O / (R * TREF_K))
            E2 += DE_H2O
            special = "H2O_desorption_extra_T_factor"
        lines[i] = f"{p}{sp1}{A2:.12g}{sp2}{beta}{sp3}{E2:.12g}{trail}"
        changes.append(dict(
            line_index=i + 1, reaction=s, original_A=A, original_beta=beta, original_Ea_J_mol=E,
            modified_A=A2, modified_beta=beta, modified_Ea_J_mol=E2, special_scaling=special,
            global_multiplier_at_600C=S800 * math.exp(-DE / R * (1 / 873 - 1 / TREF_K)),
            global_multiplier_at_700C=S800 * math.exp(-DE / R * (1 / 973 - 1 / TREF_K)),
            global_multiplier_at_800C=S800,
        ))
        n_rx += 1
    (CAND / "chemistry/surface.kin").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with (HERE / "parameter_changes.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(changes[0].keys()))
        w.writeheader()
        w.writerows(changes)

    meta = dict(
        candidate="delgado_Tfit_measured_area",
        status="EMPIRICAL_MEASURED_AREA_FIT_FBR_CALIBRATED_PBR_HOLDOUT_FAILED",
        base_candidate="delgado (reconciled author machine source, 52 reactions, 14 site species)",
        base_surface_sha256=sha(BASE / "surface.kin"),
        modified_surface_sha256=sha(CAND / "chemistry/surface.kin"),
        reaction_count_modified=n_rx,
        area_basis=dict(
            measured_area_per_g_m2=0.1524,
            fbr_catalyst_mass_g=486.0,
            fbr_area_m2=MEASURED_AREA_M2,
            pbr_catalyst_mass_g=7.0,
            pbr_area_m2=1.0668,
            prior_fitted_area_m2=FIT_AREA_M2,
            prior_to_measured_area_ratio=AREA_RATIO,
            note="Measured chemisorption area fixed in both FBR and PBR; no fitted effective area.",
        ),
        parameters=dict(
            reference_temperature_K=TREF_K,
            s800=S800,
            global_activation_shift_J_mol=DE,
            CO2_desorption_multiplier=F_CO2DES,
            H2O_desorption_factor_at_Tref=F_H2O_REF,
            H2O_desorption_activation_shift_J_mol=DE_H2O,
            R_J_mol_K=R,
        ),
        equations=dict(
            global_scale="s(T)=s800*exp[-dE/R*(1/T-1/1073 K)]; applied to all 52 reaction lines including STICK",
            CO2_desorption="A_modified = A_global * f_CO2des",
            H2O_desorption="A_modified = A_global*f_H2O_ref*exp[dE_H2O/(R*1073)]; Ea_modified=Ea_global+dE_H2O; factor(T)=f_H2O_ref*exp[-dE_H2O/R*(1/T-1/1073 K)]",
        ),
        fitting_targets="Yu et al. (2025) preheated FBR CH4/CO2/H2CO at 600, 700 and 800 C (simulation set-points 873, 973 and 1073 K) at 0.1 and 0.2 m/s, with measured area 74.0664 m2 fixed; PBR at measured area 1.0668 m2 is a holdout.",
        limitations=[
            "Empirical effective kinetic scaling, not a newly measured elementary mechanism.",
            "s800=0.0226621 is the uniform-rate equivalent of the earlier fitted-area FBR calibration divided by the 42.970882 area ratio; FBR results are unchanged when measured area replaces fitted area.",
            "CO2 and H2O desorption-only prefactors change those surface equilibria; base Delgado mechanism provenance remains the author machine source.",
            "Global activation shift is an effective temperature-light-off parameter (~315 kJ/mol), not an elementary barrier.",
            "Measured-area PBR holdout fails: 53.69/67.95% (0 C flow reference) or 55.96/69.74% (25 C reference) CH4/CO2 vs Yu approximate ~97%, so one intrinsic kinetic set at measured area does not reproduce both FBR and PBR under the current reactors.",
        ],
        justification=dict(
            base_mechanism="Herrera Delgado et al. (2015), Catalysts 5, 871-904, doi:10.3390/catal5020871; recommended as gold-standard DRM Ni mechanism in docs/kineticsReport.md lines 64-85, 198-237, 1739-1742",
            global_temperature_scaling="Delgado et al. sensitivity sections 5.1-5.4 identify methane adsorption/desorption and dehydrogenation as rate-determining/highly sensitive; the uniform Arrhenius shift is an empirical temperature-light-off correction, not a published elementary barrier",
            CO2_desorption="Delgado et al. sections 5.1 and 5.4 identify CO2 adsorption/desorption (R7-R8) as sensitive; docs/kineticsReport.md lines 212 and 1667 list this pair and the 25.9 kJ/mol CO2* desorption energy; prefactor magnitude is fitted",
            H2O_desorption="Delgado et al. sections 5.2 and 5.4 identify H2O adsorption/desorption (R5-R6) as sensitive; docs/kineticsReport.md lines 211-212 list this pair; factor and activation shift magnitude are fitted",
            numerical_values_claim="Fitted adjustment magnitudes are calibration results, not values reported in Delgado et al. (2015) or docs/kineticsReport.md",
        ),
        chemistry_files={name: sha(CAND / "chemistry" / name) for name in
                         ("homogeneous.kin", "surface.kin", "thermo.ckt", "transport.tra")},
    )
    (CAND / "CANDIDATE.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("built", CAND, "reactions", n_rx, "s800", S800, "area_ratio", AREA_RATIO)


if __name__ == "__main__":
    main()
