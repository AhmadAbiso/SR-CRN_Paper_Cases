"""Validate the calibrated Delgado candidate against Yu FBR and packed-bed data.

Runs isolated, independently validated cases with the pinned D02 executable:
  - FBR single sPSR at 0.1 m/s, 873/973/1073 K, fixed measured area 74.0664 m2
  - FBR generated bubble-emulsion network at 0.2 m/s, 873/973/1073 K, fixed measured area 74.0664 m2
  - Yu packed bed at 1073.15 K, 7 g catalyst, fixed measured area 1.0668 m2,
    for both unresolved flow-reference temperatures (273.15 and 298.15 K)

All cases use candidate_delgado_Tfit_measured_area/chemistry and are written to a fresh
timestamped campaign directory with independent validation checks.
"""
from __future__ import annotations

import csv
import json
import math
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
P4 = HERE.parents[1]
ROOT = P4.parents[1]
sys.path.insert(0, str(P4 / "_rerun/_final"))
from runner_final import run_attempt  # noqa: E402
from validator_final import validate_case  # noqa: E402
from paper4_core import hash_file, parse_summary, boundary_streams, parse_kinetics_xml  # noqa: E402

EXE = P4 / "07_reports/area_reassessment_20261026/campaign_20261026_031111/NetSMOKEpp.exe"
EXE_SHA = "D02AB35134481AA4FC9D57F2C2F93F97A9B6DF2A8728486483386F6F27B9E7D5"
CHEM = HERE / "candidate_delgado_Tfit_measured_area/chemistry"
FIT_AREA_M2 = 486.0 * 0.1524  # fixed measured FBR area 74.0664 m2
CATALYST_MASS_KG = 0.486
MEASURED_AREA_PER_G = 0.1524
PBR_CATALYST_MASS_G = 7.0
PBR_AREA_M2 = MEASURED_AREA_PER_G * PBR_CATALYST_MASS_G  # 1.0668 m2

FBR_TARGET = {
    (873, 0.1): (0.0, 0.0, None),
    (973, 0.1): (2.810218978, 6.131386861, 0.41),
    (1073, 0.1): (41.89781022, 56.45985401, 0.67),
    (873, 0.2): (0.0, 0.0, None),
    (973, 0.2): (1.762589928, 2.517985612, 0.37),
    (1073, 0.2): (21.15107914, 32.98561151, 0.71),
}
PBR_TARGET = dict(X_CH4_pct=97.0, X_CO2_pct=97.0, H2_CO=0.96,
                  note="Yu et al. text approximate values: ~97% CH4/CO2, H2/CO~0.96")


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8-sig", errors="replace")


def write_csv(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)


def metrics(wd: Path) -> dict:
    ss = parse_summary(wd / "output/StreamSummary.out")
    ins, outs = boundary_streams(wd)
    def flux(ids, sp):
        return sum(x["mf"] * x["w"][sp] for x in ss["rows"] if x["id"] in ids)
    xch4 = 100.0 * (1.0 - flux(outs, "CH4") / flux(ins, "CH4"))
    xco2 = 100.0 * (1.0 - flux(outs, "CO2") / flux(ins, "CO2"))
    mw = parse_kinetics_xml(wd / "kinetics/kinetics.xml")["mw"]
    co = flux(outs, "CO") / mw["CO"]
    h2co = (flux(outs, "H2") / mw["H2"]) / co if co > 0 else None
    return dict(X_CH4_pct=xch4, X_CO2_pct=xco2, H2_CO=h2co)


