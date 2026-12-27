"""Paper 4 final-repair core. Importable functions for the runner and validator.
No fleet execution at import time.
"""
import csv, hashlib, math, re, shutil, subprocess, time, uuid
from pathlib import Path

ATOMIC_WEIGHT = {"C": 12.011, "H": 1.008, "O": 15.999, "N": 14.007, "S": 32.06,
                 "AR": 39.948, "Ar": 39.948, "HE": 4.0026, "He": 4.0026,
                 "NE": 20.180, "Ne": 20.180, "Cl": 35.45, "CL": 35.45,
                 "P": 30.974, "SI": 28.085, "Si": 28.085, "FE": 55.845, "Fe": 55.845,
                 "NI": 58.693, "Ni": 58.693, "CU": 63.546, "Cu": 63.546,
                 "CO": 58.933, "Co": 58.933, "NA": 22.990, "Na": 22.990,
                 "K": 39.098, "CA": 40.078, "Ca": 40.078, "MG": 24.305, "Mg": 24.305,
                 "AL": 26.982, "Al": 26.982, "ZR": 91.224, "Zr": 91.224,
                 "SC": 44.956, "Sc": 44.956, "TI": 47.867, "Ti": 47.867}

# ---------------------------------------------------------------------------
# hashing
# ---------------------------------------------------------------------------
def hash_file(p):
    p = Path(p)
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()

def hash_dir_files(d):
    out = {}
    d = Path(d)
    for f in sorted(d.rglob("*")):
        if f.is_file():
            out[str(f.relative_to(d))] = hash_file(f)
    return out

# ---------------------------------------------------------------------------
# kinetics.xml species metadata (authoritative MW + elemental composition)
# ---------------------------------------------------------------------------
def parse_kinetics_xml(xml_path):
    """Return dict(elements=[...], species=[...], atoms={(sp,el):count}, mw={sp:MW}).
    Handles <NamesOfElements>, <NamesOfSpecies>, <AtomicComposition> and the
    molecular weight column of each NASA-coefficients tuple."""
    xml_path = Path(xml_path)
    if not xml_path.exists():
        return None
    try:
        txt = xml_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None
    def block(tag):
        m = re.search(r"<%s>(.*?)</%s>" % (tag, tag), txt, re.S)
        return m.group(1) if m else None
    def nums(s):
        return [float(x) for x in s.split()]
    elements = (block("NamesOfElements") or "").split()
    species = (block("NamesOfSpecies") or "").split()
    atom_lines = (block("AtomicComposition") or "").strip().splitlines()
    atoms = {}
    for i, line in enumerate(atom_lines):
        if i >= len(species):
            break
        vals = nums(line)
        for j, el in enumerate(elements):
            if j < len(vals):
                atoms[(species[i], el)] = vals[j]
    # MW from NASA-coefficients: each species tuple is the NASA-7 coefficients
    # (14 values) + Tmin + Tmax + Tmid + MW. Do not blindly assume 18 tokens per
    # species; validate the tuple structure (each species group has an identical
    # token count) and use the last field of each group as MW.
    mw = {}
    nasa = block("NASA-coefficients")
    if nasa:
        tokens = re.findall(r"[-+]?\d[\d.eE+-]*", nasa)
        n_sp = len(species)
        if n_sp > 0 and len(tokens) > 0:
            per = None
            if len(tokens) % n_sp == 0:
                per = len(tokens) // n_sp
            elif len(tokens) >= n_sp * 18:
                # OpenSMOKE writer emits exactly 18 numbers per species tuple
                per = 18
            if per and per >= 16:  # must include at least coefficients + T + MW
                for i in range(n_sp):
                    chunk = tokens[i * per:(i + 1) * per]
                    if len(chunk) >= per:
                        try:
                            mw[species[i]] = float(chunk[-1])
                        except ValueError:
                            pass
    return dict(elements=elements, species=species, atoms=atoms, mw=mw)

def species_meta_for(case_dir, surface=False):
    """Merge gas + surface kinetics XML species metadata."""
    meta = dict(elements=[], species=[], atoms={}, mw={})
    for rel in ("kinetics.xml", "kinetics.surface.xml"):
        p = case_dir / "kinetics" / rel
        m = parse_kinetics_xml(p)
        if m:
            meta["elements"] = m["elements"]
            meta["species"] += m["species"]
            meta["atoms"].update(m["atoms"])
            meta["mw"].update({k: v for k, v in m["mw"].items() if v})
    return meta if meta["species"] else None


