# Reproducing data in "Integrative 3D genomics with multi-omics analysis and functional validation of genetic regulatory mechanisms of abdominal fat deposition in chickens" with a random number generator

**Summary**

- 99 "Fluc/Rluc" values of the Source Data sheet `Fig.6f` (luciferase promoter assays; the CXCR1 and TNS1 panels and the control group of the IGFBP5 panel) equal the output of one seeded NumPy generator, `np.random.seed(0)` with `np.random.normal`, rounded to the two decimals printed. The 99 "Normalization" values next to them are those numbers divided by the control mean, as the sheet's own Excel formulas say. All 198 cells are reproduced (`python replay.py`).
- The paper presents these cells as luciferase measurements ("n = 9 biologically independent samples"). It does not say they were simulated.
- The p-values printed in Fig. 6f can be recomputed from the same sheet (Dunnett's test, `pGL3-E1-F` as the reference group), so the figure's statistics rest on these values (`python checks.py`).
- Not reproduced: the IGFBP5 groups E1-E4 (36 cells) and all of the IGFBP2 panel (44 cells), and 76 draws between the reproduced blocks.

## Paper

Shen L., Bai X., Zhao L., Zhou J., Chang C., Li X., Cao Z., Li Y., Luan P., Li H., Zhang H.
"Integrative 3D genomics with multi-omics analysis and functional validation of genetic regulatory
mechanisms of abdominal fat deposition in chickens." *Nature Communications* 2024; 15: 9274.
[doi:10.1038/s41467-024-53692-6](https://doi.org/10.1038/s41467-024-53692-6) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC11519623). Northeast Agricultural University, Harbin.

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The Source Data file (`41467_2024_53692_MOESM13_ESM.xlsx`), sheet `Fig.6f`, has four panels side by
side (CXCR1, TNS1, IGFBP5, IGFBP2), each with 45 rows: nine `Control_vector` rows, then nine rows
each for `pGL3-E1-F`, `pGL3-E2-F`, `pGL3-E3-F` and `pGL3-E4-F`. Each panel has a "Fluc/Rluc"
column (two decimals) and a "Normalization" column of formulas `=<Fluc/Rluc cell>/<control mean>`.
`fig6f.csv` transcribes the whole sheet (cached formula values for "Normalization").

The Fig. 6 legend says: "f, g Luciferase–based promoter assays were used to evaluate the transcriptional effects of enhancer alleles of the two IMVGI variants on the promoter regions of their target genes", and "d, e, f, g Data were presented as mean ± SD, n = 9 biologically independent samples. Source data are provided as a Source Data file." The Methods (Dual luciferase reporter assay) say: "Cells (seeded in 24–well plates) were transfected with Lipofectamine 3000 (Invitrogen, CA, USA), after which firefly and Renilla luciferase activity was measured after 24 hours." The Results ("IMVGI variant rs734209466 as an allele–specific enhancer ...") say the rs734209466–In allele "did not affect the transcriptional activities of CXCR1 and TNS1 ( p > 0.05, Fig. 6f, g )". The Data availability statement ends: "Source data are provided with this paper." No sentence in the article mentions simulated or placeholder values.

## Finding

```python
import numpy as np
np.random.seed(0)
cxcr1_ctl  = np.random.normal(40, 4, 9)    # CXCR1, Control_vector rows 3-11
np.random.normal(size=9)                   # 9 draws no published cell matches
cxcr1_e12  = np.random.normal(40, 6, 18)   # CXCR1, pGL3-E1-F and E2-F, rows 12-29
np.random.normal(size=20)                  # 20 draws, not matched
cxcr1_e34  = np.random.normal(43, 7, 18)   # CXCR1, pGL3-E3-F and E4-F, rows 30-47
np.random.normal(size=47)                  # 47 draws, not matched
tns1       = np.random.normal(700, 80, 45) # TNS1, all five groups, rows 3-47
igfbp5_ctl = np.random.normal(300, 40, 9)  # IGFBP5, Control_vector rows 3-11
# Fluc/Rluc = round(draw, 2);  Normalization = Fluc/Rluc / mean of the nine control values
```

- **Ranges.** Normal draws with round means and SDs (40 and 4, 40 and 6, 43 and 7, 700 and 80, 300 and 40), printed to two decimals; the largest gap between a printed value and its draw is 0.00495.
- **One program.** The blocks follow each other in one stream: draws 0-8, 18-35, 56-73, 121-165 and 166-174, with the three gaps (9, 20 and 47 draws) in between. The TNS1 block is a single normal(700, 80) draw of 45 values across all five groups, so by construction it has no group structure.
- **Derived columns.** Each "Normalization" cell is the printed (rounded) Fluc/Rluc value divided by the control mean typed into the formula. Rounded inputs reproduce all 99 cells to within 2e-15; unrounded draws miss by up to 1.3e-04. That is why the screen's kit, which fits these columns as draws, shows 0 reproduced for blocks F1B2 and F1B6 below. The kit also lacks the CXCR1 control block (draws 0-8), added here.
- **Not stated in the paper.** The paper does not say that these values were simulated or randomly generated.

Run `python replay.py` (NumPy only). It writes `compare.csv` and exits non-zero on any mismatch:

    198 of 198 cells reproduced (99 Fluc/Rluc values and the 99 Normalization values derived from them).

## Published vs generated values

Fluc/Rluc, first and last rows of each block (generated = draw rounded to two decimals; `compare.csv` has the unrounded draw and the difference for all 45 rows):

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">Group</th><th colspan="2">CXCR1</th><th colspan="2">TNS1</th><th colspan="2">IGFBP5</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>3</td><td>Control_vector-1</td><td>47.06</td><td>47.06</td><td>612.05</td><td>612.05</td><td>259.99</td><td>259.99</td></tr>
<tr><td>11</td><td>Control_vector-9</td><td>39.59</td><td>39.59</td><td>732.60</td><td>732.60</td><td>258.63</td><td>258.63</td></tr>
<tr><td>12</td><td>pGL3-E1-F-1</td><td>41.88</td><td>41.88</td><td>638.41</td><td>638.41</td><td></td><td></td></tr>
<tr><td>29</td><td>pGL3-E2-F-9</td><td>40.94</td><td>40.94</td><td>789.36</td><td>789.36</td><td></td><td></td></tr>
<tr><td>30</td><td>pGL3-E3-F-1</td><td>43.47</td><td>43.47</td><td>594.73</td><td>594.73</td><td></td><td></td></tr>
<tr><td>47</td><td>pGL3-E4-F-9</td><td>34.36</td><td>34.36</td><td>767.55</td><td>767.55</td><td></td><td></td></tr>
</table>

Normalization (published = cached value of the sheet's formula; generated = rounded draw / control mean):

<table>
<tr><th rowspan="2">sheet row</th><th rowspan="2">Group</th><th colspan="2">CXCR1</th><th colspan="2">TNS1</th><th colspan="2">IGFBP5</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>3</td><td>Control_vector-1</td><td>1.0920</td><td>1.0920</td><td>0.8509</td><td>0.8509</td><td>0.8748</td><td>0.8748</td></tr>
<tr><td>11</td><td>Control_vector-9</td><td>0.9186</td><td>0.9186</td><td>1.0184</td><td>1.0184</td><td>0.8702</td><td>0.8702</td></tr>
<tr><td>12</td><td>pGL3-E1-F-1</td><td>0.9718</td><td>0.9718</td><td>0.8875</td><td>0.8875</td><td></td><td></td></tr>
<tr><td>29</td><td>pGL3-E2-F-9</td><td>0.9500</td><td>0.9500</td><td>1.0974</td><td>1.0974</td><td></td><td></td></tr>
<tr><td>30</td><td>pGL3-E3-F-1</td><td>1.0087</td><td>1.0087</td><td>0.8268</td><td>0.8268</td><td></td><td></td></tr>
<tr><td>47</td><td>pGL3-E4-F-9</td><td>0.7973</td><td>0.7973</td><td>1.0670</td><td>1.0670</td><td></td><td></td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **The recipe is plain `np.random.normal` calls.** The code above, run as written, gives the same 99 values as slices of one `standard_normal` stream.
2. **The control divisor is the control mean, except in IGFBP2.** In CXCR1, TNS1 and IGFBP5 the number typed into every Normalization formula equals the mean of the nine control values in the sheet to 15 digits. The IGFBP2 formulas divide by 109.847777777778, but its nine control values average 109.292222222222; the difference is 5.0000 over nine cells.
3. **Group structure and n.** The group means are 43.1, 39.0, 40.2, 39.9 and 41.7 in CXCR1 and 719.3, 699.4, 719.5, 688.1 and 694.9 in TNS1, the two panels the text describes as unaffected. In IGFBP5 the reproduced control has mean 297.2 and the unreproduced E3 and E4 groups 694.2 and 687.9. Cell `W30` (IGFBP2, pGL3-E3-F-1) is empty, so that group has n = 8 where the legend says n = 9.
4. **The printed p-values rest on these values.** Fig. 6f prints 16 p-values (read from the figure, page 12 of the PDF). Dunnett's test on the sheet's values, with `pGL3-E1-F` as the reference group (the brackets run from that bar), gives all of them: the 12 four-digit values to within 1.5e-04 and the four "p < 0.0001" as p < 0.0001 (the IGFBP2 values match with n = 8). With `pGL3-base` as the reference the E2-E4 values do not match (CXCR1: 0.7227, 0.6475, 0.9707 against 0.9844, 0.9954, 0.7730 printed). The reproduced CXCR1 and TNS1 values thus feed the statistics in the figure.
5. **No other sheet matches the stream.** 26 sheets, 199 numeric columns and 49,371 windows of six consecutive cells were compared with draws 0-2999 of seed 0; only `Fig.6f` matches (148 windows).
6. **The unreproduced groups match no window of the first 200,000 draws.** The best correlation of any nine-value window with IGFBP5 E1-E4 or IGFBP2 groups is 0.973-0.997 (the IGFBP2 E3 group, with its empty cell, was not tested), the level chance gives, against 1.000 for the IGFBP5 control.

## Not explained

- **IGFBP5 groups E1-E4 (P12:P47) and the whole IGFBP2 panel (W3:W47).** `screen/fig6f_igfbp5_igfbp2_columns.csv` (each group, pairs of groups and whole columns) was run through `rngdetect screen --gpu --deep` against every indexed generator and seed; only the IGFBP5 control matched (`screen/fig6f_igfbp5_igfbp2_columns.screen.json`). A correlation search of the first 200,000 seed-0 draws found nothing either (observation 6). They may be measurements, or drawn some other way.
- **The 76 draws in the gaps** (positions 9-17, 36-55, 74-120) and anything after position 174.
- **Why only the CXCR1 and TNS1 panels and the IGFBP5 control match.** Placeholder values kept for the panels without an effect, or padding of replicates, would fit; the files do not say.
- **The other sheets.** `Fig.6g` has the same layout and the same four genes but no window of it matches the stream (supporting observation 5).

## Open checks

- Whether the published Fig. 6f bars and dots are plotted from these cells (the p-values suggest so; the dots were not measured).
- Whether an earlier version (thesis or preprint) of these assays exists and contains the same numbers; none was looked for.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the Source Data file.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- Stream positions count `standard_normal` draws from `np.random.seed(0)` (0-based). The legacy generator makes normals in pairs and caches the second, so a call of odd length leaves a cached value for the next call; consecutive `np.random.normal` calls therefore read one unbroken stream.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2024_53692_MOESM13_ESM.xlsx [Fig.6f], column 'Fluc/Rluc' | `np.random.seed(0)`, then `np.random.normal(700, 80, 166)` | — | 121–165 | 45 of 45 |
| F1B2 | 41467_2024_53692_MOESM13_ESM.xlsx [Fig.6f], column 'Normalization' | `np.random.seed(0)`, then `np.random.normal(0.9731241862257634, 0.11121351471646636, 166)` | — | 121–165 | 0 of 45 |
| F1B3 | 41467_2024_53692_MOESM13_ESM.xlsx [Fig.6f], column 'Fluc/Rluc' | `np.random.seed(0)`, then `np.random.normal(40, 6, 36)` | — | 18–35 | 18 of 18 |
| F1B4 | 41467_2024_53692_MOESM13_ESM.xlsx [Fig.6f], column 'Fluc/Rluc' | `np.random.seed(0)`, then `np.random.normal(43, 7, 74)` | — | 56–73 | 18 of 18 |
| F1B5 | 41467_2024_53692_MOESM13_ESM.xlsx [Fig.6f], column 'Fluc/Rluc' | `np.random.seed(0)`, then `np.random.normal(300, 40, 175)` | — | 166–174 | 9 of 9 |
| F1B6 | 41467_2024_53692_MOESM13_ESM.xlsx [Fig.6f], column 'Normalization' | `np.random.seed(0)`, then `np.random.normal(1.0094039276148044, 0.13458420573075747, 175)` | — | 166–174 | 0 of 9 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `fig6f.csv` | the sheet `Fig.6f` of the Source Data file, transcribed (cached formula values for "Normalization") |
| `replay.py` | regenerates the cells with NumPy only, compares each, writes `compare.csv`; exits non-zero on any mismatch |
| `checks.py` | the supporting observations above (needs scipy; check 5 needs the workbook in `sources/`) |
| `compare.csv` | published, generated and diff for every reproduced cell |
| `screen/` | the screen's findings and the run on the unreproduced columns |
| `requirements.txt` | `numpy`, `scipy`, `openpyxl` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

`sources/` (not committed) holds the Source Data workbook and the article XML from the PMC Open Access bucket and Europe PMC, for local reference.

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This research was funded by the National Key R&D Program of China (Grant No. 2021YFD1300100 to H.Z.), the National Natural Science Foundation of China (Grant No. 32372868 to H.Z.), the STI2030–Major Projects (Grant No. 2023ZD0406404 to H.Z.), the earmarked fund for CARS–41 (Grant No. CARS–41 to H.Z.), and the Heilongjiang Postdoctoral Financial Assistance program (Grant No. LBH–Q20006 to H.Z.). The funding body did not have any influence on the design, analysis or reporting of the study."
