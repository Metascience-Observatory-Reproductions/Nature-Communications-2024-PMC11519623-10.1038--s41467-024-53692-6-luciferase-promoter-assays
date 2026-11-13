"""Consistency checks on Fig. 6f of PMC11519623 that do not depend on how the values were made.

1. The same values from plain np.random.normal calls, and the Normalization columns recomputed
   from rounded and from unrounded generated values.
2. Normalization = Fluc/Rluc / mean of the nine control values, in all four panels.
3. Group means and SDs, and the replicate count of every group.
4. The p-values printed in Fig. 6f, recomputed with Dunnett's test.
5. Whether any other sheet of the Source Data workbook matches the same stream (needs the
   workbook in sources/; skipped if it is not there).
6. Whether the groups that are not reproduced (IGFBP5 E1-E4, IGFBP2) match any window of the
   first 200,000 seed-0 normal draws (after affine scaling).

Run:  python checks.py      (numpy, scipy; openpyxl for check 5)
"""

import csv
from pathlib import Path

import numpy as np
from scipy.stats import dunnett

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "fig6f.csv", encoding="utf-8")))
PANELS = ["CXCR1", "TNS1", "IGFBP5", "IGFBP2"]
GROUPS = ["pGL3-base (Control_vector)", "pGL3-E1-F", "pGL3-E2-F", "pGL3-E3-F", "pGL3-E4-F"]


def dun(*groups, control):
    """Dunnett's test with a fixed random state (scipy renamed the argument from random_state to rng)."""
    try:
        return dunnett(*groups, control=control, rng=np.random.default_rng(0)).pvalue
    except TypeError:
        return dunnett(*groups, control=control, random_state=np.random.default_rng(0)).pvalue


def col(name):
    return np.array([float(r[name]) if r[name] != "" else np.nan for r in rows])


fluc = {p: col(f"{p} Fluc/Rluc") for p in PANELS}
norm = {p: col(f"{p} Normalization") for p in PANELS}

print("1. The recipe as plain np.random.normal calls")
np.random.seed(0)
np.random.seed(0)
parts = []
for kind, mean, sd, n in (("keep", 40, 4, 9), ("skip", 0, 1, 9), ("keep", 40, 6, 18), ("skip", 0, 1, 20),
                          ("keep", 43, 7, 18), ("skip", 0, 1, 47), ("keep", 700, 80, 45), ("keep", 300, 40, 9)):
    x = np.random.normal(mean, sd, n)
    if kind == "keep":
        parts.append(x)
gen = {"CXCR1": np.r_[parts[0], parts[1], parts[2]], "TNS1": parts[3], "IGFBP5": parts[4]}
for p, g in gen.items():
    d = np.abs(np.round(g, 2) - fluc[p][: len(g)])
    print(f"   {p:7s} {len(g):2d} values: largest |printed - rounded draw| = {d.max():.1e}   (all equal at 2 decimals: {bool((d < 1e-9).all())})")
    ctl = np.round(g[:9], 2).mean()
    n_round = np.round(g, 2) / ctl
    n_unr = g / g[:9].mean()
    pub = norm[p][: len(g)]
    print(f"           Normalization from rounded draws:   largest difference {np.abs(n_round - pub).max():.1e}")
    print(f"           Normalization from unrounded draws: largest difference {np.abs(n_unr - pub).max():.1e}")

print("\n2. Normalization = Fluc/Rluc / mean of the nine control values (divisor typed into the Excel formula)")
for p in PANELS:
    ok = ~np.isnan(fluc[p])
    ratio = fluc[p][ok] / norm[p][ok]
    mean9 = fluc[p][:9].mean()
    print(f"   {p:7s} divisor {ratio.mean():.12g}  (spread {ratio.max() - ratio.min():.1e}); mean of control rows 3-11 {mean9:.12g}; "
          f"agree to 15 digits: {abs(ratio.mean() - float(f'{mean9:.15g}')) < 1e-12 * mean9}")
    if abs(ratio.mean() - mean9) > 1e-9 * mean9:
        print(f"           the divisor is {ratio.mean() - mean9:.6f} above the control mean, i.e. {9 * (ratio.mean() - mean9):.4f} above it in total over nine cells")

print("\n3. Groups of nine (rows 3-11 control, then pGL3-E1-F ... pGL3-E4-F), Fluc/Rluc")
print("   panel    group                         n    mean      SD    mean / control mean")
for p in PANELS:
    cm = np.nanmean(fluc[p][:9])
    for k, g in enumerate(GROUPS):
        x = fluc[p][9 * k: 9 * k + 9]
        x = x[~np.isnan(x)]
        print(f"   {p:7s}  {g:27s} {len(x):2d} {x.mean():8.2f} {x.std(ddof=1):7.2f}   {x.mean() / cm:5.2f}")
allx = fluc["TNS1"]
print(f"   TNS1 as one column of 45: mean {allx.mean():.2f}, SD {allx.std(ddof=1):.2f} (the draw was normal(700, 80)).")