def parse_surface_meta(xml_path):
    """Parse the authoritative surface site/phase structure from kinetics.surface.xml.

    Returns list of site dicts: {name, gamma, species:[(name, occupancy)], nspecies}.
    Species→site membership and occupancy come from the <MaterialDescription>/<Site>
    blocks (NOT from the R1_surface.csv Gamma column, which is a site density and is
    not a unique phase identifier)."""
    xml_path = Path(xml_path)
    if not xml_path.exists():
        return []
    try:
        txt = xml_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return []
    sites = []
    # each <Site ...> ... </Site> block
    for m in re.finditer(r"<Site[^>]*name=\"([^\"]*)\"[^>]*>(.*?)</Site>", txt, re.S):
        name = m.group(1)
        body = m.group(2)
        lines = [l.strip() for l in body.splitlines() if l.strip()]
        if len(lines) < 2:
            continue
        nums = re.findall(r"[-+]?[\d.E+-]+", lines[0])
        if not nums:
            continue
        gamma = float(nums[0])
        nsp = 0
        if len(lines) >= 2:
            try:
                nsp = int(lines[1].split()[0])
            except Exception:
                nsp = 0
        species = []
        for line in lines[2:]:
            parts = line.split()
            if len(parts) >= 3:
                try:
                    occ = float(parts[1])
                except ValueError:
                    occ = 1.0
                species.append((parts[0], occ))
        sites.append(dict(name=name, gamma=gamma, species=species, nspecies=nsp))
    return sites


def surface_species_to_site(sites):
    """Build {species_name: site_index} and {species_name: occupancy} from site list."""
    sp2site = {}
    sp2occ = {}
    for si, site in enumerate(sites):
        for (name, occ) in site["species"]:
            sp2site[name] = si
            sp2occ[name] = occ
    return sp2site, sp2occ

