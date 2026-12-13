"""Project Resurrection Engine: build resurrect.json for one pilot state.

Inputs (all public):
  - LBNL "Queued Up" interconnection queue file (sheet "03. Complete Queue Data"),
    converted to parquet by pipeline/lbnl_load.py
  - EIA-860M generator changelog via PUDL (core_eia860m__changelog_generators)
  - Landlight county table (data.json, column "C") for county FIPS, names, centroids

Output: one file per state with one record per withdrawn solar / wind / storage
interconnection request, plus before/after county conditions.

Rules followed:
  - Withdrawal reasons are not in the LBNL data, so every reason is "Unknown".
  - Evidence is counted, not converted into a probability of success.
  - Nothing here says that land is available or that grid capacity exists.

Usage: python3 -I pipeline/resurrect.py LBNL_PARQUET EIA860M_PARQUET DATA_JSON OUT_DIR [STATE|ALL]
Writes OUT_DIR/<ST>.json per state and OUT_DIR/index.json.
"""
import json
import re
import sys
from datetime import date

import pandas as pd

LBNL, EIA, DATA, OUT = sys.argv[1:5]
STATE = sys.argv[5] if len(sys.argv) > 5 else "ALL"
TODAY = pd.Timestamp(date.today())

FAM_LBNL = {"Solar": "solar", "Solar+Battery": "solar", "Wind": "wind", "Wind+Battery": "wind",
            "Battery": "storage", "Other Storage": "storage"}
FAM_EIA = {"Solar Photovoltaic": "solar", "Onshore Wind Turbine": "wind", "Batteries": "storage"}
FOSSIL = {"coal", "gas", "oil"}


def norm_county(s):
    s = "" if s is None or pd.isna(s) else str(s)
    s = s.lower().replace("saint", "st").replace("st.", "st")
    s = re.sub(r"\b(county|parish|borough|city and borough|census area)\b", "", s)
    return re.sub(r"[^a-z]", "", s)


def norm_poi(s):
    s = "" if s is None or pd.isna(s) else str(s).strip().lower()
    if not s or s in {"unknown", "nan", "none", "tbd"}:
        return None
    return re.sub(r"\s+", " ", s)


def d2s(x):
    return None if pd.isna(x) else pd.Timestamp(x).strftime("%Y-%m-%d")


# ---------- load ----------
q = pd.read_parquet(LBNL)
q["fips"] = q.fips_code.str.replace(r"\.0$", "", regex=True).str.zfill(5)
q["fam"] = q.type_clean.map(FAM_LBNL)
q["mw"] = q[["mw_1", "mw_2", "mw_3"]].sum(axis=1, min_count=1)
q["poi"] = q.poi_name.map(norm_poi)

D = json.load(open(DATA))
ix = {c: i for i, c in enumerate(D["Ccols"])}
ST_ABBR = {"01":"AL","02":"AK","04":"AZ","05":"AR","06":"CA","08":"CO","09":"CT","10":"DE","11":"DC","12":"FL","13":"GA","15":"HI","16":"ID","17":"IL","18":"IN","19":"IA","20":"KS","21":"KY","22":"LA","23":"ME","24":"MD","25":"MA","26":"MI","27":"MN","28":"MS","29":"MO","30":"MT","31":"NE","32":"NV","33":"NH","34":"NJ","35":"NM","36":"NY","37":"NC","38":"ND","39":"OH","40":"OK","41":"OR","42":"PA","44":"RI","45":"SC","46":"SD","47":"TN","48":"TX","49":"UT","50":"VT","51":"VA","53":"WA","54":"WV","55":"WI","56":"WY"}
E_ALL = pd.read_parquet(EIA).sort_values("report_date").groupby(["plant_id_eia", "generator_id"]).tail(1)
Q_ALL = q
POI_IDX = Q_ALL.groupby("poi").indices