print("\n4. p-values printed in Fig. 6f (read from the figure, page 12 of the PDF), recomputed with Dunnett's test")
PRINTED = {"CXCR1": [0.4533, 0.9844, 0.9954, 0.7730], "TNS1": [0.9555, 0.9546, 0.9945, 0.9998],
           "IGFBP2": [0.7043, 0.8672, "<0.0001", "<0.0001"], "IGFBP5": [0.1771, 0.9967, "<0.0001", "<0.0001"]}
print("   The brackets run from pGL3-E1-F (the Del/G construct) to the other four groups.")
print("   reference = pGL3-E1-F: groups compared in the order base, E2, E3, E4")
close = n_pairs = 0
worst = 0.0
for p in PANELS:
    g = [fluc[p][9 * k: 9 * k + 9] for k in range(5)]
    g = [x[~np.isnan(x)] for x in g]
    e1 = dun(g[0], g[2], g[3], g[4], control=g[1])
    base = dun(g[1], g[2], g[3], g[4], control=g[0])
    cells = []
    for pv, pr in zip(e1, PRINTED[p]):
        if isinstance(pr, str):
            cells.append(f"<0.0001 (printed {pr})" if pv < 1e-4 else f"{pv:.4f} (printed {pr})")
            n_pairs += 1
            close += pv < 1e-4
        else:
            cells.append(f"{pv:.4f} (printed {pr:.4f})")
            n_pairs += 1
            close += abs(pv - pr) <= 2e-4
            worst = max(worst, abs(pv - pr))
    print(f"   {p:7s} " + "; ".join(cells))
    print(f"           with pGL3-base as the reference instead: " + ", ".join(f"{v:.4f}" for v in base))
print(f"   {close} of {n_pairs} printed p-values reproduced (the 12 four-digit ones to within {worst:.1e}, the 4 'p < 0.0001' ones as p < 0.0001)")
print("   with pGL3-E1-F as the reference.")

print("\n5. Other sheets of the Source Data workbook against the same stream")
xlsx = HERE / "sources" / "41467_2024_53692_MOESM13_ESM.xlsx"
try:
    import openpyxl
    from numpy.lib.stride_tricks import sliding_window_view as sw
    wb = openpyxl.load_workbook(xlsx, data_only=True)
except Exception as e:                                           # workbook not downloaded
    print(f"   skipped ({type(e).__name__}: put the PMC Open Access file 41467_2024_53692_MOESM13_ESM.xlsx in sources/)")
else:
    z = np.random.RandomState(0).standard_normal(3000)
    n = 6
    Z = sw(z, n)
    Z = (Z - Z.mean(1, keepdims=True)) / Z.std(1, keepdims=True)
    hits = {}
    ncols = nwin = 0
    for ws in wb:
        cols = {}
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, (int, float)) and not isinstance(c.value, bool):
                    cols.setdefault(c.column, []).append((c.row, c.value))
        for cidx, lst in cols.items():
            runs, cur = [], [lst[0]]
            for a in lst[1:]:
                if a[0] == cur[-1][0] + 1:
                    cur.append(a)
                else:
                    runs.append(cur)
                    cur = [a]
            runs.append(cur)
            ncols += 1
            for run in runs:
                v = np.array([x[1] for x in run], float)
                for s in range(len(v) - n + 1):
                    w = v[s: s + n]
                    if w.std() == 0:
                        continue
                    nwin += 1
                    r = Z @ ((w - w.mean()) / w.std()) / n
                    if abs(r).max() > 0.99995:
                        hits[ws.title] = hits.get(ws.title, 0) + 1
    print(f"   {len(wb.sheetnames)} sheets, {ncols} numeric columns, {nwin} windows of {n} consecutive cells; windows that are an affine")
    print(f"   function of seed-0 normal draws 0-2999 (|r| > 0.99995): {hits if hits else 'none'}")

print("\n6. Unreproduced groups against the first 200,000 seed-0 normal draws (best |correlation| of a 9-value window; a value of 1.000 is an exact affine match; the best of 200,000 windows is 0.97-1.00 by chance)")
z = np.random.RandomState(0).standard_normal(200000)
W = np.lib.stride_tricks.sliding_window_view(z, 9)
W = (W - W.mean(1, keepdims=True)) / W.std(1, keepdims=True)
for p in ("IGFBP5", "IGFBP2"):
    best = []
    for k in range(5):
        x = fluc[p][9 * k: 9 * k + 9]
        if np.isnan(x).any():
            best.append("n/a (empty cell)")
            continue
        r = np.abs(W @ ((x - x.mean()) / x.std())) / 9
        best.append(f"{GROUPS[k].split()[0]} {r.max():.3f} at draw {int(r.argmax())}" + (" (reproduced: draw 166)" if p == "IGFBP5" and k == 0 else ""))
    print(f"   {p:7s} " + "; ".join(best))