# ---------------------------------------------------------------------------
# StreamSummary parser
# ---------------------------------------------------------------------------
def parse_summary(path):
    try:
        lines = [l for l in Path(path).read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
    except Exception:
        return None
    if not lines or "Stream #" not in lines[0]:
        return None
    cols = {n: int(i) for n, i in re.findall(r"([^\s]+)\s*\((\d+)\)", lines[0])}
    wcols = sorted(k[:-2] for k in cols if k.endswith("_w"))
    xcols = sorted(k[:-2] for k in cols if k.endswith("_x"))
    rows = []
    for l in lines[1:]:
        p = l.split()
        if len(p) < max(cols.values()):
            continue
        try:
            sid = int(p[0])
        except ValueError:
            continue
        def c(n):
            i = cols.get(n)
            if i is None or i > len(p):
                return None
            try:
                return float(p[i - 1])
            except ValueError:
                return None
        rows.append(dict(id=sid, T=c("T[K]"), P=c("P[Pa]"), MW=c("MW[kg/kmol]"), mf=c("massflow[kg/s]"),
                         w={k: c(k + "_w") for k in wcols}, x={k: c(k + "_x") for k in xcols}))
    return dict(cols=cols, rows=rows, wcols=wcols, xcols=xcols)

# ---------------------------------------------------------------------------
# boundary streams from dot graph
# ---------------------------------------------------------------------------
def boundary_streams(case_dir):
    dots = list((Path(case_dir) / "ReactorNetwork_graph").rglob("*.dot"))
    if not dots:
        return None, None
    try:
        txt = dots[0].read_text(encoding="utf-8", errors="replace")
    except Exception:
        return None, None
    inlets, outlets = set(), set()
    edge_re = re.compile(r'^"?([A-Za-z0-9_]+)"?\s*->\s*"?([A-Za-z0-9_]+)"?\s*\[[^\]]*label\s*=\s*"?\s*(\d+)\s*"?[^\]]*\].*$')
    for l in txt.splitlines():
        m = edge_re.match(l.strip())
        if m:
            a, b, lab = m.group(1), m.group(2), m.group(3)
            if a == "INPUT":
                inlets.add(int(lab))
            if b == "OUTPUT":
                outlets.add(int(lab))
    return (inlets or None), (outlets or None)

# ---------------------------------------------------------------------------
# elemental flux using per-species MW and atomic composition
# element_flux = mass_flow * sum_i[ w_i / MW_i * atom_count(i,el) * atomic_weight(el) ]
# ---------------------------------------------------------------------------
def element_flux(row, el, meta):
    """Element flux (kg-elem/s) = mf * sum_i[w_i / MW_i * atom_count(i,el) * atomic_weight(el)].
    This does NOT use mixture MW. Requires finite mass flow and COMPLETE per-species
    metadata; if a required datum is missing/unknown it returns None (noncomputable),
    never 0.0 (which could create a false closure pass)."""
    aw = ATOMIC_WEIGHT.get(el)
    if aw is None:
        return None  # unknown element -> noncomputable
    mf = row.get("mf")
    if mf is None or not math.isfinite(mf) or mf <= 0:
        return None  # missing/zero mass flow -> noncomputable
    tot = 0.0
    for sp, w in row.get("w", {}).items():
        if w is None or not math.isfinite(w):
            return None
        mw_sp = meta["mw"].get(sp)
        if mw_sp is None or mw_sp <= 0 or not math.isfinite(mw_sp):
            return None  # incomplete per-species MW
        a_el = meta["atoms"].get((sp, el), 0)
        if a_el:
            tot += w / mw_sp * a_el * aw
    return mf * tot

# ---------------------------------------------------------------------------
# runner core: immutable attempt directories (never delete, monotonic UUID)
# ---------------------------------------------------------------------------
def next_attempt_dir(runs_root, simulation_id):
    """Allocate the next non-existing attempt dir."""
    i = 1
    while True:
        d = Path(runs_root) / f"{simulation_id}_attempt{i}"
        if not d.exists():
            return d
        i += 1

def prepare_workflow(workdir, source_case_dir, workflow, primary_input):
    """Populate a pristine attempt dir. Never deletes an existing dir."""
    src = Path(source_case_dir)
    workdir = Path(workdir)
    assert not workdir.exists(), f"attempt dir already exists {workdir}"
    workdir.mkdir(parents=True, exist_ok=False)
    for sub in ("chemistry", "kinetics"):
        if (src / sub).exists():
            shutil.copytree(src / sub, workdir / sub)
    if workflow == "FBR_GENERATED":
        shutil.copy2(src / "inputCatalyticFBR.dic", workdir / "inputCatalyticFBR.dic")
        if (workdir / "inputRN.dic").exists():
            (workdir / "inputRN.dic").unlink()
    else:
        shutil.copy2(src / primary_input, workdir / "inputRN.dic")
        if (workdir / "inputCatalyticFBR.dic").exists():
            (workdir / "inputCatalyticFBR.dic").unlink()
    return workdir

def run_workflow(workdir, exe):
    cp = subprocess.run([str(exe)], cwd=str(workdir), input=b"inputRN.dic\n",
                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    (workdir / "run.log").write_bytes(cp.stdout)
    return cp

def seal_attempt(workdir, sim_id, exe_sha, exe_path):
    """Write a sealed manifest with hashes of primary input, deps, exe, generated
    input, stdout/stderr, and every consumed output."""
    wd = Path(workdir)
    manifest = dict(simulation_id=sim_id, exe_sha=exe_sha,
                    exe_path=str(exe_path),
                    primary_input_hash="", generated_input_hash="",
                    deps={}, outputs={})
    for f in (wd / "inputRN.dic", wd / "inputCatalyticFBR.dic", wd / "inputCatalyticFBR.solve.dic"):
        if f.exists():
            manifest["primary_input_hash"] = hash_file(f)
    g = wd / "inputRN.dic"
    if g.exists() and (wd / "inputCatalyticFBR.dic").exists():
        manifest["generated_input_hash"] = hash_file(g)
    for sub in ("chemistry", "kinetics"):
        if (wd / sub).exists():
            manifest["deps"][sub] = hash_dir_files(wd / sub)
    out = wd / "output"
    if out.exists():
        manifest["outputs"] = hash_dir_files(out)
    for f in ("run.log", "stderr.log"):
        if (wd / f).exists():
            manifest[f + "_hash"] = hash_file(wd / f)
    (wd / "SEAL_MANIFEST.json").write_text(str(manifest), encoding="utf-8")
    return manifest
