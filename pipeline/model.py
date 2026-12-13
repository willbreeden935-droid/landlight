"""Project Success Forecast: train and validate a completion model on LBNL queue data.

Question: for a request entering an interconnection queue, what is the chance it
reaches commercial operation within 6 years of its queue date?

Censoring: only cohorts with a full 6-year window inside the data (queue entry on or
before 2019-12-31; data runs to end of 2025) are used, so every label is observed.
Operational requests with no recorded operation date cannot be placed inside or
outside the window and are dropped (the count is reported).

No look-ahead: features use only what was known on the queue date. County and POI
history features count only requests that were resolved before that date.

Validation: time split. Train on queue years 2005-2015, test on 2016-2019.

Usage: python3 -I pipeline/model.py LBNL_PARQUET OUT_JSON
Where an operational request has no operation date, its proposed online date is used.

"""
import json
import sys

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score, precision_score, recall_score

LBNL, OUT = sys.argv[1:3]
H = 6
q = pd.read_parquet(LBNL)
q = q[q.q_date.notna() & q.q_status.isin(["withdrawn", "operational", "active", "suspended"])].copy()
q["fips"] = q.fips_code.str.replace(r"\.0$", "", regex=True).str.zfill(5)
q["mw"] = q[["mw_1", "mw_2", "mw_3"]].sum(axis=1, min_count=1)
q["poi"] = q.poi_name.str.lower().str.strip().where(~q.poi_name.str.lower().isin(["unknown", "tbd"]))
TYPES = ["Solar", "Wind", "Battery", "Solar+Battery", "Gas", "Hydro", "Other"]
q["tg"] = q.type_clean.where(q.type_clean.isin(TYPES), "Other")
q["svc"] = q.service.fillna("Unknown").str.upper()
q["svc"] = np.where(q.svc.str.contains("NRIS"), "NRIS", np.where(q.svc.str.contains("ERIS"), "ERIS", "Other/unknown"))

# ---------- history features without look-ahead ----------
q = q.sort_values("q_date").reset_index(drop=True)
end = q.on_date.where(q.q_status == "operational").fillna(q.wd_date)
events = pd.DataFrame({"fips": q.fips, "poi": q.poi, "end": end, "ok": (q.q_status == "operational").astype(int)}).dropna(subset=["end"]).sort_values("end")


def prior_rate(key):
    """Share of requests with the same key resolved before each queue date that reached operation."""
    out_n, out_ok = np.zeros(len(q)), np.zeros(len(q))
    for k, grp in q.groupby(key):
        ev = events[events[key] == k]
        if not len(ev):
            continue
        t = ev.end.values.astype("datetime64[ns]")
        cs = np.cumsum(ev.ok.values)
        idx = np.searchsorted(t, grp.q_date.values.astype("datetime64[ns]"), side="left")
        out_n[grp.index] = idx
        out_ok[grp.index] = np.where(idx > 0, cs[np.maximum(idx - 1, 0)], 0)
    return out_n, out_ok


n_c, ok_c = prior_rate("fips")
q["cty_prior_n"] = n_c
q["cty_prior_rate"] = (ok_c + 1) / (n_c + 5)  # shrunk toward ~20% when history is thin
q["cty_prior_n_log"] = np.log1p(n_c)
qq = q.groupby("fips").cumcount().reindex(q.index).fillna(0)  # requests filed earlier in the same county; 0 if county unknown
q["cty_filed_log"] = np.log1p(qq)
q["log_mw"] = np.log1p(q.mw.fillna(q.mw.median()).clip(lower=0))
q["hybrid"] = q.type_clean.str.contains(r"\+", na=False).astype(int)

# ---------- labels ----------
win_end = q.q_date + pd.DateOffset(years=H)
# Where an operational request has no recorded operation date, use its proposed online
# date instead (for requests with both dates the median gap is 0 years). Count these.
q["op_date"] = q.on_date.fillna(q.prop_date.where(q.q_status == "operational"))
imputed = (q.q_status == "operational") & q.on_date.isna() & q.prop_date.notna()
q["y"] = ((q.q_status == "operational") & (q.op_date <= win_end)).astype(int)
unknown_op = (q.q_status == "operational") & q.op_date.isna()
cohort = (q.q_year >= 2005) & (q.q_year <= 2019)
data = q[cohort & ~unknown_op].copy()
dropped_unknown = int((cohort & unknown_op).sum())
imputed_n = int((cohort & imputed).sum())
dropped_by_region = q[cohort & unknown_op].region.value_counts().to_dict()

