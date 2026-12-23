# Correction, 22 December 2026: the ECI interval is a 90% interval

Written before the corrected numbers were computed. Approved by the author on 22 December 2026. File and
function names follow this repository.

**Error.** Epoch publishes the ECI with 90% intervals. The preregistration (section 4, item 1) and the frozen
function `lag.eci_sd` read them as 95% intervals: sd = (CI high - CI low) / (2 x 1.959964). Evidence, from
the vintage of record (sha256 8c460ae734...): `eci_bootstraps.json` states `ci_level: 0.9`, and the 5th and 95th
percentiles of its 500 samples per model equal the published ends for all 269 models with an interval (largest
difference 0.005, the rounding); the 2.5th and 97.5th do not (up to 7.4 points).

**Rule.** The only change is the divisor: sd = (CI high - CI low) / (2 x 1.6448536269514722). The point scores, seeds,
number of draws, random streams, windows, estimators and decision rules stay as they were. One run; its numbers
replace the printed ones whatever they are.

**What is recomputed.** Everything that reads the draws or this sd: the primary lag's Newey-West-Rubin intervals, the
H1b union interval and p-value (its standard errors contain the between-draw variance), the Holm p-values, the same
quantities for the other-lab lag and the unrestricted, Chinese and US rows, Epoch's catch-up rule, the score-only
distribution, the correlated-error sensitivity, and the H1b tipping points. The point-series results (all mean lags
except Epoch's rule, the EWC intervals, catch-up times, single-benchmark and LMArena rows) and all of H2 and S3-S5
do not read it.

**Known and not changed.** Epoch's samples are not exactly normal, many intervals are asymmetric around the score, and
the samples are correlated across models. The preregistered independent normal draws are kept.

**Code.** The frozen module is not edited. `src/open_weight_lags/corrected_draws.py` first reproduces the stored numbers
with the old divisor and stops if they differ, then runs the new divisor once. Output:
`postfreeze/corrected_draws.json`.
