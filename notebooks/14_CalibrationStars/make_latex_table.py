"""Build the LaTeX table of visit distances to the nearest CALSPEC stars.

Run from the 14_CalibrationStars directory, after 01_ADistanceToCALSPEC.ipynb.
"""

import pandas as pd

RUN = "baseline_v5.3.6_10yrs"
MIN_NOBS = 500  # must match the value used in the notebook
INPUT = f"DATA01_ADISTCALSPEC/{RUN}_distance_summary.csv"
OUTPUT = f"DATA01_ADISTCALSPEC/{RUN}_distance_table.tex"

FIELDS = {
    "COSMOS": "COSMOS",
    "ECDFS": "ECDFS",
    "EDFS_a": r"EDFS\_a",
    "EDFS_b": r"EDFS\_b",
    "ELAISS1": "ELAIS-S1",
    "XMM_LSS": "XMM-LSS",
    "low dust": "WFD low dust",
}

df = pd.read_csv(INPUT)
run_tex = RUN.replace("_", r"\_")

lines = [
    r"% requires \usepackage{booktabs}",
    r"\begin{table*}",
    r"\centering",
    r"\small",
    r"\setlength{\tabcolsep}{4pt}",
    r"\caption{Angular distance between the LSST visit centres of the \texttt{" + run_tex + r"}",
    r"simulation and the first, second and third nearest CALSPEC stars, among those with at least",
    str(MIN_NOBS) + r" AuxTel exposures. For each Deep Drilling Field, the three stars are those",
    r"nearest to the mean pointing of the field. For the WFD low-dust region, the stars are ranked",
    r"visit by visit.}",
    r"\label{tab:calspec_distances}",
    r"\begin{tabular}{lrclcrrr}",
    r"\toprule",
    r"Field & $N_{\rm visits}$ & Rank & CALSPEC star & Spectral type & $B-V$ & "
    r"Mean [deg] & Median [deg] \\",
    r"\midrule",
]

for i, (field, field_tex) in enumerate(FIELDS.items()):
    block = df[df["field"] == field].sort_values("rank")
    if i:
        lines.append(r"\midrule")
    for k, row in enumerate(block.itertuples()):
        name = "--" if pd.isna(row.target) else row.target.replace("HD", r"HD\,")
        sp_type = "--" if pd.isna(row.sp_type) else row.sp_type
        # "+ 0.0" avoids printing -0.00
        bv = "--" if pd.isna(row.BV) else f"${round(row.BV, 2) + 0.0:+.2f}$"
        first = field_tex if k == 0 else ""
        n_visits = f"${row.n_visits:,}$".replace(",", r"\,") if k == 0 else ""
        lines.append(
            f"{first} & {n_visits} & {row.rank} & {name} & {sp_type} & {bv} & "
            f"{row.mean_deg:.2f} & {row.median_deg:.2f} " + r"\\"
        )

lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}"]

with open(OUTPUT, "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"Table saved in {OUTPUT}")
