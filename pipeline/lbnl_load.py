"""Convert the LBNL "Queued Up" workbook into a parquet file for the other pipeline steps.

Download the workbook by hand from https://emp.lbl.gov/queues (the site refuses
automated downloads). Treat it as untrusted data: run with `python3 -I`, from a
directory that holds no other code.

Usage: python3 -I pipeline/lbnl_load.py LBNL_Ix_Queue_Data_File_thru2025.xlsx queue.parquet
"""
import hashlib
import sys

import pandas as pd

SRC, OUT = sys.argv[1:3]
print("sha256", hashlib.sha256(open(SRC, "rb").read()).hexdigest())
q = pd.read_excel(SRC, sheet_name="03. Complete Queue Data", header=1, dtype=str)
for c in ["q_date", "prop_date", "on_date", "wd_date", "ia_date"]:
    q[c] = pd.to_datetime(q[c], errors="coerce")
for c in ["mw_1", "mw_2", "mw_3", "q_year", "prop_year"]:
    q[c] = pd.to_numeric(q[c], errors="coerce")
q.to_parquet(OUT)
print(q.shape, q.q_status.value_counts().to_dict())
