"""Validates every sealed attempt in the run ledger using validator_final.validate_case.
Writes validation_detail.csv (per check) and validation_summary.csv (per sim).
Exits nonzero if any intended-success case fails or any verdict is unexpected.
"""
import argparse, csv, io, sys
from pathlib import Path
import validator_final as vf

FILE_DIR = Path(__file__).resolve().parent
FINAL_EXE_SHA = "91E5E28CF7B64666AA5F3776E87F76D723D88760316FECB87E97B8918772D00D"

def load_csv(p):
    p = Path(p)
    if not p.exists():
        return []
    return list(csv.DictReader(open(p, encoding="utf-8", errors="replace")))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=FILE_DIR / "simulation_manifest.csv")
    parser.add_argument("--ledger", type=Path, default=FILE_DIR / "run_ledger.csv")
    parser.add_argument("--detail", type=Path, default=FILE_DIR / "validation_detail.csv")
    parser.add_argument("--summary", type=Path, default=FILE_DIR / "validation_summary.csv")
    parser.add_argument("--exe-sha", default=FINAL_EXE_SHA)
    parser.add_argument("--report", type=Path, default=FILE_DIR / "_validate_fleet.txt")
    args = parser.parse_args()
    man_path = args.manifest
    ledger_path = args.ledger
    detail_path = args.detail
    summary_path = args.summary

    manifest = load_csv(man_path)
    ledger = load_csv(ledger_path)
    by_sim = {r["simulation_id"]: r for r in manifest}

    # Choose one terminal attempt per simulation (last sealed row in ledger).
    selected = {}
    for r in ledger:
        sid = r["simulation_id"]
        wd = Path(r["workdir"]) if r["workdir"] else None
        if wd and not wd.is_absolute():
            wd = FILE_DIR / wd
        if wd and (wd / "SEAL_MANIFEST.json").exists():
            selected[sid] = r  # later rows override (resume/retry -> last terminal)

    detail = []
    summary = []
    problems = []
    for sid, r in sorted(selected.items()):
        mrow = by_sim.get(sid, {})
        disposition = mrow.get("disposition", "")
        expected = mrow.get("expected_outcome", "")
        wd = Path(r["workdir"])
        if not wd.is_absolute():
            wd = FILE_DIR / wd
        log_text = ""
        if (wd / "run.log").exists():
            log_text = (wd / "run.log").read_text(encoding="utf-8", errors="replace")
        exit_code_raw = r.get("exit_code")
        try:
            exit_code = int(exit_code_raw)
        except (TypeError, ValueError):
            exit_code = -1
        expectations = None
        if disposition == "RUN_NEGATIVE_TEST":
            expectations = {"expected_fail": ["process exit code", "windows crash"],
                            "expected_diag": {"process exit code": "", "windows crash": ""}}
        try:
            checks, verdict = vf.validate_case(wd, args.exe_sha, r.get("start_iso", ""),
                                               r.get("exe_sha_after", ""), exit_code,
                                               log_text=log_text, expectations=expectations)
        except Exception as e:
            checks = [("validate_case_error", "FAIL", None, None, repr(e))]
            verdict = "FAIL"
        for (name, status, value, tol, evid) in checks:
            detail.append(dict(simulation_id=sid, run_id=r.get("run_id", ""),
                               workdir=r["workdir"], disposition=disposition,
                               expected_outcome=expected, check_name=name, status=status,
                               value=value, tol=tol, evidence=evid, verdict=verdict))
        counts = vf.summarize(checks)
        summary.append(dict(simulation_id=sid, run_id=r.get("run_id", ""), workdir=r["workdir"],
                            disposition=disposition, expected_outcome=expected,
                            classification=r.get("classification", ""), verdict=verdict,
                            pass_count=counts.get("PASS", 0), fail_count=counts.get("FAIL", 0),
                            nc_count=counts.get("NOT_COMPUTABLE", 0),
                            expect_count=counts.get("EXPECTED_FAILURE", 0)))
        # Problem detection
        if expected == "success" and verdict != "PASS":
            problems.append(f"{sid} expected success but verdict={verdict}")
        if expected == "expected_failure" and verdict == "PASS":
            problems.append(f"{sid} expected failure but passed")
        if verdict == "NOT_COMPUTABLE":
            problems.append(f"{sid} verdict NOT_COMPUTABLE")

    # Write outputs
    with open(detail_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(detail[0].keys()) if detail else
                           ["simulation_id", "run_id", "workdir", "disposition", "expected_outcome",
                            "check_name", "status", "value", "tol", "evidence", "verdict"])
        w.writeheader(); w.writerows(detail)
    with open(summary_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()) if summary else
                           ["simulation_id", "run_id", "workdir", "disposition", "expected_outcome",
                            "classification", "verdict", "pass_count", "fail_count", "nc_count",
                            "expect_count"])
        w.writeheader(); w.writerows(summary)

    out = io.StringIO()
    out.write(f"detail_rows={len(detail)} summary_rows={len(summary)}\n")
    pass_v = sum(1 for s in summary if s["verdict"] == "PASS")
    fail_v = sum(1 for s in summary if s["verdict"] == "FAIL")
    nc_v = sum(1 for s in summary if s["verdict"] == "NOT_COMPUTABLE")
    exp_v = sum(1 for s in summary if s["verdict"] == "EXPECTED_FAILURE")
    out.write(f"verdicts PASS={pass_v} FAIL={fail_v} NC={nc_v} EXPECTED={exp_v}\n")
    out.write("problems=" + str(len(problems)) + "\n")
    for p in problems[:50]:
        out.write("  PROBLEM " + p + "\n")
    args.report.write_text(out.getvalue(), encoding="utf-8")
    print(out.getvalue(), end="")
    sys.exit(1 if problems else 0)

if __name__ == "__main__":
    main()