def main() -> None:
    stamp = datetime.now(ZoneInfo("Asia/Shanghai")).strftime("%Y%m%d_%H%M%S")
    camp = HERE / ("validation_campaign_" + stamp)
    camp.mkdir(parents=True)
    exe = camp / "NetSMOKEpp.exe"
    shutil.copy2(EXE, exe)
    assert hash_file(exe) == EXE_SHA
    rows, checks_all = [], []
    rn = P4 / "03_experimental_validation_section_3_3/05_yu_condition_rebuild_2026_09_01/rn_complexity"
    psr_tpl = read(rn / "spsr_a11_6/inputRN.dic")
    net_tpl = read(rn / "gen_u02_nb5_a11_6/inputCatalyticFBR.dic")
    sys.path.insert(0, str(P4 / "03_experimental_validation_section_3_3/02_velocity_and_network_resolution/s10_yu_baseline"))
    import yu_pbr  # noqa: E402
    # molecular weights from the existing Delgado candidate kinetics
    mw_xml = P4 / "07_reports/chemisorption_impact_20261223/campaign_20261223_174802/attempts/rec_0014_delgado_psr_T1073_u01_measured_att1/kinetics/kinetics.xml"
    pbr_mw = yu_pbr.read_molecular_weights(mw_xml)

    def run_case(identifier: str, primary: str, inp: str, workflow: str, metadata: dict) -> None:
        wd = camp / "attempts" / (identifier + "_att1")
        wd.mkdir(parents=True)
        shutil.copytree(CHEM, wd / "chemistry")
        (wd / primary).write_text(inp, encoding="utf-8")
        r = run_attempt(wd, exe, identifier, identifier, timeout=120, workflow=workflow, primary_input=primary)
        log = read(wd / "run.log") if (wd / "run.log").exists() else ""
        checks, verdict = validate_case(wd, EXE_SHA, r["start_iso"], r["exe_sha_before"], r["exit_code"], log_text=log)
        for name, status, value, tolerance, evidence in checks:
            checks_all.append(dict(run_id=identifier, check=name, status=status, value=value,
                                   tolerance=tolerance, evidence=evidence))
        rec = dict(run_id=identifier, workflow=workflow, primary_input=primary,
                   verdict=verdict, failing_checks=";".join(c[0] for c in checks if c[1] != "PASS"),
                   exit_code=r["exit_code"], elapsed_s=r["elapsed_s"], workdir=str(wd.relative_to(camp)),
                   exe_sha256=EXE_SHA)
        rec.update(metadata)
        if "temperature_K" in rec:
            rec["temperature_C"] = rec["temperature_K"] - 273.15
        if "flow_reference_temperature_K" in rec:
            rec["flow_reference_temperature_C"] = rec["flow_reference_temperature_K"] - 273.15
        if verdict == "PASS":
            rec.update(metrics(wd))
        else:
            rec.update(X_CH4_pct=None, X_CO2_pct=None, H2_CO=None)
        rows.append(rec)
        print("CASE", {k: rec.get(k) for k in ("run_id", "verdict", "X_CH4_pct", "X_CO2_pct", "H2_CO", "elapsed_s")}, flush=True)

    # FBR single sPSR 0.1 m/s
    for T in (873, 973, 1073):
        inp = re.sub(r"1073\s*K", f"{T} K", psr_tpl)
        inp = re.sub(r"(Catalytic_area\s+)\S+", lambda m: m[1] + format(FIT_AREA_M2, ".17g"), inp)
        run_case(f"fbr_psr_T{T}_u01", "inputRN.dic", inp, "MANUAL_RN", dict(
            family="FBR_sPSR", temperature_K=T, superficial_velocity_m_s=0.1, kind="sPSR",
            area_m2=FIT_AREA_M2, target_note="Yu preheated 6-observation dataset; fixed measured chemisorption area 74.0664 m2 (0.1524 m2/g x 486 g)"))
    # FBR generated network at 0.2 m/s
    for T in (873, 973, 1073):
        inp = re.sub(r"1073\s*K", f"{T} K", net_tpl)
        mass = float(re.search(r"@CatalystMass\s+(\S+)", inp)[1])
        inp = re.sub(r"(@ActiveAreaPerMass\s+)\S+", lambda m: m[1] + format(FIT_AREA_M2 / mass, ".17g"), inp)
        run_case(f"fbr_network_T{T}_u02", "inputCatalyticFBR.dic", inp, "FBR_GENERATED", dict(
            family="FBR_generated_network", temperature_K=T, superficial_velocity_m_s=0.2, kind="generated_network",
            area_m2=FIT_AREA_M2, target_note="Yu preheated 0.2 m/s; validation velocity response; fixed measured area 74.0664 m2"))
    # PBR validation at measured chemisorption area, both flow reference temperatures
    for refT in (273.15, 298.15):
        inp = yu_pbr.render_input(refT, pbr_mw)
        p = yu_pbr.derive(refT, pbr_mw)
        inp = re.sub(r"(Cross_section_over_2p\s+)\S+",
                     lambda m: m[1] + format(p["bed_volume_m3"] / PBR_AREA_M2, ".17g"), inp)
        tag = str(refT).replace(".", "p")
        run_case(f"pbr_T1073_ref{tag}", "inputRN.dic", inp, "MANUAL_RN", dict(
            family="Yu_packed_bed", temperature_K=1073.15, superficial_velocity_m_s=None, kind="packed_bed_PFR",
            area_m2=PBR_AREA_M2, flow_reference_temperature_K=refT,
            mass_flow_kg_s=p["mass_flow_kg_s"], catalyst_mass_g=PBR_CATALYST_MASS_G,
            target_note="Yu text approximate: X_CH4~X_CO2~97%, H2/CO~0.96 at 800 C PBR"))

    # Build comparison table against targets
    comp = []
    for r in rows:
        if r["verdict"] != "PASS":
            continue
        if r["family"] in ("FBR_sPSR", "FBR_generated_network"):
            t = FBR_TARGET[(r["temperature_K"], r["superficial_velocity_m_s"])]
            comp.append(dict(run_id=r["run_id"], family=r["family"], T_C=r["temperature_C"], T_K=r["temperature_K"],
                             u_m_s=r["superficial_velocity_m_s"], area_m2=r["area_m2"],
                             CH4_model_pct=r["X_CH4_pct"], CH4_target_pct=t[0],
                             CH4_error_pp=r["X_CH4_pct"] - t[0],
                             CO2_model_pct=r["X_CO2_pct"], CO2_target_pct=t[1],
                             CO2_error_pp=r["X_CO2_pct"] - t[1],
                             H2CO_model=r["H2_CO"], H2CO_target=t[2],
                             H2CO_error=(None if t[2] is None or r["H2_CO"] is None else r["H2_CO"] - t[2])))
        else:
            comp.append(dict(run_id=r["run_id"], family=r["family"], T_C=r["temperature_C"], T_K=r["temperature_K"],
                             u_m_s="PBR_ref" + str(r["flow_reference_temperature_K"]), area_m2=r["area_m2"],
                             CH4_model_pct=r["X_CH4_pct"], CH4_target_pct=PBR_TARGET["X_CH4_pct"],
                             CH4_error_pp=r["X_CH4_pct"] - PBR_TARGET["X_CH4_pct"],
                             CO2_model_pct=r["X_CO2_pct"], CO2_target_pct=PBR_TARGET["X_CO2_pct"],
                             CO2_error_pp=r["X_CO2_pct"] - PBR_TARGET["X_CO2_pct"],
                             H2CO_model=r["H2_CO"], H2CO_target=PBR_TARGET["H2_CO"],
                             H2CO_error=(None if r["H2_CO"] is None else r["H2_CO"] - PBR_TARGET["H2_CO"])))
    write_csv(camp / "validation_results.csv", rows)
    write_csv(camp / "validation_checks.csv", checks_all)
    write_csv(camp / "comparison_to_yu.csv", comp)
    summary = dict(runs=len(rows), exe_sha256=EXE_SHA,
                   statuses={v: sum(r["verdict"] == v for r in rows) for v in sorted({r["verdict"] for r in rows})},
                   checks_total=len(checks_all),
                   checks_pass=sum(c["status"] == "PASS" for c in checks_all))
    (camp / "COMPLETE.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("COMPLETE", summary, camp, flush=True)


if __name__ == "__main__":
    main()
