# Preregistration amendment: monitoring plan (dated 2026-11-11)

> Copy for this repository: references to internal files and to other studies by the author are replaced by neutral wording, and file
> names follow this repository. Nothing else is changed. Original sha256: WITHHELD.json.

**Status: author decision 2026-11-11, written before any data after the October 2026 cut-off were
pulled or seen.** This amends section 14 (revisit plan) of `preregistration/analysis_plan.md`, which stays
frozen at tag `prereg-p8-v1` (an internal name) and remains the audit record of the original plan. Nothing else in the
preregistration changes. Specification and simulation: internal decision log, entry of
2026-11-11; code `open_weight_lags.monitoring_and_chains` (`h1_design`,
`h2_design`; only the first is in this repository); output `v6_postfreeze.json` (not in this repository; see WITHHELD.json).

## Why

The original plan tested twelve new months at a time. Computed after the freeze with the frozen
functions, its first look could detect a mean lag different from six months only if the new mean lay
17–24 months away, could not establish "about six months", and could detect a change in grid or
capacity growth only beyond 0.7 or 0.2 log points a year. Its first H2a look read calendar 2027, so
2026Q4 fell in no look. Keeping a plan that cannot detect changes of the size the paper cares about
would not make future evidence informative.

## What stays

- R1 (the plan, section 14): each look tests the new data alone with the paper's decision rules; the
  pooled re-fit is reported beside it as a description; a conclusion changes only if both agree.
- Bonferroni over the L planned looks of each family, with Holm (H1) or BH (H2) inside each look.
- Labels, margins (Δ), estimands and successor sources (section 14) are unchanged.
- A refresh every 6 months (never less often than every 12) re-fits the frozen
  specifications on the longer record and checks projections. Refreshes between looks are
  descriptive: no verdict, so they add no test to correct for.

## What changes

1. **H1a test statistic.** EWC on the new months alone, with critical values size-adjusted by
   simulation at the look's T and ρ = 0.68 (the frozen series' lag-1 autocorrelation), so that each look
   holds its nominal level under the persistence the frozen series showed.
2. **H2b, H2c look statistic.** The k complete December-to-December log growth rates of the new data:
   their mean minus the frozen pre-break mean growth γ̂, with se = √(s²/k + se(γ̂)²), s the sd of the
   pre-break annual growth rates, and a t reference with (pre-break years − 1) df.
3. **H2a look statistic.** The frozen `look_poisson` on quarters from **2026Q4** onwards (closing the gap).
4. **Schedules**, chosen by the rule fixed in the internal decision log before the simulation (highest mean
   power at ±Δ; last look by 2031-11; ties to fewer and earlier looks):

| Family | Looks (new months from 2026-11) | Data through | L | Level per look |
|---|---|---|---|---|
| H1 (H1a, H1b; Holm inside) | 36 | 2029-10 (Epoch Hub pull on the first business day of November 2029) | 1 | 0.05 |
| H1c | — | — | — | descriptive at every refresh |
| H2 (H2a–c; BH inside) | 36 and 60 | 2029-10 and 2031-10 (Drugs@FDA, EIA-860M, G.17 releases containing those months) | 2 | 0.10/2 |

## What the design can detect (simulation and approximation; no outcomes)

**H1** (5,000 replications per cell, AR(1) ρ = 0.68, marginal sd 3.41 months = the frozen series' sd;
size-adjusted EWC; union rule for H1b; Holm inside, Bonferroni across looks):

| Schedule | Power, H1a at ±3 months | Power, H1a at ±4.5 months | Power, H1b at ±2 or ±4 months a year | Size (any rejection, no change) |
|---|---|---|---|---|
| 36 (chosen) | 0.30 | 0.58–0.61 | 0.00 | 0.023 |
| 24, 36 | 0.21–0.22 | 0.45–0.46 | 0.00 | 0.023 |
| 18, 36 | 0.22–0.23 | 0.46–0.47 | 0.00 | 0.023 |
| 12, 24, 36 | 0.17–0.19 | 0.38–0.40 | 0.00 | 0.022 |

Even the best schedule detects a three-month change in the mean lag only about three times in ten, and
the union rule for the trend cannot detect a trend of 2 or 4 months a year in 36 new months. This is
stated now so that an inconclusive look is read as uninformative, not as no change.

**H2** (normal / noncentral-t approximations with the frozen fits; looks treated as independent; BH's
first-step level 0.10/(3L)):

| Schedule | H2a at ±0.10 | H2b at ±0.10 | H2c at ±0.10 | H2c at ±0.20 | Mean power at ±Δ |
|---|---|---|---|---|---|
| 24 | 0.59 | 0.04 | 0.10 | 0.33 | 0.24 |
| 36 | 0.68 | 0.05 | 0.17 | 0.57 | 0.30 |
| 24, 48 | 0.82 | 0.05 | 0.20 | 0.69 | 0.36 |
| 36, 60 (chosen) | 0.88 | 0.05 | 0.27 | 0.84 | 0.40 |
| 12, 24, 36 | 0.81 | 0.03 | 0.12 | 0.48 | 0.32 |

The grid series (H2b) stays essentially undetectable at any schedule within five years; drug approvals
(H2a) become testable; the capacity index (H2c) only for changes about twice the margin.
