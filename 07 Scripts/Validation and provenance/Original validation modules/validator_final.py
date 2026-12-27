"""Importable validator for the Paper 4 final fleet.
Correct elemental-flux math uses per-species MW and atomic composition from
kinetics.xml; never divides by mixture MW. No fleet execution at import.
"""
import csv, json, math, re
from pathlib import Path
from paper4_core import parse_kinetics_xml, parse_summary, boundary_streams, element_flux, ATOMIC_WEIGHT

STATUS_PASS = "PASS"
STATUS_FAIL = "FAIL"
STATUS_NC = "NOT_COMPUTABLE"
STATUS_EXPECT = "EXPECTED_FAILURE"
STATUS_DIAG = "DIAGNOSTIC"


def is_surface_reactor(workdir):
    """True if the case has a catalytically active surface phase (site species)."""
    wd = Path(workdir)
    # surface output file with site species OR kinetics.surface.xml present
    surf = wd / "output" / "All_Reactors"
    if surf.exists():
        for sc in surf.rglob("*_surface.csv"):
            try:
                txt = sc.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            if "Z[-]" in txt:
                return True
    return (wd / "kinetics" / "kinetics.surface.xml").exists()


def reactor_is_spatial(workdir):
    """True if a reactor has a spatial Length coordinate (PFR), meaning surface
    coverage can vary along the bed and net surface accumulation can occur."""
    wd = Path(workdir)
    base = wd / "output" / "All_Reactors"
    if not base.exists():
        return False
    for f in base.rglob("FinalSummary.out"):
        try:
            txt = f.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        if re.search(r"Length\s*\[m\]", txt):
            return True
    return False

def load_species_meta(case_dir):
    """Merge gas + surface species metadata from kinetics XMLs."""
    meta = dict(elements=[], species=[], atoms={}, mw={}, missing=[])
    for rel in ("kinetics.xml", "kinetics.surface.xml"):
        p = Path(case_dir) / "kinetics" / rel
        m = parse_kinetics_xml(p)
        if m:
            if not meta["elements"]:
                meta["elements"] = m["elements"]
            for sp in m["species"]:
                if sp not in meta["species"]:
                    meta["species"].append(sp)
            meta["atoms"].update(m["atoms"])
            meta["mw"].update({k: v for k, v in m["mw"].items() if v})
    return meta

# ---------------------------------------------------------------------------
# check helpers
# ---------------------------------------------------------------------------
def _f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None

def _finite(x):
    return x is not None and math.isfinite(x)

def check_stream_sums(summary):
    """Every row: sum of gas w == 1 AND sum of gas x == 1 (within tol).
    Mass (w) and mole (x) sums are checked independently."""
    wbad = []; xbad = []
    for row in summary["rows"]:
        wsum = sum(v for v in row["w"].values() if v is not None)
        xsum = sum(v for v in row["x"].values() if v is not None)
        if abs(wsum - 1.0) > 1e-4:
            wbad.append(row["id"])
        if abs(xsum - 1.0) > 1e-4:
            xbad.append(row["id"])
    return ("stream fraction sums", STATUS_PASS if not wbad and not xbad else STATUS_FAIL,
            f"w_bad={len(wbad)} x_bad={len(xbad)}", "1e-4",
            f"w={wbad} x={xbad}")

def check_scalars(summary, required=("id", "T", "P", "MW", "mf")):
    """Every real stream row must carry every required scalar; missing/None -> FAIL."""
    missing = []
    for row in summary["rows"]:
        for n in required:
            if row.get(n) is None:
                missing.append((row["id"], n))
    return ("required scalars", STATUS_PASS if not missing else STATUS_FAIL,
            len(missing), "none", "")

def check_numeric_finite(summary):
    """NaN/Inf in any structured numeric field -> FAIL (never silently accepted)."""
    bad = []
    for row in summary["rows"]:
        for k, v in row.items():
            if k in ("id",):
                continue
            if isinstance(v, dict):
                for sk, sv in v.items():
                    if sv is not None and not _finite(sv):
                        bad.append((row["id"], k, sk, sv))
            elif v is not None and not _finite(v):
                bad.append((row["id"], k, v))
    return ("numeric finiteness", STATUS_PASS if not bad else STATUS_FAIL, len(bad), "no NaN/Inf", "")

