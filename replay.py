"""Regenerate the Fig. 6f source data of PMC11519623 with NumPy and compare every cell.

The 'Fluc/Rluc' values of the CXCR1 and TNS1 panels and of the control group of the IGFBP5 panel
are the output of one seeded NumPy generator (np.random.seed(0), np.random.normal called in the
order below). The 'Normalization' columns are Excel formulas: each Fluc/Rluc cell divided by the
mean of the nine control values, so they are replayed from the generated Fluc/Rluc values.

Writes compare.csv (published, generated, diff for every reproduced cell) and exits non-zero
unless every cell is reproduced: a Fluc/Rluc cell when its printed 2-decimal value equals the
generated value rounded to 2 decimals, a Normalization cell when it equals the formula applied
to the generated values to 1e-12.

Run:  python replay.py      (numpy only)
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "fig6f.csv", encoding="utf-8")))
pub = lambda col: [float(r[col]) if r[col] != "" else None for r in rows]

# --- one program: seed once, draw in order ---------------------------------------------------
rs = np.random.RandomState(0)                     # np.random.seed(0)
draw = lambda mean, sd, n: mean + sd * rs.standard_normal(n)      # = np.random.normal(mean, sd, n)
skip = lambda n: rs.standard_normal(n)            # draws no published cell matches
cxcr1_ctl = draw(40, 4, 9)                        # stream positions   0-  8  control (rows 3-11)
skip(9)                                           #                    9- 17  not found
cxcr1_e12 = draw(40, 6, 18)                       #                   18- 35  pGL3-E1-F, pGL3-E2-F (rows 12-29)
skip(20)                                          #                   36- 55  not found
cxcr1_e34 = draw(43, 7, 18)                       #                   56- 73  pGL3-E3-F, pGL3-E4-F (rows 30-47)
skip(47)                                          #                   74-120  not found
tns1 = draw(700, 80, 45)                          #                  121-165  all five groups (rows 3-47)
igfbp5_ctl = draw(300, 40, 9)                     #                  166-174  control (rows 3-11)
# Positions 175 on: the IGFBP5 groups E1-E4 and all IGFBP2 values are not reproduced by any
# generator tried (see README, "Not explained").

# Fluc/Rluc cells are printed with two decimals
GEN_FLUC = {"CXCR1": np.r_[cxcr1_ctl, cxcr1_e12, cxcr1_e34], "TNS1": tns1, "IGFBP5": igfbp5_ctl}
out = {r["sheet_row"]: {"sheet_row": r["sheet_row"], "Group": r["Group"]} for r in rows}
n_ok = n_all = 0
tally = []


def divisor(g):
    """Excel stores the control mean typed into the formula with 15 significant digits."""
    return float(f"{np.round(g[:9], 2).mean():.15g}")


for gene, g in GEN_FLUC.items():
    col, ncol = f"{gene} Fluc/Rluc", f"{gene} Normalization"
    p, pn = pub(col), pub(ncol)
    d = divisor(g)
    ok_f = ok_n = cnt = 0
    for i, r in enumerate(rows):
        if i >= len(g):
            continue
        gen, gen_n = float(g[i]), float(np.round(g[i], 2) / d)     # formula applied to the printed (rounded) value
        cnt += 1
        match_f = abs(round(gen, 2) - p[i]) < 1e-9
        match_n = abs(gen_n - pn[i]) < 1e-12
        ok_f += match_f
        ok_n += match_n
        for name, pv, gv in ((col, p[i], gen), (ncol, pn[i], gen_n)):
            df = pv - gv
            out[r["sheet_row"]][f"{name}_published"] = repr(pv)
            out[r["sheet_row"]][f"{name}_generated"] = repr(gv)
            out[r["sheet_row"]][f"{name}_diff"] = "0" if df == 0 else f"{df:.2e}"
    n_ok += ok_f + ok_n
    n_all += 2 * cnt
    tally.append((gene, cnt, ok_f, ok_n))

fields = ["sheet_row", "Group"] + [f"{g} {c}_{k}" for g in GEN_FLUC for c in ("Fluc/Rluc", "Normalization")
                                  for k in ("published", "generated", "diff")]
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fields, restval="")
    w.writeheader()
    w.writerows(out.values())

for gene, cnt, ok_f, ok_n in tally:
    print(f"{gene}: Fluc/Rluc {ok_f} of {cnt} reproduced; Normalization {ok_n} of {cnt} reproduced")
print(f"\n{n_ok} of {n_all} cells reproduced ({n_all // 2} Fluc/Rluc values and the {n_all // 2} Normalization values derived from them).")
sys.exit(0 if n_ok == n_all else 1)