def run(STATE, OUTF):
    st_fips = {v: k for k, v in ST_ABBR.items()}[STATE]
    q = Q_ALL[Q_ALL.state == STATE]
    counties = {r[ix["fips"]]: r for r in D["C"] if r[ix["fips"]].startswith(st_fips)}
    name2fips = {norm_county(r[ix["county"]]): f for f, r in counties.items()}

    # EIA-860M: latest record for each generator in this state
    e = E_ALL[E_ALL.state == STATE].copy()
    e["fips"] = e.county.map(norm_county).map(name2fips)
    e["fam"] = e.technology_description.map(FAM_EIA)
    for c in ["generator_operating_date", "generator_retirement_date", "planned_generator_retirement_date"]:
        e[c] = pd.to_datetime(e[c], errors="coerce")
    unmatched = int(e.fips.isna().sum())
    eia_asof = str(pd.Timestamp(e.report_date.max()).date())

    ops = e[e.operational_status == "existing"]
    ops_ren = ops[ops.fam.notna()]
    retired = e[(e.operational_status == "retired") & e.fuel_type_code_pudl.isin(FOSSIL)]
    plan_ret = ops[ops.fuel_type_code_pudl.isin(FOSSIL) & ops.planned_generator_retirement_date.notna()]


    def county_op_mw(fips, fam, at):
        x = ops_ren[(ops_ren.fips == fips) & (ops_ren.fam == fam)]
        x = x[x.generator_operating_date <= at] if at is not None else x
        return float(x.capacity_mw.sum())


    def queue_active_mw(fips, fam, at):
        """MW in the LBNL queue for this county+family that was still pending at date `at`."""
        x = q[(q.fips == fips) & (q.fam == fam) & (q.q_date <= at)]
        pending = (x.wd_date.isna() | (x.wd_date > at)) & (x.on_date.isna() | (x.on_date > at))
        # requests with an unknown end date only count if they are still active today
        unknown_end = x.wd_date.isna() & x.on_date.isna() & ~x.q_status.isin(["active", "suspended"])
        return float(x[pending & ~unknown_end].mw.sum())


    # ---------- per-county completion history (resolved requests only) ----------
    res = q[q.q_status.isin(["withdrawn", "operational"]) & q.fam.notna()]
    hist = res.groupby(["fips", "fam"]).q_status.value_counts().unstack(fill_value=0)

    # ---------- withdrawn projects in pilot ----------
    wd = q[(q.state == STATE) & (q.q_status == "withdrawn") & q.fam.notna()].copy()
    if not len(wd):
        return None
    out = []
    for _, p in wd.iterrows():
        f, fam = p.fips, p.fam
        known_wd = not pd.isna(p.wd_date)
        ref = p.wd_date if known_wd else p.q_date  # compare against queue entry if withdrawal date unknown
        if pd.isna(ref):
            ref = None
        ev, bar = [], []

        # E1: same technology built in the county since withdrawal (EIA-860M)
        built = ops_ren[(ops_ren.fips == f) & (ops_ren.fam == fam)]
        if ref is not None:
            built = built[built.generator_operating_date > ref]
        if len(built):
            pl = built.groupby("plant_name_eia").capacity_mw.sum().sort_values(ascending=False)
            ev.append({"k": "built", "pts": 3, "t": f"{len(pl)} {fam} plant(s), {pl.sum():,.0f} MW, began operating in this county after this request left the queue",
                       "items": [f"{n} ({m:,.0f} MW)" for n, m in pl.head(5).items()], "src": f"EIA-860M via PUDL, as of {eia_asof}"})

        # E2: later queue requests of the same technology in the county reached an agreement or operation
        later = q[(q.fips == f) & (q.fam == fam) & (q.index != p.name)]
        if ref is not None:
            later = later[later.q_date > ref]
        adv = later[later.q_status.eq("operational") | later.ia_date.notna()]
        if len(adv):
            ev.append({"k": "advanced", "pts": 2, "t": f"{len(adv)} later {fam} request(s) in this county signed an interconnection agreement or began operating ({adv.mw.sum():,.0f} MW)",
                       "src": "LBNL Queued Up (data through 2025)"})

        # E3: later activity at the same point of interconnection
        has_poi = isinstance(p.poi, str)
        if has_poi:
            same = Q_ALL.iloc[POI_IDX.get(p.poi, [])]; same = same[same.index != p.name]
            if ref is not None:
                same = same[same.q_date > ref]
            act = same[same.q_status.isin(["active", "operational"])]
            if len(act):
                ev.append({"k": "poi", "pts": 2, "t": f"{len(act)} later request(s) at the same interconnection point are active or operating ({act.mw.sum():,.0f} MW)",
                           "src": "LBNL Queued Up (data through 2025)"})
                if act[act.q_status == "active"].mw.sum() > 0:
                    bar.append(f"{act[act.q_status=='active'].mw.sum():,.0f} MW of other active requests now compete at the same interconnection point")

        # E4: fossil retirements in the county since withdrawal, or planned
        r1 = retired[(retired.fips == f) & (retired.generator_retirement_date > (ref if ref is not None else pd.Timestamp("1900-01-01")))]
        r2 = plan_ret[(plan_ret.fips == f) & (plan_ret.planned_generator_retirement_date >= TODAY)]
        if len(r1) or len(r2):
            bits = []
            if len(r1):
                bits.append(f"{r1.capacity_mw.sum():,.0f} MW retired after this request left the queue")
            if len(r2):
                bits.append(f"{r2.capacity_mw.sum():,.0f} MW scheduled to retire (latest date {r2.planned_generator_retirement_date.max():%Y-%m})")
            ev.append({"k": "retire", "pts": 2, "t": "Fossil plants in this county: " + "; ".join(bits),
                       "items": sorted(set(r1.plant_name_eia.tolist() + r2.plant_name_eia.tolist()))[:5],
                       "src": f"EIA-860M via PUDL, as of {eia_asof}",
                       "note": "A retirement can free up grid capacity, but that is not confirmed without an ISO study."})

        # E5: possible re-filing (same county, technology and similar size, later date)
        if ref is not None and not pd.isna(p.mw):
            sim = later[(later.mw.between(p.mw * 0.75, p.mw * 1.25))]
            if len(sim):
                ev.append({"k": "refile", "pts": 1, "t": f"{len(sim)} later request(s) in this county with the same technology and similar size (±25%) — a possible re-filing, unconfirmed",
                           "src": "LBNL Queued Up (data through 2025)"})

        # Barriers
        h = hist.loc[(f, fam)] if (f, fam) in hist.index else None
        if h is not None:
            n = int(h.get("withdrawn", 0) + h.get("operational", 0))
            rate = h.get("withdrawn", 0) / n if n else None
            if n >= 5 and rate is not None and rate >= 0.8:
                bar.append(f"{rate:.0%} of the {n} resolved {fam} requests in this county were withdrawn (reasons not recorded)")
        stage = "Interconnection agreement signed " + d2s(p.ia_date) if not pd.isna(p.ia_date) else (str(p.IA_phase_raw) if isinstance(p.IA_phase_raw, str) else "Unknown")
        bar.append("Local zoning and siting rules: not checked by Landlight")

        have = [known_wd, has_poi, f in counties]
        conf = "High" if all(have) else ("Medium" if sum(have) == 2 else "Low")

        c = counties.get(f)
        out.append({
            "id": f"{p.entity}:{p.q_id}", "q_id": p.q_id, "entity": p.entity, "region": p.region,
            "name": p.project_name if isinstance(p.project_name, str) else None,
            "dev": p.developer if isinstance(p.developer, str) else None,
            "type": p.type_clean, "fam": fam, "mw": None if pd.isna(p.mw) else round(float(p.mw), 1),
            "county": p.county, "fips": f, "lat": c[ix["lat"]] if c else None, "lon": c[ix["lon"]] if c else None,
            "poi": p.poi_name if has_poi else None, "service": p.service if isinstance(p.service, str) else None,
            "q_date": d2s(p.q_date), "wd_date": d2s(p.wd_date), "stage": stage,
            "reason": "Unknown — the LBNL dataset does not record why requests were withdrawn",
            "before": {"op_mw": county_op_mw(f, fam, ref) if ref is not None else None,
                       "queue_mw": queue_active_mw(f, fam, ref) if ref is not None else None},
            "after": {"op_mw": county_op_mw(f, fam, None),
                      "queue_mw": float(q[(q.fips == f) & (q.fam == fam) & (q.q_status == "active")].mw.sum())},
            "ev": ev, "pts": sum(x["pts"] for x in ev), "bar": bar, "conf": conf,
        })

    out.sort(key=lambda r: (-r["pts"], {"High": 0, "Medium": 1, "Low": 2}[r["conf"]], -(r["mw"] or 0)))
    meta = {
        "state": STATE, "built": str(date.today()), "lbnl_release": "Queued Up, data through end of 2025 (file dated 2026-05-07)",
        "eia860m_asof": eia_asof, "n": len(out), "eia_unmatched_generators": unmatched,
        "points": {"built": 3, "advanced": 2, "poi": 2, "retire": 2, "refile": 1},
    }
    def clean(o):
        if isinstance(o, float) and o != o:
            return None
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, list):
            return [clean(v) for v in o]
        return o


    nan_fields = sorted({k for r in out for k, v in r.items() if isinstance(v, float) and v != v})
    print("fields with missing values set to null:", nan_fields)
    json.dump(clean({"meta": meta, "projects": out}), open(OUTF, "w"), separators=(",", ":"), allow_nan=False)
    return meta, out
    print(json.dumps(meta, indent=1))
    print("withdrawal date known:", sum(1 for r in out if r["wd_date"]) / len(out))
    print("points distribution:", pd.Series([r["pts"] for r in out]).value_counts().sort_index().to_dict())
    for r in out[:5]:
        print(r["id"], r["type"], r["mw"], r["county"], r["pts"], r["conf"], [e["k"] for e in r["ev"]])


if __name__ == "__main__":
    import os
    os.makedirs(OUT, exist_ok=True)
    states = sorted(ST_ABBR.values()) if STATE == "ALL" else [STATE]
    index = {}
    for st in states:
        r = run(st, os.path.join(OUT, f"{st}.json"))
        if r:
            m, o = r
            index[st] = {"n": m["n"], "strong": sum(1 for x in o if x["pts"] >= 3), "mw": round(sum(x["mw"] or 0 for x in o))}
    no_state = int((Q_ALL.state.isna() & (Q_ALL.q_status == "withdrawn") & Q_ALL.fam.notna()).sum())
    json.dump({"states": index, "built": str(date.today()), "withdrawn_without_state": no_state,
               "lbnl_release": "Queued Up, data through end of 2025 (file dated 2026-05-07)"}, open(os.path.join(OUT, "index.json"), "w"), separators=(",", ":"))
    print("states:", len(index), "projects:", sum(v["n"] for v in index.values()), "strong:", sum(v["strong"] for v in index.values()), "no state:", no_state)