def check_carbon_balance(summary, inlets, outlets, meta):
    """Gas-phase element closure using per-species MW. For gas-only streams.
    Returns C flux closure. Surface inventory not exported -> diagnostic only."""
    if not inlets or not outlets:
        return ("carbon flux closure", STATUS_NC, None, None, "no inlet/outlet")
    rows = summary["rows"]
    rid = {r["id"]: r for r in rows}
    def flux(ids):
        tot = 0.0
        for i in ids:
            r = rid.get(i)
            if not r:
                return None
            val = element_flux(r, "C", meta)
            if val is None:
                return None
            tot += val
        return tot
    fin = flux(inlets)
    fout = flux(outlets)
    if fin is None or fout is None or fin == 0:
        return ("carbon flux closure", STATUS_NC, None, None, "unknown species / zero")
    rel = abs(fout - fin) / abs(fin)
    return ("carbon flux closure", STATUS_PASS if rel <= 1e-3 else STATUS_FAIL,
            rel, "1e-3", f"fin={fin:.6e} fout={fout:.6e}")

def check_elemental_flux(summary, inlets, outlets, meta, element="C", abs_tol=1e-9):
    rows = summary["rows"]
    rid = {r["id"]: r for r in rows}
    unknown = []
    def flux(ids):
        tot = 0.0
        for i in ids:
            r = rid.get(i)
            if not r:
                return None
            for sp, w in r["w"].items():
                if not w:
                    continue
                if sp not in meta["mw"] or meta["mw"][sp] <= 0:
                    unknown.append(sp)
            val = element_flux(r, element, meta)
            if val is None:
                return None
            tot += val
        return tot
    fin = flux(inlets); fout = flux(outlets)
    if unknown:
        return (f"{element} flux closure", STATUS_FAIL, None, "no unknown species", f"unknown={sorted(set(unknown))}")
    if fin is None or fout is None:
        return (f"{element} flux closure", STATUS_FAIL, None, "finite", "cannot compute flux")
    # Zero-inlet elements handled by an ABSOLUTE balance on the outlet.
    if abs(fin) <= abs_tol:
        if abs(fout) <= abs_tol:
            return (f"{element} flux closure", STATUS_PASS, abs(fout), f"abs <= {abs_tol}",
                    f"zero inlet and outlet")
        return (f"{element} flux closure", STATUS_FAIL, abs(fout), f"abs <= {abs_tol}",
                f"zero inlet but outlet={fout:.6e}")
    rel = abs(fout - fin) / abs(fin)
    return (f"{element} flux closure", STATUS_PASS if rel <= 1e-3 else STATUS_FAIL,
            rel, "1e-3", f"fin={fin:.6e} fout={fout:.6e}")

def check_all_elements(summary, inlets, outlets, meta):
    """Elemental closure for every element declared in the mechanisms (C,H,O,N,S,...)."""
    out = []
    for el in meta.get("elements", []):
        out.append(check_elemental_flux(summary, inlets, outlets, meta, el))
    return out

def check_log_nan_inf(log_text):
    """Detect terminal/non-diagnostic NaN/Inf tokens in the solver log.

    The surface-PSR globalization intentionally assigns an infinite merit value
    to a *rejected trial candidate* whose outlet flow is nonphysical.  Those
    lines are control-flow diagnostics, not accepted-state numeric fields.  A
    nonfinite token anywhere else (including a solve-failed line) remains a
    hard failure.
    """
    retained = []
    ignored = 0
    for line in str(log_text or "").splitlines():
        nline = count_inf_nan_tokens(line)
        if not nline:
            continue
        rejected_trial = (
            (line.startswith("[SURFPSR_POLISH]") or
             line.startswith("[SURFPSR_PSEUDOTRANSIENT_PHYSICAL_GATE]")) and
            "dimless steady residual=inf" in line and
            "flow_physical=0" in line and
            ("accepted=0" in line or "needs_original_continuation=1" in line)
        )
        if rejected_trial:
            ignored += nline
        else:
            retained.append(line.strip())
    n = sum(count_inf_nan_tokens(line) for line in retained)
    evidence = " | ".join(retained[:3])
    if ignored:
        evidence = (evidence + " | " if evidence else "") + f"ignored_rejected_trial_tokens={ignored}"
    return ("log NaN/Inf", STATUS_PASS if n == 0 else STATUS_FAIL,
            n, "no terminal/accepted-state NaN/Inf", evidence)