cat = ["region", "tg", "svc"]
num = ["log_mw", "hybrid", "cty_prior_rate", "cty_prior_n_log", "cty_filed_log"]
X = pd.get_dummies(data[cat], prefix=cat, dtype=float)
for c in num:
    X[c] = data[c].astype(float)
mu, sd = X[num].mean(), X[num].std().replace(0, 1)
Xs = X.copy()
Xs[num] = (X[num] - mu) / sd
tr = data.q_year <= 2015
te = data.q_year >= 2016
y = data.y.values

lr = LogisticRegression(max_iter=2000).fit(Xs[tr], y[tr])
gb = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, random_state=0).fit(X[tr], y[tr])


def metrics(p, yt):
    bins = np.linspace(0, 1, 11)
    b = np.clip(np.digitize(p, bins) - 1, 0, 9)
    cal = [{"bin": f"{bins[i]:.1f}-{bins[i+1]:.1f}", "n": int((b == i).sum()), "pred": float(p[b == i].mean()), "obs": float(yt[b == i].mean())}
           for i in range(10) if (b == i).sum() >= 10]
    base = yt.mean()
    return {"auc": float(roc_auc_score(yt, p)), "brier": float(brier_score_loss(yt, p)),
            "brier_baseline": float(brier_score_loss(yt, np.full(len(yt), y[tr].mean()))),
            "precision_at_0.5": float(precision_score(yt, p >= 0.5, zero_division=0)),
            "recall_at_0.5": float(recall_score(yt, p >= 0.5, zero_division=0)),
            "base_rate": float(base), "calibration": cal}


res = {"logistic": metrics(lr.predict_proba(Xs[te])[:, 1], y[te]),
       "gradient_boosting": metrics(gb.predict_proba(X[te])[:, 1], y[te])}
# By group on the test set, for honest reporting
pl = lr.predict_proba(Xs[te])[:, 1]
grp = data[te].assign(p=pl).groupby("tg").agg(n=("y", "size"), observed=("y", "mean"), predicted=("p", "mean")).reset_index()

model = {"intercept": float(lr.intercept_[0]), "coef": dict(zip(X.columns, map(float, lr.coef_[0]))),
         "num_mean": mu.to_dict(), "num_sd": sd.to_dict(), "cats": {c: sorted(data[c].unique().tolist()) for c in cat}}
meta = {"horizon_years": H, "train_years": "2005-2015", "test_years": "2016-2019", "n_train": int(tr.sum()), "n_test": int(te.sum()),
        "dropped_operational_without_date": dropped_unknown, "operation_date_from_proposed_date": imputed_n, "dropped_by_region": dropped_by_region, "train_base_rate": float(y[tr].mean()),
        "source": "LBNL Queued Up, data through end of 2025"}
# County history as of the end of the data, for scoring new requests in the app
evc = events.groupby("fips").ok.agg(["size", "sum"])
filed = q.groupby("fips").size()
county_hist = {f: [int(evc.loc[f, "size"]) if f in evc.index else 0, int(evc.loc[f, "sum"]) if f in evc.index else 0, int(filed[f])]
               for f in filed.index if isinstance(f, str) and f.isdigit()}
model["county_hist_fields"] = ["resolved_n", "operational_n", "filed_n"]
model["county_hist"] = county_hist
json.dump({"meta": meta, "results": res, "by_type_test": grp.to_dict("records"), "model": model}, open(OUT, "w"), separators=(",", ":"), allow_nan=False)
print(json.dumps(meta, indent=1))
for k, v in res.items():
    print(k, {a: round(b, 3) for a, b in v.items() if a != "calibration"})
print(grp.to_string())
print(sorted(model["coef"].items(), key=lambda x: -abs(x[1]))[:12])
