from __future__ import annotations
import csv, math, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
P4 = ROOT / "validation/paper4"
sys.path.insert(0, str(P4 / "03_experimental_validation_section_3_3/02_velocity_and_network_resolution/s10_yu_baseline"))
import yu_pbr

MW_XML = P4 / "07_reports/chemisorption_impact_20261223/campaign_20261223_174802/attempts/rec_0014_delgado_psr_T1073_u01_measured_att1/kinetics/kinetics.xml"
MW = yu_pbr.read_molecular_weights(MW_XML)
FBR_INPUT = P4 / "03_experimental_validation_section_3_3/05_yu_condition_rebuild_2026_09_01/rn_complexity/spsr_a11_6/inputRN.dic"
GENERATOR_INPUT = P4 / "03_experimental_validation_section_3_3/05_yu_condition_rebuild_2026_09_01/rn_complexity/gen_u02_nb5_a11_6/inputCatalyticFBR.dic"

def val(pattern, text):
    m = re.search(pattern, text)
    if not m:
        raise ValueError(pattern)
    return float(m.group(1))

fbr_text = FBR_INPUT.read_text(encoding="utf-8-sig")
gen_text = GENERATOR_INPUT.read_text(encoding="utf-8-sig")
fbr_mdot = val(r"MassFlowRate\s+([\d.eE+-]+)\s*kg/s", fbr_text)
fbr_d = val(r"@BedDiameter\s+([\d.eE+-]+)\s*m", gen_text)
fbr_h = val(r"@BedHeight\s+([\d.eE+-]+)\s*m", gen_text)
fbr_mass = val(r"@CatalystMass\s+([\d.eE+-]+)\s*kg", gen_text)
fbr_mdot02 = val(r"@MassFlowRateGas\s+([\d.eE+-]+)\s*g/s", gen_text) * 1e-3
fbr_tau_model = val(r"ResidenceTime\s+([\d.eE+-]+)\s*s", fbr_text)
fbr_T = val(r"Temperature\s+([\d.eE+-]+)\s*K", fbr_text)
# feed CH4:CO2:N2 = 1:1:8, MW from the same kinetic file
mw_mix = 0.1 * MW["CH4"] + 0.1 * MW["CO2"] + 0.8 * MW["N2"]
rho_fbr = 101325.0 * mw_mix / (8314.462618 * fbr_T)
fbr_area = math.pi * fbr_d ** 2 / 4.0
fbr_volume = fbr_area * fbr_h

rows = []
def add(case, T_C, mdot, mass, area, vol, mw, tau_model=None, note=""):
    rho = 101325.0 * mw / (8314.462618 * (T_C + 273.15))
    Q = mdot / rho
    rows.append(dict(
        case=case, T_C=T_C, mass_flow_kg_s=mdot, catalyst_mass_kg=mass,
        cross_section_m2=area, bed_volume_m3=vol,
        superficial_velocity_m_s=Q / area,
        space_time_Vbed_over_Q_s=vol / Q,
        catalyst_W_over_F_kgcat_s_per_kg=mass / mdot,
        model_residence_time_s="" if tau_model is None else tau_model,
        note=note,
    ))

add("FBR single sPSR 0.1 m/s", fbr_T - 273.15, fbr_mdot, fbr_mass, fbr_area, fbr_volume, mw_mix, fbr_tau_model,
    "PSR input ResidenceTime=1.0 s; empty-bed V/Q=2.0 s (voidage 0.5 gives void residence 1.0 s)")
add("FBR generated network 0.2 m/s", fbr_T - 273.15, fbr_mdot02, fbr_mass, fbr_area, fbr_volume, mw_mix, None,
    "total flow twice the 0.1 m/s case; bubble path carries excess flow")
for ref in (273.15, 298.15):
    p = yu_pbr.derive(ref, MW)
    add(f"PBR ref {ref - 273.15:.2f} C", 1073.15 - 273.15, p["mass_flow_kg_s"], p["catalyst_mass_kg"],
        p["cross_section_m2"], p["bed_volume_m3"], p["mixture_MW_kg_kmol"], None,
        "PFR model uses empty V/Q; packed-bed voidage not separately input")

out = Path(__file__).with_name("space_time_velocity_check.csv")
with out.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(out)
for r in rows:
    print(r["case"], "u=", round(r["superficial_velocity_m_s"], 5), "tau_empty=", round(r["space_time_Vbed_over_Q_s"], 4),
          "W/F=", round(r["catalyst_W_over_F_kgcat_s_per_kg"], 1), "model_tau=", r["model_residence_time_s"])