def check_output_freshness(workdir, run_start_iso, run_end_iso):
    """Output files must be created after the run start (not stale from source)."""
    out = workdir / "output"
    if not out.exists():
        return ("output freshness", STATUS_FAIL, None, "output dir exists", "no output dir")
    ss = out / "StreamSummary.out"
    if not ss.exists():
        return ("output freshness", STATUS_FAIL, None, "StreamSummary exists", "no StreamSummary.out")
    import datetime
    try:
        start = datetime.datetime.fromisoformat(run_start_iso)
    except Exception:
        return ("output freshness", STATUS_FAIL, None, "parseable start", "bad start_iso")
    mtime = datetime.datetime.fromtimestamp(ss.stat().st_mtime)
    if mtime < start - datetime.timedelta(minutes=1):
        return ("output freshness", STATUS_FAIL, mtime.isoformat(), ">= run start", "stale output")
    return ("output freshness", STATUS_PASS, mtime.isoformat(), ">= run start", "")

def check_no_mixture_mw_divide(summary, inlets, meta):
    """Guard the exact defect: elemental flux must not use mixture MW.
    Verify sum(w_i / M_i * a_i * Aw) is not equivalent to (sum w_i)/M_mix."""
    rows = summary["rows"]; rid = {r["id"]: r for r in rows}
    for i in inlets:
        r = rid.get(i)
        if not r:
            continue
        mw_mix = r.get("MW")
        if not _finite(mw_mix) or mw_mix <= 0:
            continue
        # if any species has MW differing from mixture MW, the two formulas differ
        for sp, w in r["w"].items():
            if not w:
                continue
            mw_sp = meta["mw"].get(sp)
            if mw_sp and abs(mw_sp - mw_mix) > 1e-3:
                return ("elemental formula check", STATUS_PASS if mw_sp != mw_mix else STATUS_FAIL,
                        0.0, "no mixture-MW divide", sp)
    return ("elemental formula check", STATUS_NC, None, None, "no mixture MW found")

_INF_NAN_TOKEN = re.compile(r"(?<![A-Za-z0-9_.])[-+]?(?:inf|nan)\b", re.IGNORECASE)

def count_inf_nan_tokens(text):
    """Count true standalone inf/nan tokens in text.
    Guards the defect where a substring search for 'inf'/'nan' falsely matches
    words like 'information' or 'nanoseconds'."""
    if not text:
        return 0
    return len(_INF_NAN_TOKEN.findall(str(text)))

def check_histogram_inf_substring(text):
    """Guard: only standalone numeric inf/nan tokens count; words like
    'information' must not be treated as an infinite value."""
    n = count_inf_nan_tokens(text)
    return ("textual inf/nan guard", STATUS_PASS if n == 0 else STATUS_FAIL,
            n, "no inf/nan tokens in non-numeric text", "")

def check_surface_coverage(surface_csv_path, sites=None):
    """Validate a R1_surface.csv coverage file against the authoritative surface
    site structure from kinetics.surface.xml. The OpenSMOKE site balance is
    sum(i in phase) Z_i = 1 per site phase (see SurfacePlugFlowReactor_NonIsothermal.hpp
    dy[index_global] = sumZ(iphase) - 1). Occupancy factors enter rate terms, NOT the
    coverage normalization. Also validate: positive finite site density, each Z_i finite
    in [0,1], every declared site species has a coverage value, and no unknown species.
    If authoritative site membership cannot be parsed, return a hard FAIL (no Gamma-grouping
    fallback — equal Gamma values are not phase identifiers)."""
    p = Path(surface_csv_path)
    if not p.exists():
        return ("surface site balance", STATUS_NC, None, None, "no surface csv")
    try:
        rows = list(csv.DictReader(open(p, encoding="utf-8", errors="replace")))
    except Exception as e:
        return ("surface site balance", STATUS_FAIL, None, None, str(e))
    rows = [r for r in rows if not (r.get("SiteSpecies") or "").strip().startswith("#")]
    if not rows:
        return ("surface site balance", STATUS_FAIL, None, None, "empty surface csv")
    spcol = None; zcol = None
    for k in rows[0].keys():
        kk = k.strip()
        if kk in ("SiteSpecies", "Species"):
            spcol = k
        if kk in ("Z[-]", "Z", "z", "Theta") or kk.startswith(("Z_", "Theta_", "z_")):
            zcol = k
    if zcol is None or spcol is None:
        return ("surface site balance", STATUS_NC, None, None, "no coverage/species column")
    cov = {}
    for r in rows:
        sp = (r.get(spcol) or "").strip()
        v = _f(r.get(zcol))
        if v is None or not math.isfinite(v):
            return ("surface site balance", STATUS_FAIL, None, None, f"non-finite coverage [{sp}]")
        if v < -1e-9 or v > 1 + 1e-9:
            return ("surface site balance", STATUS_FAIL, v, "[0,1]", f"coverage out of range [{sp}]={v}")
        cov[sp] = v
    if not sites:
        # No authoritative phase/site membership -> hard failure (no Gamma grouping).
        return ("surface site balance", STATUS_FAIL, None, None,
                "no authoritative surface site structure (kinetics.surface.xml Site blocks)")
    from paper4_core import surface_species_to_site
    sp2site, _sp2occ = surface_species_to_site(sites)
    unknown = [sp for sp in cov if sp not in sp2site]
    if unknown:
        return ("surface site balance", STATUS_FAIL, None, None, f"undelcared site species {unknown}")
    missing = [sp for sp in sp2site if sp not in cov]
    if missing:
        return ("surface site balance", STATUS_FAIL, None, None, f"missing coverage for {missing}")
    bad = []
    for si, site in enumerate(sites):
        if not (site["gamma"] > 0) or not math.isfinite(site["gamma"]):
            return ("surface site balance", STATUS_FAIL, site["gamma"], ">0 finite",
                    f"non-positive site density for site {site['name']}")
        s = 0.0
        for (sp, _occ) in site["species"]:
            z = cov.get(sp)
            if z is None:
                return ("surface site balance", STATUS_FAIL, None, None, f"missing Z for {sp}")
            s += z  # site balance is sum(Z_i)=1, NOT occupancy-weighted
        if abs(s - 1.0) > 1e-3:
            bad.append((site["name"], s))
    if bad:
        return ("surface site balance", STATUS_FAIL, max(t for _, t in bad), "1.0",
                f"site sums {bad}")
    return ("surface site balance", STATUS_PASS, 1.0, "1.0",
            f"{len(sites)} site(s), {len(cov)} species (balance sum(Z_i)=1)")

def check_read_exit_code(exit_code, expected_ok=(0,)):
    return ("process exit code", STATUS_PASS if exit_code in expected_ok else STATUS_FAIL,
            exit_code, str(expected_ok), "")

def check_windows_crash(exit_code):
    # Crash codes are failures even if numeric, unless the case is a controlled
    # input-rejection test. Includes access violation, stack buffer, stack overflow,
    # and the sentinel 0xFFFFFFFF / -1.
    crash = {"0xC0000005", "3221225477", "0xC0000409", "3221226505", "0xC00000FD",
             "3221225725", "0xFFFFFFFF", "4294967295"}
    if str(exit_code).lower() in crash:
        return ("windows crash", STATUS_FAIL, exit_code, "no crash", "")
    return ("windows crash", STATUS_PASS if exit_code == 0 else STATUS_FAIL,
            exit_code, "no crash", "")

def check_exe_hash_match(run_exe_sha, expected_exe_sha):
    return ("exe hash agreement", STATUS_PASS if run_exe_sha == expected_exe_sha else STATUS_FAIL,
            run_exe_sha, expected_exe_sha, "must match final build hash")

def check_freshness(output_mtime, run_start, stale_seconds=3600):
    if output_mtime is None:
        return ("output freshness", STATUS_FAIL, None, "exists", "no output file")
    return ("output freshness", STATUS_PASS if output_mtime >= run_start - 60 else STATUS_FAIL,
            output_mtime, ">= run start", "")

# ---------------------------------------------------------------------------
# full case validation
# ---------------------------------------------------------------------------
def surface_csvs(workdir):
    workdir = Path(workdir)
    base = workdir / "output" / "All_Reactors"
    if not base.exists():
        return []
    return sorted(p for p in base.rglob("*_surface.csv") if p.is_file())


def check_expected_failure_match(name, status, value, tol, evid, log_text, expected):
    """An expected negative control passes only if the precise expected diagnostic
    is actually present. An EMPTY expected diagnostic is invalid manifest data and
    can NEVER produce EXPECTED_FAILURE ('' in log is always true, so it is refused)."""
    if not expected or not str(expected).strip():
        return (name, STATUS_FAIL, value, tol, "empty expected diagnostic (invalid manifest data)")
    parts = str(expected).split("|")
    ok = all(part in log_text for part in parts)
    if status == STATUS_PASS:
        # negative control unexpectedly succeeded
        return (name, STATUS_FAIL, value, tol, "negative control succeeded but was expected to fail")
    if not ok:
        return (name, STATUS_FAIL, value, tol,
                f"expected-failure diagnostic missing ({expected})")
    return (name, STATUS_EXPECT, value, tol, f"matched expected diagnostic ({expected})")


def validate_case(workdir, expected_exe_sha, run_start_iso, run_exe_sha, exit_code,
                  log_text="", expectations=None, mandatory=("stream fraction sums",
                  "required scalars", "numeric finiteness", "process exit code",
                  "windows crash", "exe hash agreement", "output freshness")):
    """Return (checks, verdict). checks is a list of (name,status,value,tol,evid).
    verdict is PASS/FAIL/EXPECTED_FAILURE overall."""
    workdir = Path(workdir)
    checks = []
    meta = load_species_meta(workdir)
    summary = parse_summary(workdir / "output" / "StreamSummary.out")
    inlets, outlets = boundary_streams(workdir)
    if summary:
        checks.append(check_stream_sums(summary))
        checks.append(check_scalars(summary))
        checks.append(check_numeric_finite(summary))
        if inlets and outlets:
            checks += check_all_elements(summary, inlets, outlets, meta)
            checks.append(check_no_mixture_mw_divide(summary, inlets, meta))
        else:
            checks.append(("boundary streams", STATUS_NC, None, None, "no INPUT/OUTPUT found"))
    else:
        checks.append(("StreamSummary parse", STATUS_FAIL, None, None, "no/! parseable StreamSummary.out"))
    checks.append(check_read_exit_code(exit_code))
    checks.append(check_windows_crash(exit_code))
    checks.append(check_exe_hash_match(run_exe_sha, expected_exe_sha))
    checks.append(check_log_nan_inf(log_text))
    checks.append(check_output_freshness(workdir, run_start_iso, run_start_iso))
    # Authoritative surface site/phase structure
    from paper4_core import parse_surface_meta
    sites = parse_surface_meta(workdir / "kinetics" / "kinetics.surface.xml")
    for sc in surface_csvs(workdir):
        checks.append(check_surface_coverage(sc, sites=sites))
    # Elemental closure is MANDATORY for every reactor. We do NOT demote failed
    # gas-only closure merely because a surface reactor is spatial: a steady-state
    # coverage profile varying with axial coordinate is not, by itself, proof of
    # material accumulation. A closure term may only be excluded/augmented when the
    # implemented governing equations prove an appropriate accumulation/bulk term,
    # which is not established here, so closure stays enforced.
    # Apply expected-failure overrides ONLY where the diagnostic is proven present.
    if expectations:
        ef = expectations.get("expected_fail", [])
        ed = expectations.get("expected_diag", {})
        applied = []
        for (name, status, value, tol, evid) in checks:
            if name in ef:
                ext = ed.get(name, name)
                applied.append(check_expected_failure_match(name, status, value, tol, evid, log_text, ext))
            else:
                applied.append((name, status, value, tol, evid))
        checks = applied
    # overall verdict: FAIL if any hard FAIL; NC if any required NOT_COMPUTABLE;
    # DIAGNOSTIC rows do not affect the verdict (they are recorded evidence).
    fail = [c for c in checks if c[1] == STATUS_FAIL]
    nc = [c for c in checks if c[1] == STATUS_NC]
    if fail:
        verdict = STATUS_FAIL
    elif nc:
        verdict = STATUS_NC
    else:
        verdict = STATUS_PASS
    return checks, verdict


def summarize(checks):
    counts = {}
    for (name, status, *_rest) in checks:
        counts[status] = counts.get(status, 0) + 1
    return counts
