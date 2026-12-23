# Pre-registration: Paper 8, Who Pays for the Frontier? Followers, open weights and the limits of frontier value

> Public copy, 22 December 2026. The plan is unchanged from the frozen file except in two marked places, where values that rest on
> Artificial Analysis token counts are withheld. Original sha256: WITHHELD.json. Files under `docs/` and other papers' plans are internal.

**Status: Approved text, not yet frozen.** Drafted 2026-10-28 by Claude. The author decided every
open item (Q1–Q13) on 2026-10-28 (appendix A; docs/decisions.md). Q5 and Q12 were decided
differently from the draft's proposal: the H1a reference lag is 6 months, and H2 is secondary. Text
that depends on a decided item still carries its [Q#] mark for traceability. The freeze follows
Paper 1's freeze and this paper's dry run (section 0.1).
The prior-art audit (docs/research_notes/prior_art_audit_p1_p8_p11_p12.md, Paper 8) led to four
further author decisions on 2026-10-28 (P8-AD1 to P8-AD4: Krasnov's estimates disclosed, an
Epoch-rule robustness lag, the novelty sentence and the Paper 8b seed, an alternative phase-success
scenario) and to citation fixes. Each change is marked "(author decision 2026-10-28, prior-art
audit)". None changes a hypothesis, reference value, margin or family.
Numbers that the layout check or the dry run must supply are marked [layout] or [dry run]. Nothing
in this document was chosen after looking at outcomes; section 0.2 lists everything that has been
seen.

Sources of design rules: docs/HANDOFF.md (binding; item 9 fixes the hypotheses), docs/program_plan.md
(Paper 8), docs/econometrics_standards.md (ES; rules 3a and 8), docs/revisit_policy.md (RP),
preregistration/README.md, docs/figure_style.md, and preregistration/p1_task_cost.md (P1-PR),
p1_historical_comparison.md, p3_worker_race.md, p11_room_to_cut.md, p12_timing.md and
p2_new_work.md as models. Background: docs/research_notes/capability_diffusion.md,
cost_of_intelligence.md, costs_financing.md, loving_grace_bottlenecks.md, release_calendar.md (RC).

**Summary of what the design can and cannot show.** HANDOFF item 9 fixes three hypotheses. **H1,
a shrinking frontier market:** followers and open-weight models cover most tasks within months of
the frontier. **H2, frontier value beyond human tasks, limited by physical and regulatory
throughput:** clinical trials, fabs and the grid set the pace at which value beyond existing human
tasks can be realised. **H3, demand feedback**, is tested in Paper 9 and is not preregistered here
(section 1.3). The design tests H1 with two confirmatory parts and one descriptive part: how many months the best open-weight
model trails the frontier on the Epoch Capabilities Index (H1a), whether that lag is shortening or
lengthening (H1b), and the usage-weighted share of tasks on which an open-weight model is at least
as cheap per completed task as the frontier model (H1c, Paper 1's cost unit; descriptive since the author decision of 2026-11-02, item 3). The confirmatory family is H1 alone (Holm over H1a and H1b). H2's throughput premise is examined
**as a secondary family** (author decision Q12, 2026-10-28). It uses breaks in the growth of three
throughput series after November 2022: FDA novel approvals, US generating capacity entering
service, and US semiconductor capacity (H2a–c). H2 is reported in full with Benjamini–Hochberg
q-values at 10%.

**H2 has essentially no power, and this is stated first wherever H2 is reported.** H2a and H2b
can detect only accelerations several times their margin. H2c has more power, but its series is a
smoothed Federal Reserve estimate.

**The H1 series are short too.** On the dry-run numbers in section 12 (real layout, 2026-11-05):
- H1a can detect a lag longer than the 6-month reference if the true mean lag is above about
  9–10.5 months, and a lag shorter than 6 months only if it is below about 1.5–3 months. Under high
  persistence its interval under-covers.
- H1b and H1c can detect only large effects (neither reaches 80% power at 2Δ).

**An inconclusive label is the expected outcome for H1b, H2a and H2b under a true effect of the
size of its margin. It will be read as such, never as "no effect".** The plan's revenue-based ways to fail (frontier
revenue against frontier cost) rest on leaked or aggregator figures for private labs. They are
reported as labelled ranges, with no verdict (section 10.3; Q3). The financing block (capex,
spreads, correction scenarios for Papers 11 and 12) goes to a separate, later Paper 8b
preregistration (section 18; Q4). Paper 11's expectation of correction probabilities from Paper 8
is an open dependency until 8b is frozen and run.

## 0. Procedure, freezing and what has been seen

### 0.1 Freeze procedure

This follows preregistration/README.md and the Paper 12 procedure (p12_timing.md §0.1). It
includes the Paper 11 lesson that real-data loaders are written before the tag.

1. **Approve.** The author approves this document (PR review). Every Q-item was decided on
   2026-10-28 (appendix A).
2. **Paper 1 first.** H1c uses Paper 1's components (prices, tokens per task, success model,
   frontier model). Paper 8 is frozen only after `prereg-p1-v1` exists. It reuses Paper 1's frozen
   modules unchanged. Any change Paper 8 needs in them is made through a Paper 1 deviation, never
   silently.
3. **Layout check, before any outcome is computed.** The ingest code pulls each new source of
   section 3 once, with its sha256 in data/provenance.jsonl and an entry in config/sources.yaml.
   The layout test reads and prints only:
   - file names, sheet and column names;
   - category labels (accessibility, organisation, application type, energy source, phase);
   - row counts, date ranges and missingness counts.

   It does **not** print or compute:
   - any ECI value, capability rank, lag or coverage share;
   - any approval, trial, capacity or queue count by period;
   - any growth rate.

   What was read is logged in docs/decisions.md.
4. **Dry run on simulated outcomes** (section 13). All analysis code runs end to end on simulated
   values with the real files' shapes, dates and missingness, with known lags, trends, coverage
   shares and breaks. Pass criteria are fixed in section 13.
5. **Precision** (section 12) is computed in the dry run and written here. The provisional numbers
   are replaced; the margins Δ are not.
6. **Freeze.** The approved document, the analysis code including loaders, and
   `config/p8_prereg.yaml` are merged to main and tagged `prereg-p8-v1`. The config holds the
   window, the cut-off rule, accessibility classes, organisation map, series ids and the break
   date. The tag, its commit and the document's sha256 are logged in docs/decisions.md. Data
   cut-off: the last full month before the tag, as Paper 1's C1.
7. **Guarded runner.** `ailabor.analysis.p8_run` refuses to start unless:
   - the tag exists and its hash is logged;
   - the frozen files are unchanged since the tag;
   - `prereg-p1-v1` exists.

   This is the same guard as for Papers 1, 3, 11 and 12. Any later change is a deviation, logged
   with its date and reason. It is reported beside the frozen result, never instead of it.
   Analyses not listed here are exploratory.

An external registry (OSF, AEA) is the author's call, as for Paper 3.

**Compute note for this draft.** The draft was written while another job used the program's 12
cores. No simulation, estimation or test suite was run. The only computation was single-core reads
of file structure, listed in section 0.2.

### 0.2 Already seen (before this document)

These are known to the author of the design or of this document. They cannot be unseen, and no
design choice below was tuned to them.

**Published figures in the program plan and notes** (program_plan.md, Paper 8 and the
cost-of-intelligence background; costs_financing.md; capability_diffusion.md):
- Chinese open-weight models "trail the US frontier by about 4–7 months on Epoch ECI" and are
  priced about 3–12× lower.
- Their OpenRouter token share rose from under 1.2% to about 51–61% (aggregator figures,
  unverified).
- On Vercel, DeepSeek has about 17% of tokens and about 1% of revenue (unverified).
- The market-average price fell about 42% in 10 weeks (Jefferies/Silicon Data via SCMP,
  unverified).
- The fixed-capability price falls about 2.3 log points a year (range 0.7–3.7). The frontier price
  is flat or rising (about 3–18× a year, MIT FutureTech).
- Lab compute is 54–62% of costs. Labs spend 2–3× revenue. Capex is about $750 billion in 2026.
- A Hall–Jorgenson user cost of 0.22 at AA with book life against 0.36 at BBB− with economic life.
- The flagship's open-weight lag: central 4–7 months, scenario range 2–14 months.
- Fab builds take 2–3 years; grid interconnection takes a median of over 5 years.
- Every unverified financing figure in the plan's "Verify these before citing" list: OpenAI and
  Anthropic revenue, margins and commitments; Oracle ratings and CDS; bond totals. None is used
  for any choice below.

**The hypotheses' wording** in the plan, including its "L from 2 to 14 months" scenario range.
The H1a reference value (6 months) is not taken from the plan's 4–7-month estimate (section 2).

**Paper 1 (by reference).** Everything P1-PR §15 and papers/p1_task_cost/analysis/METHODS.md §13
list as inspected:
- schemas, row counts and date coverage of the Zhu panel, crosswalk and index files, LiteLLM,
  OpenRouter, the Epoch Hub tables, ECI, the AEI and METR files;
- the presence of the four reference models;
- the counts of eligible models per month.

No Paper 1 price, cost, rate, θ, ECI or success value has been seen. Paper 1 is approved and not
frozen; none of its results exist. The published rates Paper 1 lists in its preamble are known.

**Structure read for this draft (2026-10-28, single-core, no values):**
- The member names and sizes of the Epoch Benchmarking Hub zip pulled on 2026-10-23 (about 90
  benchmark CSVs).
- Column names and row counts of three tables:
  - `epoch_capabilities_index__eci_scores` (270 rows: model, display name, ECI, ECI CI low and
    high, date, organisation, country, model accessibility, accessibility group, model versions);
  - `model_metadata` (1,172 rows: model version, model group, date, display name, organisation,
    country, accessibility, training compute);
  - `benchmark_metadata` (91 rows).
- The ECI table's date range: 2023-02-24 to 2026-10-15.
- The category labels of ECI accessibility:
  - "API access";
  - "Open weights (unrestricted)", "Open weights (restricted use)", "Open weights
    (non-commercial)";
  - "Hosted access (no API)", "Limited access", "Unreleased", "Unknown";
  - groups "Closed weights", "Open weights", "Other".

  The model-metadata labels are the same, plus missing.
- Column names of the Zhu panel and crosswalk. They include `open_weights` and
  `model_release_date` in the panel, and `theta` and `se_theta` in the crosswalk.
- Column names of the OpenRouter snapshot.

No counts by category were computed and no ECI, θ or date of any model was read.

**General knowledge of the drafter (from training, not from the data).** Well-known model
releases, for example:
- GPT-4 (March 2023);
- o1 (September and December 2024);
- DeepSeek-R1, an open-weight reasoning model (January 2025), widely reported as close to o1;
- Llama and Qwen open-weight releases.

Paper 1 already uses 2024-09 and 2025-01 as known break dates. This knowledge implies that
open-weight lags of a few months have occurred at least once. It is part of what was known when the
6-month reference was chosen (see the disclosure above).

**Prior art read while verifying citations (2026-10-28; section 15).** The numbers in the papers
and reports cited there. **Among them are published estimates of the very quantity H1a measures:**
- Epoch AI: open models lag closed ones by 5–22 months on benchmarks (2024 report; about a year
  central);
- 3.5 months on ECI (90% CI 1.1–5.3) in October 2025, rounded in its title to "around 3 months"
  (corrected; author decision 2026-10-28, prior-art audit);
- 4 months and about 8 ECI points since January 2026 (May 2026);
- the same May 2026 piece states that if the open model's point estimate had to be strictly higher
  (a point-estimate catch-up rule, closer to this document's record curves), its January–May 2026
  lag "would grow to six months". Epoch's headline rule instead declares catch-up when the frontier
  model is not significantly better than the open model (the open model outperforms it in at least
  5% of paired bootstrap samples); the October 2025 piece uses a "not statistically significant"
  rule. That six months equals the H1a reference. This sensitivity was not listed in this section
  before the audit; it is disclosed now (author decision 2026-10-28, prior-art audit);
- Chinese models trail the US frontier by 7 months on average, range 4–14 (January 2026);
- frontier performance reaches single consumer GPUs after 6–12 months;
- Krasnov, "Valuing Anthropic and OpenAI Under Model Distillation: The Lead over Open-Weight Models
  Implied by AI Lab Valuations, 2024–2026", SSRN, doi 10.2139/ssrn.7654759 (Crossref abstract
  deposited 2026-10-26; seen 2026-10-28 in the prior-art audit; full text not read): a lab's ECI
  lead over the best open-weight model of "about 1 month for Anthropic through 2025 and 7.7 months
  in October 2026"; a capability price premium on OpenRouter that decays with a time constant of
  6.9 months (90% interval 5.2–11.0); closed weights priced at 2.6× equally capable open weights;
  one month of lead worth 2–13% of a lab's value (author decision 2026-10-28, prior-art audit). It was seen after this document's
  approval and before any Paper 8 computation or the freeze. The H1a reference (6 months), the
  margins and S2 are unchanged.

Others seen:
- the AI Index 2025 closed-over-open Arena lead of 8.04% (January 2024) to 1.70% (February 2025);
- the AI Index 2026 statement that "as of March 2026 Anthropic's top model leads by just 2.7%", a
  US-vs-China score gap, not an open-vs-closed gap (author decision 2026-10-28, prior-art audit);
- Demirer et al.'s open models "about 90% cheaper" than closed models of comparable intelligence;
- fixed-performance prices falling 5–10× a year while frontier running cost rises 3–18× a year
  (Gundlach et al.);
- Wong–Siah–Lo's 13.8% overall Phase I-to-approval success;
- Jayatunga et al. (2024): AI-discovered molecules with Phase I success of 80–90% and Phase II about
  40% on a small sample (author decision 2026-10-28, prior-art audit);
- DiMasi et al.'s $2,558 million capitalised cost per approval;
- LBNL's 2025 edition: about 1,400 GW of generation and 890 GW of storage in queues, a median of
  over 4 years to operation for 2018–2024 projects, and 13% built and 77% withdrawn for 2000–2019
  requests.

**Disclosure for the H1a reference (author decision Q5, 2026-10-28).** The reference lag of
**6 months** was chosen by the author **knowing the published Epoch estimates of 3–7 months** above.

The draft had proposed 12 months, the boundary of the hypothesis's wording ("within months"
against "a year or more"). Against the published estimates, 12 months would have made "lag shorter
than a year" a near-foregone label. That test could in practice fail in only one direction.

Six months sits inside the range of published estimates, so the test can fail either way:
- a lag detected above 6 months goes against H1 as worded;
- a lag detected below it goes for H1.

The reference was not tuned to any Paper 8 computation, because none exists. It *was* chosen with
the published estimates in view, and readers should weigh it accordingly. Section 12 states
honestly that, at the provisional precision, only the "longer than six months" side is practically
reachable. (Updated 2026-11-05: at the dry-run precision on the real layout, the
shorter side is reachable only if the true lag is below about 1.5–3 months; section 12.)

None of the other numbers sets a margin. Krasnov's 7.7 months and Epoch's point-estimate
sensitivity of about 6 months were added to this section after the reference was decided; the reference is not
changed in response to either, because changing it after seeing them would be the tuning this
document forbids (author decision 2026-10-28, prior-art audit).

**Seen after approval, before the freeze (2026-11-04 to 2026-11-05).**
- Paper 1's frozen real run (2026-11-04, `prereg-p1-v1`) and its revision (PR #138, deviations
  4–6) exist on main, and the author has seen their results. The sessions that built Paper 8's
  pre-freeze code did not read Paper 1's findings files. Paper 1's results are rates and levels of
  cost per task; no Paper 8 margin, reference or rule was changed after they existed. The token
  rule of 2026-11-05 (sections 1.2, 6.3, 11) follows from Paper 1's revision (benchmark-sized
  token counts; the AEI human-with-AI time in minutes) and was decided by the author.
- At the manual LBNL layout check of 2026-11-04 the first rows of the workbook's summary sheet
  "02. Data Sample by Region" (cross-sectional request counts and GW by region at end-2025) and
  the overall status counts were displayed (docs/decisions.md). No S4 series by period was shown.

**Paper 11 and 12 context.** Paper 11's grid and its rule that Paper 8 supplies cell weights only.
Paper 12's AI-bust definition (a 40% fall from the trailing 24-month peak of the value-weighted AI
portfolio). The ICE BofA spread pull's coverage (2023-10-24 to 2026-10-22). No spread value has been
seen.

### 0.3 Not seen

None of the following has been seen:
- any ECI value, organisation-by-date ranking, lag or catch-up time;
- any open-weight flag tabulated against capability or price;
- any H2 throughput series:
  - no FDA approval list;
  - no ClinicalTrials.gov record;
  - no EIA-860M file;
  - no LBNL queue file;
  - no Federal Reserve G.17 capacity series;
  - no Census construction-spending value.

None of the H2 sources has been downloaded.

## 1. Question, scope and estimands

### 1.1 Question

From program_plan.md, Paper 8: is there enough market to pay for the frontier? If followers and
cheaper open-weight models do, within months, what the frontier did, the share of tasks that
*need* the frontier may be shrinking while frontier costs rise. If instead frontier value comes
from things no human did, that value may be paced by physical and regulatory throughput rather than
by capability. The plan's condition is

```math
\Pi^F_t = \sum_i v_{i,t}\, m_{i,t}\, \mathbf{1}\!\left[\kappa_i > \kappa^F_{t-L}\right],
\qquad
\text{frontier advances at } t \iff \mathbb{E}_t \sum_{s \ge 0} \beta^s \Pi^F_{t+s} \ge C^{\text{train}}_t + r^{\text{fin}}_t K^F_t .
```

The terms are:
- v<sub>i</sub>: the value of task i;
- m<sub>i</sub>: the margin the frontier captures on it;
- κ<sub>i</sub>: the capability it requires;
- κ<sup>F</sup><sub>t−L</sub>: the capability followers already supply.

This paper measures the parts of the condition that public data can measure. H1 concerns how fast
the indicator switches off (L) and for what share of tasks. H2 concerns whether the throughput that
new high-κ value must pass through speeds up.

### 1.2 Definitions shared with Paper 1 (not changed here)

- **Cost per completed task** (HANDOFF decision 3; P1-PR §1, eq. 1; METHODS §2):
  c<sub>m,j</sub>(t) = 4 p<sub>m</sub>(t) n<sub>m</sub> r<sub>f(j)</sub> / (10<sup>6</sup> s<sub>m,j</sub>).
  - p<sub>m</sub>(t) is the real list price (Zhu panel, `price_flag == "observed"`, 3:1 blend,
    CPI-U, USD of 2026-08).
  - n<sub>m</sub> is output tokens per task.
  - r<sub>f</sub> is the AEI relative token intensity of the task's duration family.
  - s<sub>m,j</sub> = Λ(α<sub>m</sub> + β<sub>m</sub> log<sub>2</sub> d<sub>j</sub>) is the METR
    logistic, θ-mapped (P1-PR §4.3), with the eligibility floor s ≥ 0.1.
- **Frontier model** (P1 review fix A8): each month, the highest-θ model with a defined cost, at
  its own cost. The success floor is not applied.
- **Tasks and weights** (P1 B4, B5): O\*NET tasks in the AEI files, with AEI usage shares
  (`onet_task_pct`, 2026-02 release, fixed) as weights.
- **AEI human-with-AI time** (program rule, author decision 2026-11-05): Paper 8 uses none (H1c
  is Paper 1's autonomous-mode cost; no verification time enters). Should any later step use it,
  the field is read in minutes and divided by 60 (Paper 1 deviation 6), never in Paper 1's frozen
  hours reading.
- **Window** (P1 B8): the per-task window 2024-12 to the Zhu end (2026-08), T ≈ 21. LiteLLM is the
  successor source (R2).
- **Capability scales** (P1 B2): Zhu θ (primary in Paper 1) and the Epoch Capabilities Index (ECI;
  Paper 1 robustness check 10).

Paper 1's check 17 groups labs as "US frontier", China and other. Those are lab labels, not
capability, and the "US frontier" group includes Meta. **Paper 8 does not reuse them as
definitions of frontier or follower.**

### 1.3 New definitions (Paper 8)

All dates are the ECI table's `date` (Epoch's release date). Months are calendar months, and t is a
month end.

- **Publicly usable model** [Q2]: ECI accessibility "API access", any of the three "Open weights"
  labels, or "Hosted access (no API)". "Limited access", "Unreleased" and "Unknown" are excluded,
  because a model nobody can buy does not cap a price.
- **Open-weight model** [Q2]: ECI accessibility group "Open weights" (unrestricted, restricted use
  and non-commercial). The unrestricted-only class is a robustness check.
- **Frontier level** F(t): the highest ECI among publicly usable models with date ≤ t.
- **Open-weight level** O(t): the highest ECI among open-weight models with date ≤ t.
- **Leader** ℓ(t): the organisation of the model that attains F(t). **Follower level**
  F<sub>−ℓ</sub>(t): the highest ECI among publicly usable models with date ≤ t from organisations
  other than ℓ(t). It covers closed and open followers alike (secondary, section 10). **Models
  with no organisation** (17 in the ECI table of record) count in F(t) and O(t) but are neither
  leader nor follower (author decision 2026-11-05; disclosed beside L<sub>F</sub>).
- **Open-weight lag** (months; the horizontal gap between the two record curves):

```math
L_O(t) = t - \min\{\, s \le t : F(s) \ge O(t) \,\}
```

  This is how many months ago the frontier was where open weights are now. It is defined for every
  t once an open-weight model exists, so it needs no censoring. It is 0 when an open-weight model
  holds the frontier. L<sub>F</sub>(t) is the same with F<sub>−ℓ</sub>(t) in place of O(t).
- **Catch-up time of a frontier record** (secondary, event form): for each month s<sub>e</sub> in
  which F rises, τ<sub>e</sub> = min{t ≥ s<sub>e</sub> : O(t) ≥ F(s<sub>e</sub>)} − s<sub>e</sub>.
  It is right-censored at the cut-off if no open-weight model has reached F(s<sub>e</sub>) yet.
- **Open-weight cost coverage** of task j at month t: an open-weight model covers task j if the
  cheapest eligible open-weight model per completed task is no dearer than the frontier model on
  that task:

```math
\text{cov}_j(t) = \mathbf{1}\!\left[\min_{m \in \mathcal{O}(t),\, s_{m,j} \ge 0.1} c_{m,j}(t) \;\le\; c_{m^*(t),\,j}(t)\right],
\qquad
C_O(t) = \sum_j w_j\, \text{cov}_j(t).
```

  Here 𝒪(t) is the set of open-weight models with an observed first-party price in month t, with
  the open-weight flag taken from ECI accessibility (Zhu's `open_weights` as a check [Q2]).
  m<sup>*</sup>(t) is Paper 1's frontier model, and w<sub>j</sub> are the AEI usage weights.
  1 − C<sub>O</sub>(t) is the usage-weighted share of tasks for which the frontier is strictly the
  cheapest way to get the task done, that is, the tasks that still *need* the frontier.

### 1.4 Estimands

| | Estimand | Unit |
|---|---|---|
| H1a | θ<sub>1a</sub> = L̄<sub>O</sub> − 6: the mean open-weight lag over the window, minus the 6-month reference | months |
| H1b | θ<sub>1b</sub>: the linear trend in L<sub>O</sub>(t) | months per year |
| H1c | θ<sub>1c</sub> = C̄<sub>O</sub> − 0.5: the mean open-weight cost-coverage share over Paper 1's per-task window, minus one half ("most tasks") | share |
| H2a (secondary) | δ<sub>a</sub>: the change, after November 2022, in the trend growth of FDA novel approvals (CDER new molecular entities and new therapeutic biologics) | log points a year |
| H2b (secondary) | δ<sub>b</sub>: the same for US utility-scale nameplate generating capacity entering commercial operation (EIA-860M) | log points a year |
| H2c (secondary) | δ<sub>c</sub>: the same for US semiconductor manufacturing capacity (Federal Reserve G.17 capacity index, NAICS 3344) | log points a year |

None of the H2 estimands is the causal effect of AI. Each is a change in a throughput rate across
the November 2022 date (ES "Known breaks"). The Inflation Reduction Act (August 2022) and the CHIPS
and Science Act (August 2022) fall within three months of that date and are confounded with it for
H2b and H2c (section 6.3). H2's premise is about whether throughput speeds up, whatever the cause,
so the confound limits attribution, not the test.

**H3 (demand feedback).** It is tested in Paper 9 (HANDOFF item 9). This document fixes only the
hand-off. Paper 9 receives H1's lag distribution and coverage path as inputs and adds nothing
here.

**Out of this document; to the later Paper 8b preregistration** (section 18; Q4):
- the financing block: capex, debt, spreads, rating events, distress probabilities;
- the correction probabilities that Paper 11 uses as cell weights;
- the term structure from Paper 12;
- the expectations and bubble comparisons.

## 2. Hypotheses, margins and decision rules

All tests are two-sided. No direction is presumed:
- open weights that trail by more than six months are as reportable as open weights that trail by weeks;
- a lag that is lengthening is as reportable as one that is shortening;
- a frontier that is still the cheapest choice for most tasks is as reportable as the opposite;
- throughput that accelerates is as reportable as throughput that does not

(HANDOFF decision 1).

| | Estimand | Null | Δ (source) [Q5] | Data | How it can fail |
|---|---|---|---|---|---|
| H1a lag level | θ<sub>1a</sub> (months) | L̄<sub>O</sub> = 6 | 3 months. Design benchmark: one quarter, the reporting cycle of frontier labs' customers and of the plan's scenario steps (the plan's grid spans 2–14 months). The reference value of 6 months was decided by the author on 2026-10-28, knowing the published 3–7-month estimates, so that the test can fail either way (section 0.2) | ECI | H1 (as worded) fails if L̄<sub>O</sub> is detected above 6 months: open weights trail by more than half a year on average |
| H1b lag trend | θ<sub>1b</sub> (months per year) | 0 | 2 months per year. Design benchmark: enough to move the lag across the plan's central 4–7-month band in 1.5 years, which changes the flagship's markup-collapse age by more than a quarter | ECI | A shrinking frontier market needs the lag not to lengthen. H1 fails in its dynamic form if a lengthening is detected |
| H1c cost coverage | θ<sub>1c</sub> (share) | C̄<sub>O</sub> = 0.5 | 0.10. Design benchmark: a tenth of usage-weighted tasks, the smallest shift in the frontier's addressable task share worth stating (rule 8.1, design benchmark) | P1 components, ECI accessibility | H1 fails if C̄<sub>O</sub> is detected below 0.5: the frontier remains the cheapest way to complete most (usage-weighted) tasks |
| H2a trials and approvals (secondary) | δ<sub>a</sub> | 0 | 0.10 log points a year (all H2). Design benchmark: a tenth faster growth per year, a modest fraction of the "compressed century" acceleration that unbounded frontier value implies (Amodei 2024, section 15); it is not taken from any series | Drugs@FDA | H2's throughput limit fails for the sector if an acceleration is detected (δ > 0, BH q < 0.10) |
| H2b grid (secondary) | δ<sub>b</sub> | 0 | 0.10 | EIA-860M | As H2a |
| H2c fabs (secondary) | δ<sub>c</sub> | 0 | 0.10 | Fed G.17 | As H2a |

**Decision rule for every H (labels as a column, never the headline; ES rule 8).** The
confirmatory family is H1a and H1b: α = 0.05, Holm-adjusted over the two (section 7; Q6; H1c
left the family by the author decision of 2026-11-02, item 3). **H1c is descriptive**: its point
estimate and 90%/95% intervals are reported with their position relative to 0.5 and ±Δ, with no
label and no adjusted p-value (the dry run gave it power below 0.03 at Δ and over-covering
intervals).
H2a, H2b and H2c are a secondary family. They get the same three labels, with Benjamini–Hochberg
q-values at 10% in place of Holm (Q12), as Paper 2's secondary family.
- *Detected* (with its sign, whichever it is): adjusted p < 0.05 (H2: q < 0.10). For H1a the
  labels read *lag shorter than six months* / *lag longer than six months*. For H2 they read *throughput accelerating* /
  *throughput slowing*.
- *No difference of practical size*: the 90% interval lies inside (−Δ, +Δ) (two one-sided tests at
  5%). For H1a this reads *about six months*. For H2 it reads *no
  acceleration of practical size*.
- *Inconclusive*: neither. It is reported as such, never as "no effect".

Every result leads with:
- the point estimate;
- its 90% and 95% intervals;
- the raw and adjusted p-values (Holm for H1, BH for H2);
- Δ with its source, and the interval's position relative to 0 and ±Δ;
- the MDE and power at Δ from the dry run.

**How H1 can fail (HANDOFF: "each has a stated way to fail").** H1 says followers and open-weight
models cover most tasks within months. It fails if:
- (H1a) open weights trail by more than six months on average; or
- (H1c, descriptive) the frontier is still the cheapest way to complete most tasks (read from its
  interval, without a label); or
- (H1b) the lag is detected to be lengthening.

If H1a and H1c both go H1's way, H1 holds as stated. If they disagree, the paper says which part
holds. The capability lag and the cost coverage answer different questions (whether followers *can*
do the task, and whether they are *cheaper* at it).

**How H2 can fail (secondary; no power, stated first).** H2 says frontier value beyond human tasks is limited by throughput. If
throughput accelerates by more than Δ in a sector (detected), the limit is not binding there at
current speeds. If it does not accelerate (*no acceleration of practical size*), the premise holds
for that sector. H2 also has a failure route the throughput tests cannot reach: the plan's "H2
fails if frontier revenue tracks only substitution for existing human tasks". It needs revenue by
task type, which no public source provides. It is reported descriptively (section 10.3), with no
verdict.

**What a "no acceleration" result does not show.** It does not show that AI had no effect on
throughput, nor that frontier value is small. H2's premise concerns the rate at which value can be
realised. The interpretation section states this beside every H2 label.

## 3. Data

### 3.1 Sources, licence and access

None of the new sources below needs an account, payment or registration (checked 2026-10-28;
section 15 lists what was checked and how). All are pulled by `ailabor.ingest.p8` at the layout
step (section 0.1, step 3), never before the author approves this document.

| Source | Use | Licence / redistribute | Access | Status |
|---|---|---|---|---|
| Epoch AI, Benchmarking Hub (incl. ECI scores and model metadata), `benchmark_data.zip` | H1a, H1b, H1c (open-weight flag), secondary lags | CC BY 4.0; attribution | public download, no account | pulled 2026-10-23 for Paper 1; re-pulled at the layout step (P1 B19) |
| Epoch AI, "AI models" database (all/notable/frontier models; accessibility, release date) and the standalone `eci_scores.csv` | cross-check of release dates and accessibility [Q2] | CC BY 4.0 (stated on epoch.ai, checked 2026-10-28 by the verification pass) | public CSV, no account | not pulled |
| LMArena leaderboard history (Hugging Face `lmarena-ai/leaderboard-dataset`) | robustness lag on a human-preference scale (section 9) | CC BY 4.0 (dataset card, checked 2026-10-28) | public, not gated | not pulled |
| Zhu (2026) price panel v1.0.1 and crosswalk | H1c prices, tokens, θ | CC BY 4.0 (data), MIT (code); but see Artificial Analysis | Zenodo, public | pulled for Paper 1 |
| LiteLLM registry | H1c successor prices (R2) | MIT outside `enterprise/` | GitHub, public | pulled for Paper 1 |
| METR Time Horizons 1.1 | H1c success model (via Paper 1) | **no licence found**: analysis only; ask before publishing derived data (docs/permissions.md row) | public | pulled for Paper 1 |
| Anthropic Economic Index (AEI) | H1c task list, durations, weights | CC BY (data), MIT (code) | Hugging Face, public | pulled for Paper 1 |
| Artificial Analysis (upstream of Zhu's tokens per task) | H1c tokens per task (via Zhu) | own terms forbid redistribution: **open issue**, as Paper 1 B18 | not accessed directly | — |
| OpenRouter models snapshot | none. Token-volume rankings would be the spending-mix evidence (section 10.2) | **no licence**; terms bar scraping (s7): **open issue**; the Data API needs an account | public endpoint (models only) | not used (decided Q7, 2026-10-28: no contact or account; revisit only if permission is granted) |
| FDA, Drugs@FDA data files (application and submission tables: original approvals of NDA chemical type 1 and of new BLAs) | H2a | US government work, public domain | fda.gov download, no account | not pulled |
| FDA CDER "Novel Drug Approvals" annual lists | H2a cross-check (CDER's own NME/new BLA count) | public domain | fda.gov pages | not pulled |
| ClinicalTrials.gov API v2 (NLM) | secondary S3 (upstream: industry Phase 1 starts; phase durations) | NLM terms: public, attribution; no redistribution limit beyond the stated terms (to be confirmed at pull) | public API, no key | not pulled |
| EIA-860M, Preliminary Monthly Electric Generator Inventory | H2b | US government work, public domain | eia.gov xlsx, no account | not pulled |
| LBNL "Queued Up" interconnection-queue data | secondary S4 (queue entries, durations) | LBNL page terms (to be confirmed at pull; [Q8]) | public download (2025 edition) | not pulled |
| Federal Reserve G.17 industrial capacity, NAICS 3344 (FRED `CAPG3344S`, page checked 2026-10-28; NAICS 334 `CAPG334S` for robustness) | H2c | Board data public domain; FRED citation | public | not pulled |
| SEMI World Fab Forecast | not used: paid (several thousand dollars a year per user) | — | purchase | not pursued |
| Census construction spending (C30), manufacturing: computer, electronic and electrical | secondary S5 (upstream: fab construction) | public domain | public | not pulled |
| FRED ICE BofA OAS (`fred_ice_bofa_oas`) | financing block only (section 18) | ICE copyright; personal or internal use; ask | pulled 2026-10-25 | not used here |

Every source with no licence or with `redistribute: ask/no` is in docs/permissions.md. This PR adds
Paper 8 to the METR, OpenRouter and Artificial Analysis rows. It also adds a row for the LBNL queue
data until its terms are confirmed at the pull. Public-domain US government sources go in the
attribution table.

### 3.2 Units, windows and vintages

- **H1a, H1b window** [Q9]: months 2024-01 to the cut-off (about 33 months at a 2026-10 cut-off).
  F and O are built from all ECI models from 2023-02. The window starts eleven months after the
  first ECI date, so that L<sub>O</sub> can reach about a year without hitting the start of the
  table. The table's earliest date sets a cap. If the lag at some t exceeds t − 2023-02, it is
  left-censored. Such months are counted at the layout step [layout] and reported, and the dry run
  checks the bias.
- **H1c window**: Paper 1's per-task window (2024-12 to 2026-08, T ≈ 21), extended by LiteLLM only
  where Paper 1's splice bridge passes (R2).
- **H2 windows**: monthly from 2010-01 to the cut-off. The pre-period is 2010-01 to 2022-10, and
  the post-period 2022-11 to the cut-off (about 47 months). COVID months (2020-03 to 2021-06) get a
  level dummy (ES "Known breaks"). H2a uses quarterly counts (monthly NME counts are mostly 0–8, so
  quarters reduce zeros; the count model handles the rest).
- **Vintages**: ECI is regenerated daily and is revised when Epoch re-runs benchmarks. The pull at
  the layout step is the vintage of record, pinned by hash. Later pulls are updates (section 14),
  never silent replacements.

## 4. H1: measurement

1. **ECI uncertainty.** Epoch publishes a confidence interval per model. Each model's ECI is drawn
   B = 999 times from a normal distribution with sd = (CI high − CI low)/(2 × 1.96), independently
   across models [Q10]. F, O, L<sub>O</sub>(t) and every H1a/H1b estimate are recomputed per draw.
   The draws are combined with the time-series variance by Rubin's rule, as Paper 1 B12:
   V = V̄<sub>HAC</sub> + (1 + 1/B) V<sub>between</sub>.
2. **Ties and the same month.** If an open-weight model and the frontier record fall in the same
   month, the lag is 0 for that month.
3. **H1c components.** These are Paper 1's headline-run components (deviations 1 and 3: the
   CPI-U 2025-10 deflator interpolated, LiteLLM 2026-10 dropped; author decision 2026-11-05),
   with Paper 1's frozen modules and pipeline bootstrap (θ SEs, METR
   (α, β) draws, tokens per task). Each bootstrap draw recomputes cov<sub>j</sub>(t) and
   C<sub>O</sub>(t). Models with no ECI accessibility label take Zhu's `open_weights` flag. If both
   are missing, the model is not open-weight. The share of priced models that fall back in this way
   is reported [layout]. A priced Zhu key is linked to its ECI model through the names-only
   model map of record (appendix D, D-A5; rules in
   papers/p8_frontier/analysis/A5_model_map_rules.md, committed before the map was built).
4. **Weights.** The AEI weights (P1 B5) are the primary weights. OEWS-employment weights of the
   task's occupation are a robustness check (section 9).

## 5. H2: measurement

- **H2a.** Original approvals in Drugs@FDA of NDAs with chemical type 1 (new molecular entity) and
  of original BLAs reviewed by CDER, counted by approval quarter. CDER's published annual novel
  approval counts are the check: the annual sums must match them, or the difference is reported
  [layout].
- **H2b.** Nameplate MW of utility-scale generators (≥ 1 MW) in EIA-860M, by month of commercial
  operation, all technologies, summed to the month. Storage is included and reported separately
  [Q8]. y<sub>t</sub> is the log of the trailing 12-month sum of MW, and section 6.4 uses its
  12-month differences. Annual sums remove the December peaks, and the overlap is handled by the
  bandwidth rule there.
- **H2c.** The G.17 capacity index for NAICS 3344, monthly, seasonally adjusted (it is a smooth
  Board estimate).

## 6. Estimating equations and identification

### 6.1 H1a: the mean lag

```math
L_O(t) = \mu + u_t, \qquad \theta_{1a} = \hat\mu - 6
```

The estimator is OLS on the point series of L<sub>O</sub>. **The interval and test of record are
EWC** (equal-weighted cosine, ν = round(0.4 T<sup>2/3</sup>), t(ν) critical values and p-value;
Lazarus, Lewis, Stock and Watson 2018) on the point series, without a Rubin step (author decision
2026-11-02, item 2: the fallback fixed before the pre-freeze comparison, because no candidate
interval passed check 2 in all 21 cells; docs/decisions.md). Newey–West with S = 1.3√T, fixed-b
critical values and Rubin's rule over the ECI draws (Paper 1's code, `p1_rates`) is reported beside
it. L<sub>O</sub> is a step function with long flat stretches, so the persistence of
u<sub>t</sub> is high, and the interval is fragile (ES "Autocorrelated time series"; stated with
every result). **Disclosed beside every H1a result:** in the dry run (check 2) the EWC interval
covered 87–91% in the step-function designs and under AR(1) persistence ρ ≤ 0.5, but only
46–81% at ρ ≥ 0.8 (and 34–51% under a unit root), so under strong persistence it is too narrow.
Each H1a result also reports, as a reporting field that changes no decision or label (author
decision 2026-11-02, answer 2), the simulated EWC coverage at the real series' persistence: ρ̂ =
lag-1 autocorrelation of the demeaned point series; the check-2 coverage (with MCSE) in the
nearest AR(1) cell by |ρ − ρ̂|, then |T − T̂| (ties to the larger ρ, then T; ρ̂ outside [0, 1]
clamped and flagged). S1's level and every lag robustness row use the same EWC interval of record,
with Newey–West fixed-b beside them (answer 3).

**Disclosed beside every lag (L̄, θ̂<sub>1a</sub> and every robustness lag; author decision
2026-11-02, item 1).** With ECI noise the window-mean lag is biased downward in simulation
(check 1): −0.36 to −0.54 months for the point estimate over the six planted scenarios (Monte
Carlo SE 0.013–0.017), −0.19 to −0.54 for the mean over draws. No correction is applied.

**Pretest (rule 3a).** None selects the model. Under a unit root the mean has no stable meaning, so
ADF, KPSS and DF-GLS on L<sub>O</sub> are reported as diagnostics with their known weakness (low
power at T ≈ 33). Whatever they say, H1a is reported, with the warning.

### 6.2 H1b: the trend in the lag

The estimators are Paper 1's two rate equations, applied to L<sub>O</sub> in months:

```math
L_O(t) = a + \theta_{1b}\,\frac{t}{12} + u_t \quad (3'), \qquad
\Delta L_O(t) = \frac{\theta_{1b}}{12} + e_t \quad (4')
```

The decision interval is the union of the 90% fixed-b interval from (3′) and the 90% interval from
(4′), as Paper 1 B9. It is valid under I(0) and I(1) errors, so no pretest selects the model.
The union rule is kept as Paper 1's shared rule (author decision 2026-11-02, item 4). **Disclosed
beside every H1b result:** the rule cannot detect Δ; its dry-run power at Δ is 0.000–0.11 at α
0.05 (0.000 at ρ ≤ 0.5, 0.05 at ρ 0.9, 0.11 under a unit root; T 33), and its intervals are 4–6
Δ wide, so an *inconclusive* label is near certain whatever the truth.
Perron–Yabu is reported as a diagnostic, as in Paper 1.

### 6.3 H1c: coverage

```math
C_O(t) = \mu_C + u_t, \qquad \theta_{1c} = \hat\mu_C - 0.5
```

**Descriptive (author decision 2026-11-02, item 3): no confirmatory label, outside the H1 Holm
family.** The interval is Newey–West (S = 1.3√T) with fixed-b critical values and the
pipeline-bootstrap variance added by Rubin's rule (as built). In the dry run it over-covered
(98–99% for a nominal 90%). Reported beside it as a robustness study only: R1, the point-series
fixed-b interval without the between-draw term (dry-run coverage 89–92%), and R2, the within-draw
Rubin component alone with fixed-b critical values (94–95%). Months in which
no open-weight model is eligible on a task count that task as not covered. The share of task-months
affected is reported.

**What H1c identifies.** It is a statement about list prices and modelled success, not about what
buyers chose. Buyers who value reliability, latency, data terms or support beyond success per
attempt pay more than the minimum (section 9 lists the checks).

**Token counts (limitation; program token rule, author decision 2026-11-05).** n<sub>m</sub> is
Paper 1's benchmark-sized token count (Artificial Analysis's evaluation setup). Agentic runs use
many more tokens (in Paper 1's exploratory METR comparison, [withheld in this public copy: rests on Artificial Analysis token counts; see WITHHELD.json] at the median on tasks over 15
minutes). H1c is affected only weakly, because it compares per-task costs across models, and a
token factor common to all models cancels in that comparison. A factor that differs by model
(agentic verbosity) does not cancel. METR's runs cannot test this model by model: only 1 of the 32
priced model versions that map to a METR agent has a token count. The coverage share therefore
assumes token counts in the same ratio across models as in Paper 1's benchmark setup, and the
paper says so beside the H1c result.

### 6.4 H2: breaks in throughput growth

For sector k with log throughput y<sub>t</sub> (counts for H2a):

```math
\Delta_{12} y_t = \gamma + \delta_k\,\mathbf{1}[t \ge \text{2022-11}] + \phi\,\text{COVID}_t + e_t \quad (\text{H2b, H2c})
```

```math
\log \mathbb{E}[N_q] = \alpha + \gamma\, \frac{q}{4} + \delta_a\, \frac{(q - q_0)^+}{4} + \phi\,\text{COVID}_q \quad (\text{H2a, Poisson pseudo-ML})
```

Here Δ<sub>12</sub> is the 12-month log difference (overlapping). For H2b and H2c, δ<sub>k</sub>
is the change in mean annual growth. Because the post-break mean of Δ<sub>12</sub>y includes the transition
months (12 for H2c; about 23 for H2b's trailing 12-month sums), δ̂ is pulled toward zero relative
to the change in trend growth; the dry run measures by how much, and the attenuation is disclosed
beside every H2b and H2c result. The design is not changed (author decision 2026-10-29, before
the freeze). The overlapping 12-month
differences carry MA(11) errors by construction, so the Newey–West bandwidth is at least 12 with
fixed-b critical values. This differences-based form is valid whether log throughput is trend- or
difference-stationary, so no unit-root pretest selects the model. The levels-with-broken-trend
regression (Perron 1989 type) is reported as a robustness branch, with its unit-root diagnostics.
For H2a, δ<sub>a</sub> is the change in the log trend at q<sub>0</sub> = 2022Q4, estimated by
Poisson pseudo-ML with HAC errors on the scores (statsmodels GLM, `cov_type="HAC"`). The HAC
lag is ⌊1.3√T⌋ (10 quarters at T = 66, Bartlett, no small-sample correction).

**Critical values and p-values for H2a–c are bootstrap-calibrated** (author decision 2026-11-02,
item 5, as Paper 6's decision B): a restricted residual AR-sieve bootstrap (Bühlmann 1997). The fit
with δ = 0 imposed gives residuals (for H2a in the linearised form, Pearson residuals on the design
X√μ̃); an AR(p) is fitted by Yule–Walker with p chosen by AIC up to ⌊10 log₁₀ n⌋; its centred
innovations are resampled iid to build B = 999 series; each gives t* from the same regression and
HAC; p = (1 + #{|t*| ≥ |t|})/(B + 1), and the intervals are δ̂ ± q(|t*|) se. The fixed-b results
of 2026-10-29 (simulated for each fit's design) are reported beside them. **Disclosed beside every
H2 result:** in the dry run (check 5) the bootstrap test's size was within 3–8% in 4 of 10 null
cells (H2c with unit-root levels 5.6%; H2a with trend-stationary levels 5.0–5.7%), and outside it
in 6 (H2b 1.0% and 2.6%, H2c trend-stationary 1.3%: conservative; H2a with unit-root levels
10.8–11.9%: over-sized), and H2c's power at +Δ is lower than with fixed-b (0.46 against 0.88
with trend-stationary levels, 0.36 against 0.77 with unit-root levels). The bootstrap stays the
test of record (author decision 2026-11-02, answer 1); each null cell's size and H2c's power are
printed beside every H2 result. See section 13.

**Identification and its limits.** The break date is fixed at the ChatGPT release (ES "Known
breaks"), not estimated. The design compares growth before and after. It cannot separate AI from:
- the Inflation Reduction Act's tax credits (H2b);
- the CHIPS and Science Act's subsidies (H2c);
- the post-COVID rebound and FDA staffing (H2a);
- interest rates (all).

A *throughput accelerating* label means that the throughput limit was loosening at current speeds,
for whatever reason. It does not mean that AI loosened it. A sup-F test for an unknown break
(15% trimming) is reported as a diagnostic only, with Paper 1's size caveat.

## 7. Inference and multiple testing

- **Confirmatory family** [Q6]: H1 = {H1a, H1b}, Holm at 5% (H1c left the family on 2026-11-02,
  item 3; it is descriptive). Holm is valid under any dependence.
- **Secondary families**, each Benjamini–Hochberg at 10% [Q12]:
  - H2 = {H2a, H2b, H2c}, the throughput family, with its no-power statement first;
  - S1–S6 (section 10).
- **p-values for union intervals**: Paper 1's rule D4 (the larger of the two p-values when the signs
  agree, 1 when they differ).
- All results go to findings.yaml, whatever their sign or label.

## 8. Pretests

| Pretest | Selects? | Consequence |
|---|---|---|
| Unit root in L<sub>O</sub>, C<sub>O</sub> (ADF, KPSS, DF-GLS) | no | Diagnostic; warning beside H1a, H1c if a unit root is not rejected |
| Unit root in H2 levels | no | Differences-based primary is valid either way; levels branch reported |
| Paper 1's splice bridge (LiteLLM) for H1c beyond 2026-08 | yes (data path) | Both branches (Zhu only; spliced) reported; "does it matter" by rule 3a.4 with Δ = 0.10 |
| Left-censoring of L<sub>O</sub> at the table start | no | Count reported; dry run measures the bias |

## 9. Robustness (all reported)

**H1a and H1b:**
- the follower lag L<sub>F</sub>;
- the unrestricted-open-weights class;
- Chinese open-weight models only, and US open-weight models only (organisation country from ECI);
- Zhu θ in place of ECI (bars and levels on the θ scale);
- the event form τ<sub>e</sub> with Kaplan–Meier median catch-up and censoring;
- frontier records restricted to jumps larger than the ECI CI width;
- the lag on the LMArena text-arena rating history (Hugging Face `lmarena-ai/leaderboard-dataset`,
  CC BY 4.0 per its card), a human-preference scale independent of ECI's benchmarks. Its
  accessibility comes from the licence label (appendix D, D-L): Proprietary → API access;
  Apache/MIT → open weights (unrestricted); non-commercial → open weights (non-commercial); any
  other named licence → open weights (restricted use); a missing or unrecognised label →
  "Unknown" (not publicly usable, not open), never guessed;
- lags on single benchmarks for the gaming-resistant set of Paper 1's check 14 (FrontierMath,
  ARC-AGI-2, METR horizons, SimpleBench, LiveBench), on each benchmark's own score scale.
- **Epoch's catch-up rule** (P8-AD2) (author decision 2026-10-28, prior-art audit). The primary L<sub>O</sub>(t) stays the
  point-estimate record-curve lag of section 1.3. This row applies Epoch's rule instead. Epoch
  declares catch-up on the most recent date on which the frontier model "was not significantly
  better" than the open model, that is, on which the open model has the higher ECI in at least 5%
  of paired draws (May 2026 wording). In the monthly convention of section 1.3 the lag runs back to
  the first month in which the frontier record model was significantly better than the open-weight
  model attaining O(t), using the B = 999 ECI draws of section 4 (item 1), paired by draw, in place of Epoch's
  own bootstrap samples:

```math
L_O^{E}(t) = t - \min\{\, s \le t : \Pr\nolimits_{b}\big[\mathrm{ECI}_{o(t)}^{(b)} > \mathrm{ECI}_{f(s)}^{(b)}\big] < 0.05 \,\}
```

  Here o(t) is the open-weight model attaining O(t) and f(s) the model attaining F(s); the lag is 0
  if no such s exists. Because the draws are centred on the point estimates, a frontier model that
  is significantly better is also better in point estimate, so L<sub>O</sub><sup>E</sup>(t) ≤
  L<sub>O</sub>(t): the rule shortens the lag mechanically. The H1a and H1b estimators of section 6
  are applied to L<sub>O</sub><sup>E</sup>(t). Because the draws enter the catch-up rule itself,
  L<sub>O</sub><sup>E</sup>(t) is a single series and its interval is the HAC interval alone (no
  Rubin step); this is stated beside it. It is the series compared with Epoch's published 3.5 and
  4 months in section 15, so that comparison is like for like. Like every row in this section it
  is a robustness check: it sits outside the confirmatory family (H1, Holm) and the secondary
  families (H2 and S1–S6, BH), takes no multiplicity adjustment and no label, and is reported
  whatever it shows.

**H1c:**
- OEWS weights;
- equal task weights;
- the success floor at 0.2;
- the frontier as the cheapest model within 0.05 θ of the top instead of the single top model;
- open-weight models priced only by their own developer's first-party API, against any provider
  (open weights are often served most cheaply by third parties);
- Paper 1's correlated-retry model (check 18) in place of independent retries.

**H2:**
- the levels-with-broken-trend branch;
- break dates 2023-03 (GPT-4) and 2024-09 (o1);
- excluding storage (H2b);
- CDER's annual counts (H2a);
- G.17 capacity for NAICS 334 (H2c).

## 10. Secondary and exploratory analyses

### 10.1 Secondary (fixed now; BH at 10%; no confirmatory label)

- **S1 Follower lag** L<sub>F</sub>: level and trend, on the H1 rules, as secondary.
- **S2 Frontier price premium.** The ratio of the frontier model's cost per completed task to the
  cheapest open-weight model's on covered tasks. Its decay with the frontier model's age, from
  log-linear regressions in months since release, by Paper 1's methods. This is the plan's "how
  fast the premium decays".
- **S3 Clinical pipeline.** Monthly industry-sponsored Phase 1 starts (upstream, where AI acts
  first) against H2a approvals (downstream). Median Phase 2 and Phase 3 durations by start cohort
  with Kaplan–Meier for censoring. The "pile-up" ratio is upstream growth minus downstream growth.
  A start counts only if its date is typed actual, or is untyped and on or before the pull date;
  a start typed estimated is left out even if its date has passed (author decision 2026-11-03,
  appendix D), and the numbers of untyped-past and estimated-past records are disclosed.
- **S4 Grid queue.** LBNL queue entries (GW per year) and median request-to-operation durations by
  operation year, against H2b.
- **S5 Fab construction.** Census manufacturing construction (computer, electronic and electrical)
  against H2c capacity, with the 2–3-year build lag stated in the plan as a fixed lag. No lag is
  estimated. The lag is 24 months (primary, in the S family); 36 months is a robustness row
  (author decision 2026-10-29, before the freeze).
- **S6 Bayesian hierarchical lag model (HANDOFF decision 10).** Catch-up times τ<sub>e</sub> across
  capability levels in a hierarchical survival model. The prior on the catch-up hazard is centred
  on Mansfield-type imitation speeds (Mansfield 1961; section 15), and the same model is run under
  a weak prior. Results are always shown under both priors. **Prior (author decision
  2026-10-29, before the freeze):** an exponential catch-up hazard by capability tercile of the
  frontier record level, log λ<sub>g</sub> = μ + σ η<sub>g</sub>. The prior on μ is centred on a
  12-month mean catch-up time (log hazard log(1/12) per month) with sd 0.42, so 90% of its mass
  lies on 6–24 months. The centre comes from Mansfield (1985), "How Rapidly Does New Industrial
  Technology Leak Out?", *Journal of Industrial Economics* 34(2): 217–, doi 10.2307/2098683: the
  detailed nature of a new product or process "generally leaks out within about a year". The weak
  prior has the same centre with sd 2.0 and is shown beside it. The centre was not set from the
  published Epoch lags of section 0.2. σ has a half-normal(1) prior.

### 10.2 Spending mix (not in this design) [Q7]

The plan asks whether spending moves down-tier. The only volume source is OpenRouter (rankings or
the Data API), and its terms are an open issue.

**Decided (Q7, 2026-10-28).** OpenRouter volumes are not used for now. OpenRouter is not contacted
and no account is opened. Task weights are Paper 1's (AEI usage shares, B5). The spending-mix
analysis is not part of this design.

If permission is later granted, a Bass-type down-tier diffusion is added. It would be a secondary
analysis if the permission comes before the freeze, or a logged exploratory analysis if it comes
after.

### 10.3 Revenue against cost, and value beyond human tasks (descriptive, no verdict)

The plan's original ways to fail ("frontier revenue grows faster than frontier cost";
"frontier revenue tracks only substitution") are reported as labelled ranges:
- lab revenue and losses from public statements and press, each with its source and an
  "[unverified]" or "[secondary]" flag;
- training-cost trends from Epoch.

They carry no verdict, because the inputs are not measured data (the plan: "private labs: labelled
ranges and calibration targets only, never precise estimates"). [Q3]

Two labelled external calibrations are reported beside these ranges (author decision 2026-10-28, prior-art audit):
- Sevilla, Petrovic and Ho (2026), Epoch AI: the GPT-5 bundle's gross profit of about $2B over a
  roughly four-month tenure against about $5B of R&D in the four months before launch (estimates
  from leaks and press, as Epoch states). It is the nearest published version of section 11's rent
  per generation;
- Shin (SSRN 7325339; OpenAlex lists the author as Donghyun Park): a DCF in which recovering the
  2024–2027 hyperscaler capex needs long-run GDP about 19% above its no-AI path, beside Bain's
  revenue-need figure in the plan.

### 10.4 Scenario calculation of the restated H2 test (model, no verdict)

The plan restates H2 as "bottleneck-limited new value, net of the higher cost of capital, covers
frontier cost". This is a calibration, computed under the plan's throughput assumptions:
- phase durations and success rates from DiMasi et al. (2016) and Wong, Siah and Lo (2019);
- build lags;
- H2's estimated throughput growth.

**Alternative phase-success scenario** (P8-AD4) (author decision 2026-10-28, prior-art audit). Beside the Wong–Siah–Lo baseline,
the calculation is repeated with the phase success rates Jayatunga et al. (2024) report for
AI-discovered molecules: Phase I 80–90% (both ends), Phase II about 40%, Phase III and approval
as in the baseline. It is labelled "AI-discovered molecules (consultancy analysis, small sample; Jayatunga
et al. 2024)" wherever it appears. It reflects H2's premise that AI may raise early-phase success
without changing later phases. It is a second scenario, not a replacement, and it changes nothing
in H2a–c.

It is reported with and without throughput limits, and with rents flowing to scarce-input owners.
It is a model calculation (as Paper 11's E12), so it carries no p-value and no label.

**Design of record (A2; author approval 2026-11-03, appendix D).** The form, parameters and rows
are in papers/p8_frontier/analysis/A2_scenario_design.md and `config/p8_prereg.yaml`
(`magnitudes.scenario_model`). For each block, start cohort c and horizon H:

```math
A_{c+D} = S_c \, p_1 p_2 p_3 p_R, \qquad \Delta V_t = (A^{\text{scen}}_t - A^{\text{base}}_t)\, v \,(1 - s), \qquad PV(r) = \sum_{t=1}^{H} \frac{\Delta V_t}{(1 + r)^{t}}
```

- H = 15 years; rent share s ∈ {0, 0.5, 1} (three labelled rows); starts S<sub>c</sub> are
  extrapolated from their pre-break trend, so no post-break outcome enters except H2's δ̂;
- power and fabs use the same template with one stage and a build lag (power: S4's median
  request-to-operation duration; fabs: 24 months, 36 as a row);
- WACC (nominal, Damodaran January 2026): drugs 7–12%, power 5–8%, fabs 8–12%. Each PV is shown at
  the low end, the midpoint and the high end. **"Net of the higher cost of capital" is the PV at
  the high end of each block's WACC range**; no PV difference is used for that reading;
- v and the other unit values are the A1 picks (section 11).

### 10.5 Exploratory

Anything not listed, including event studies of open-weight releases (for example DeepSeek-R1) on
AI-exposed equities, is reported in its own section and never relabelled.

## 11. Economic magnitudes and who loses

Every confirmatory estimate (and every secondary H2 estimate) is restated in money or shares, with
intervals carried through:

- **H1a, H1b → months of premium pricing.** At the plan's flagship markup rule (the markup collapses
  once capability age exceeds the lag), a frontier generation earns its premium for about
  L̄<sub>O</sub> months. The paper reports:
  - the frontier rent per generation, R ≈ (premium per completed task, S2) × (frontier task volume)
    × L̄<sub>O</sub>, with volume as a labelled range (10.3);
  - the ratio of R to the labelled range of training cost per generation, beside Sevilla, Petrovic
    and Ho's (2026) GPT-5 calibration (section 10.3) (author decision 2026-10-28, prior-art audit);
  - Δ = 3 months as a quarter of that rent.
  - **Both token sources (program token rule, author decision 2026-11-05; Paper 13 E46).** R and
    R/C are reported under METR agentic tokens (central) and under Paper 1's benchmark tokens (the
    low-cost bound), labelled as such. Under METR tokens the premium per completed task is
    multiplied by k̄ = Σ<sub>f</sub> W<sub>f</sub> k<sub>f</sub>, the usage-weighted mean (Paper 1
    family shares W<sub>f</sub>) of the METR-to-Paper-1 token multipliers k<sub>f</sub> by
    duration family. The k<sub>f</sub> come from the one shared table computed from METR
    aggregates for Paper 13's E46; Paper 8 does not compute its own. Both ends of the task-volume
    range are converted to tasks with the same source's per-task quantity (V3: revenue ÷ per-task
    price; V1: tokens served ÷ tokens per task), so the volume is divided by k̄. Under this
    conversion R, and so R/C, is the same under both sources; the cell is reported anyway, so the
    reader sees that the rent does not rest on the token count, while the premium per task and the
    implied task volume do. **This invariance is reported explicitly as a result of the
    conversion** (author decision 2026-11-05), not as evidence about the token count. Code:
    `p8_estimators.rent_by_token_source`. The multipliers k<sub>f</sub> (METR median tokens per
    run ÷ Paper 1's billed tokens per attempt, by band: [withheld in this public copy: rests on Artificial Analysis token counts; see WITHHELD.json] for under 15
    minutes, 15–60 minutes, 1–4 hours, over 4 hours) are Paper 1's revision aggregates
    (supplement table "METR tokens"), entered in the config before the tag.
  - **Rules for the section 11 inputs (fixed 2026-11-05, before the freeze; author decision).**
    From the last month of the H1c window: the premium base is the usage-weighted mean cost per
    completed task of the cheapest open-weight model on covered tasks; V3 = the source revenue a
    month ÷ the frontier's usage-weighted cost per completed task; V1 = the source tokens a month
    ÷ the frontier's usage-weighted tokens per completed task (`p8_estimators.section11_inputs`).
    Pre-break levels: H2a approvals in 2022Q1–Q4; H2b the trailing 12-month MW at 2022-10; H2c
    CAPG3344S at 2022-10.
  - **Computed after the freeze by these rules** (they need data by period; author decision
    2026-11-05). H2b unit value: the EIA (2024) overnight cost by technology weighted by each
    EIA-860M technology's share of MW entering operation from 2022-11 to the cut-off; each
    EIA-860M technology label is mapped to one EIA (2024) case in a table committed before any cost
    is read, unmapped technologies are left out and their MW share is reported; NREL ATB's
    conservative and advanced cases, weighted the same way, give the band. H2c point (F1): Census
    ACES NAICS 3344 capex summed over the full post-break years to the cut-off ÷ the change in
    CAPG3344S index points over the same years (December to December); undefined, and reported as
    such, if the change is not positive. H2c range ends: SIA–BCG's stated US investment ÷ its
    stated US capacity increase, and the CHIPS awards' announced capex ÷ their stated capacity,
    each converted to index points at CAPG3344S's 2022-10 level; an end whose source states no
    capacity is not computed (reported). Training-cost range for R/C: the minimum and maximum of
    Epoch AI's training compute cost estimates (notable models, 2023 USD) over the models that
    held the ECI frontier record in the H1 window, with Sevilla, Petrovic and Ho (2026) beside
    it. Each value is computed once, logged in docs/decisions.md, and reported as computed after
    the freeze.
- **H1c → spending share at stake.** 1 − C̄<sub>O</sub> is the usage-weighted share of tasks on
  which the frontier is the cheapest choice. Times the frontier's cost per completed task, it gives
  the share of API spending that is frontier-only (at Paper 1's per-task costs, AEI usage
  weights).
- **H2 → value paced by throughput.** δ is translated into extra approvals a year, extra GW a year
  and extra capacity points a year at the latest pre-break level. Each comes with a dollar value
  from published unit values (mean revenue per new drug; capacity cost per GW; fab cost per unit of
  capacity), all [Q11]-sourced and labelled. **Sources of record (A1, author 2026-11-03,
  appendix D):** revenue per new drug, CBO (2021) as the point with Prasad and Mailankody (2017)
  and Deloitte ("[secondary]") as range ends; capacity cost per GW, EIA (2024) capital costs
  weighted by the post-break technology mix with NREL ATB's range as the band; fab cost per
  capacity point, Census ACES NAICS 3344 capex ÷ capacity change (a derived ratio, labelled) with
  SIA–BCG (2024) ("[secondary]") and the CHIPS award announcements as range ends. The frontier
  task-volume range of the rent per generation runs from V3 (frontier-lab revenue ÷ Paper 1's
  per-task price; derived, labelled) to V1 (company statements of tokens processed, all models,
  "[unverified]"). Each value is read from its source once and entered in the config before the
  tag.
  **Values of record (found 2026-11-05 by the build session, verified by the author 2026-11-05,
  before the tag; quotes and pages in docs/decisions.md).** H2a is valued at **annual** revenue
  per new drug: the point is Deloitte's (2026) average forecast peak annual sales per late-stage
  pipeline asset, $598 million a year (2025 cohort, "[secondary]", a forecast). The low end is
  Prasad and Mailankody's (2017) median cumulative revenue since approval, $1,658.4 million,
  annualised by dividing by the median 4.0 years since approval: about $415 million a year (10
  cancer drugs; nominal; the annualisation assumes even revenue over those years, so it is a
  rough low end). **CBO (2021) is dropped from H2a**: it states no revenue per new drug (its only
  per-drug dollar figure, p. 14, is an R&D cost of "less than $1 billion to more than $2
  billion"); this departs from the A1 pick of 2026-11-03 and is disclosed here, before the
  tag. There is no separate high end. V3 raw: $9.583 billion a month, the sum of OpenAI's
  annualised revenue of about $50 billion (FT, 2026-10-08) and Anthropic's $65 billion (end of
  July 2026, Bloomberg, 2026-08-18), divided by 12; the two statements are from different months.
  V1 raw: 3.2 × 10<sup>15</sup> tokens a month, Google across its surfaces (Pichai, I/O 2026,
  2026-05-19). **V1 is Google only, so it is a lower bound on all companies' tokens served**, and
  the volume range's high end is a lower bound on the all-company figure it stands for.
- **Who loses (and who gains).** This is composition and incidence, not causal effects by group:
  - If H1 holds (short lags, high coverage), the losers are the frontier labs' equity and debt
    holders, and the lenders and lessors behind their capex. The plan names Oracle, off-balance-sheet
    vehicles and private credit as the channel to workers through a downturn (Papers 11, 12). The
    gainers are buyers of AI services, through lower prices on covered tasks. For workers the sign
    is not known: cheaper AI spreads both augmentation and displacement (the plan).
  - If H1 fails, frontier rents persist. Buyers pay the premium on the uncovered share (1 −
    C̄<sub>O</sub>), and it is stated in dollars where volume ranges allow.
  - If H2's premise holds, rents from frontier capability flow to the owners of the scarce inputs
    (drug sponsors with trial capacity, fab owners, utilities and holders of interconnection
    positions) rather than to labs. Where interconnection costs fall on ratepayers, they are
    named.
  - Workers enter through the program's race metric only via Papers 3 and 9. This paper states no
    worker-unit effect.

## 12. Precision: margins, MDE and power

Margins are fixed above and do not change. MDEs (80% power, 5% two-sided, and at the Holm level for
the first rejection in H1; for H2 at the BH level) are computed in the dry run on the real layout with simulated outcomes.
**The numbers below are those of the dry run on the real layout (2026-11-05; design
papers/p8_frontier/analysis/dryrun/design_real_layout.md, committed before any replication;
results realdry_summary.json). They replace the provisional numbers of the approved text** (kept
in the git history: H1a about 5–8 months, H1b about 4–8 months a year, H1c about 0.15–0.25, H2a
about 0.25–0.35, H2b about 0.4–0.6, H2c about 0.05–0.10). The margins Δ are unchanged.

Real layout at a 2026-10 cut-off: T = 34 months for H1a/H1b (2024-01 to 2026-10); T = 21 for
H1c; H2a 67 quarters (2010Q1–2026Q3); H2b 202 months of trailing sums (2009-12 to 2026-09); H2c
201 months (2010-01 to 2026-09). Tests of record: H1a EWC on the point series, H1b the union rule,
H2 the AR-sieve bootstrap (B = 999); 1,000 replications a cell (H1c: check 4, 500). MDE = the
first grid point (steps of ½Δ for H1; planted 1, 2, 4 Δ for H2) at which power is at least 0.80
in both directions (A8). Monte Carlo SEs of the rates are at most 0.016.

| | Δ | MDE (dry run, real layout) | Power at ±Δ | Notes |
|---|---|---|---|---|
| H1a | 3 months (reference 6) | 1 Δ = 3 months at ρ = 0 and 0.5 (α 0.05); 1½ Δ = 4.5 months at ρ = 0.5 under Holm's worst step (0.025) and at ρ = 0.8–0.95 | 1.00 (ρ 0), 0.89 (ρ 0.5), 0.71 (ρ 0.8), 0.69–0.71 (ρ 0.9), 0.70–0.74 (ρ 0.95) | EWC 90% coverage 0.89 (ρ 0), 0.87 (ρ 0.5), 0.81, 0.65, 0.46 (ρ 0.8, 0.9, 0.95); rejection at zero shift 0.06, 0.06, 0.13, 0.25, 0.41, so power at ρ ≥ 0.8 is inflated by over-rejection. Real-dates cells (real release dates and classes, planted lag 6, score noise sd 1 or 3 months of progress): bias of L̄ −0.54 and −0.50 months (D1), coverage 0.54 and 0.83 |
| H1b | 2 months a year | not reached by 2 Δ = 4 months a year (power at 2 Δ: 0.003 at ρ 0, 0.02 at ρ 0.5, 0.30 at ρ 0.9, 0.34 at ρ 1) | 0.00 (ρ 0, 0.5), 0.04 (ρ 0.9), 0.12–0.13 (ρ 1) | Union 90% coverage at least 0.887 in all 20 cells (pass) |
| H1c (descriptive) | 0.10 | not reached by 2 Δ = 0.20 (check 4, T = 21, unchanged; power at 2 Δ below 0.10) | 0.01–0.03 | Not re-run: T = 21 is the dry run's own window |
| H2a (secondary) | 0.10 | 2 Δ = 0.20 (TS, φ 1 and 1.5); 4 Δ = 0.40 (TS φ 3; UR, all φ) | 0.31–0.63 (TS), 0.29–0.44 (UR) | Size at 5%: TS 0.057–0.063 (pass); UR 0.117–0.161 (over-sized) |
| H2b (secondary) | 0.10 | not reached by 4 Δ = 0.40 (power at 4 Δ 0.33–0.40) | 0.07–0.10 | Size: TS 0.012 (under), UR 0.035 (pass) |
| H2c (secondary) | 0.10 | 2 Δ = 0.20 (TS and UR) at q = 0.10; not reached by 4 Δ at BH's first step 0.10/3 (TS 0.60–0.73, UR 0.78–0.83 at 4 Δ) | 0.70 (TS), 0.53 (UR) | Size: TS 0.018 (under), UR 0.057 (pass); a smoothed Board estimate |

**Stated in advance.**
- **H1a.** The MDE is a distance from the reference. At the persistence of most cells it is 3 to
  4.5 months, so *lag longer than six months* is reachable if the true mean lag is above about 9 to
  10.5 months, and *lag shorter than six months* if it is below about 3 to 1.5 months. *About six
  months* (an interval inside 3–9 months) needs a well-behaved series (ρ ≤ 0.5). Under high
  persistence (ρ ≥ 0.8) the EWC interval under-covers (65–81%, 46% at ρ 0.95), so a label there
  is less reliable than its nominal level; the simulated coverage at the real series' ρ̂ is
  reported beside the result (D7). With real release dates and noisy scores the point-series lag is
  biased down by about half a month (D1), which also lowers coverage; this is stated beside every
  lag.
- **H1b.** It is expected to be inconclusive under a true trend of size Δ, and even of 2Δ.
- **H1c.** It can reach a label only if coverage is far from one half.
- **H2 (secondary).** H2 has essentially no power, and this statement leads every H2 result.
- **H2a and H2b.** H2b is expected to be inconclusive under any acceleration of practical size.
  H2a detects only a change of at least 2Δ (trend-stationary) or 4Δ (unit root, where it is also
  over-sized).
- **H2c.** It is the only H2 test with useful power (MDE 2Δ at q = 0.10), and its series is a
  smoothed Board estimate, so its precision is partly constructed. This is stated beside the result.
- **Size disclosures (D6).** Beside every H2 result: the null-cell sizes of this table.

H2 is secondary (author decision Q12, 2026-10-28).

**Run time (estimated before running, as the program requires).**
- H1a/H1b: 999 ECI draws × about 33 months, with trivial regressions. Seconds on one core.
- H1c: Paper 1's pipeline bootstrap (B = 999) with a coverage step added. About Paper 1's own
  component run time plus 20% (Paper 1's dry run measured its runs).
- Dry run (section 13): about 6 grids × 500–1,000 replications of seconds each, under an hour on 12
  cores. It will be measured and recorded, and scheduled outside other jobs on the shared cores.

## 13. Dry run, simulation checks and tests (before the freeze)

All checks run on simulated outcomes. Pass criteria are fixed now.

1. **Lag construction.** Synthetic model tables with known release dates, accessibility and
   capability, with planted lags (constant 3, 6, 12 months; trending −2, 0, +2 months a year). The
   code recovers L<sub>O</sub>(t) exactly without noise. With ECI noise at the real CI widths
   [layout], bias stays within simulation error.
2. **H1a coverage.** u<sub>t</sub> is AR(1) with ρ ∈ {0, 0.5, 0.8, 0.9, 0.95} and a step-function
   version (Poisson record arrivals). T ∈ {24, 33, 45}; 1,000 replications. Pass: the 90% fixed-b
   interval covers in 85–95% of replications in every cell, or the failing cells are reported and
   the author decides before the freeze (as Paper 11's check 1).
3. **H1b.** This is Paper 1's rate grid on the lag scale. Union coverage is at least 85% in every
   cell (Paper 1's criterion). Power at ±Δ is recorded.
4. **H1c.** The coverage indicator on synthetic prices, tokens and success with a known coverage
   share. Exact recovery without noise. Pipeline-bootstrap coverage of 90% intervals is 85–95%.
5. **H2.** Simulated series with the real lengths, seasonality and COVID dummy, under trend-
   stationary and unit-root levels, with planted δ ∈ {0, ±Δ, ±2Δ, ±4Δ}. Pass: size 3–8% at
   δ = 0. Power at Δ recorded. For H2a, Poisson-HAC coverage is checked under overdispersion
   {1, 1.5, 3}.
6. **Left-censoring.** On planted lags of 9–15 months near the table start, the bias of
   L̄<sub>O</sub> is reported.
7. **Shape check.** The full pipeline runs once on synthetic values with the real files' shapes,
   dates and missingness.

**Dry-run outcome (2026-10-31) and author decisions (2026-11-02, Appendix B).** The full dry run
on simulated data failed checks 1 (noisy), 2, 4 and 5 as built (papers/p8_frontier/analysis/
dryrun/README.md). The author decided, before any real data: (1) the noisy-lag bias is disclosed
beside every lag (section 6.1); (2) a pre-freeze comparison of ten H1a intervals on check 2's
designs, with the candidate set, selection rule and fallback fixed in writing first, selected EWC
on the point series (12 of 21 cells in band); no candidate passed all 21 cells, so the fixed
fallback, EWC of record, applies and is disclosed (section 6.1); (3) H1c is descriptive (sections
2, 6.3, 7); (4) H1b keeps the union rule with its power disclosed (section 6.2); (5) H2 uses
bootstrap-calibrated critical values; re-run check 5 passes in 4 of 10 null cells, and the failing
cells go to the author (section 6.4). Criteria were not changed.

**Dry run on the real layout (2026-11-05; section 0.1 steps 4–5).** Design committed before any
replication (papers/p8_frontier/analysis/dryrun/design_real_layout.md); results
realdry_exact.json and realdry_summary.json; 8.6 min wall on 6 workers (probe projected 6.2). Criteria unchanged.
- Exact recovery on the real shapes (real ECI release dates, classes and organisations with
  planted scores; real H2 and S4 indexes with planted breaks): L<sub>O</sub>, L<sub>F</sub>, the
  H1a mean, δ̂ of H2a–c and S4 all recovered exactly (pass). Section 1.3 is silent on the 17 ECI
  models with no organisation; the code leaves them out of leader and follower (they count in F).
  Treating them as one unknown organisation, or each as its own, changes L<sub>F</sub> in 3 of 34
  window months on the planted scores (author decision before the tag).
- Check 2 at T = 34 (EWC of record): in band at ρ 0 and 0.5; fails at ρ ≥ 0.8 and in both
  real-dates cells (section 12). The D2 fallback (EWC of record, disclosed) already applies.
- Check 3 at T = 34: union coverage at least 0.887 in all 20 cells (pass).
- Check 5 at the real lengths (bootstrap of record): 5 of 10 null cells fail (H2b TS 0.012, H2c
  TS 0.018 under-sized; H2a UR 0.161, 0.128, 0.117 over-sized); H2b UR 0.035, H2c UR 0.057 and
  H2a TS 0.057–0.063 pass. D6 (bootstrap of record, sizes disclosed) already applies.
- Check 7 on the real shapes with every outcome simulated, including the OEWS weights and the
  LBNL S4 inputs: run_all and the findings writer ran (46 s).

**Tests to build** (CLAUDE.md):
- tests/estimators/test_p8_lag.py: known lags and trends, ECI-noise Rubin combination.
- tests/estimators/test_p8_coverage.py: known coverage share.
- tests/estimators/test_p8_breaks.py: δ under both level processes; Poisson-HAC.
- tests/unit/test_p8_definitions.py: accessibility classes, leader and follower sets, ties.
- tests/crosscheck/test_p8_r.py: the fixed-b mean and trend against R `sandwich::NeweyWest`; the
  Poisson-HAC against R `sandwich::vcovHAC` on `glm`; Kaplan–Meier against R `survival::survfit`.

**No code is written in this PR.**

## 14. Revisit plan (RP; R1 Bonferroni over planned looks)

Each update tests the new data alone with the frozen rules (R1). The pooled estimate is descriptive,
and a conclusion changes only if both agree.

| Hypothesis | Trigger (dates set now) | What is new | Planned looks L | α per look |
|---|---|---|---|---|
| H1a, H1b | Epoch Hub pull on the first business day of October 2027, 2028 and 2029 | Twelve new months of L<sub>O</sub> | 3 | 0.05/3, Holm over H1a and H1b inside |
| H1c | Paper 1's annual extension (about 2027-09, 2028-09, 2029-09; LiteLLM and Epoch Hub successors, R2) | New months of prices | 3 | descriptive (no test; interval updated) |
| H2a (secondary) | CDER's calendar-year novel approvals, read in mid-January 2028, 2029 and 2030 | Four new quarters | 3 | BH q at 0.10/3 |
| H2b (secondary) | EIA-860M with December data (about late February 2028, 2029, 2030) | Twelve new months | 3 | BH q at 0.10/3 |
| H2c (secondary) | G.17 annual capacity revision (spring; about 2028-04, 2029-04, 2030-04 [unverified timing]) | Twelve new months | 3 | BH q at 0.10/3 |

**How a look tests H2 on the new months alone (decided before the freeze; author decision
2026-10-29, review of the dry-run build).** Revisit rule R1(a), as Paper 12 (p12_timing.md,
section 5.7): at each look the new months are tested alone, as a replication, at α/L inside the
family's correction (BH at q = 0.10/3 for H2a–c). The pooled re-estimate on all data is reported
beside it as a description, with no label of its own; a conclusion changes only if the two agree.
Twelve new months of a Δ<sub>12</sub> series hold one new annual growth rate and no pre-period, so
the look compares the new data with the frozen first run's pre-break reference:
- **H2b, H2c:** the estimate is the new year's growth Δ<sub>12</sub>y at the look's last month
  minus the frozen pre-break mean growth γ̂. Its variance is the frozen pre-period residual
  variance of Δ<sub>12</sub>y plus se(γ̂)<sup>2</sup>, with a t reference on (pre-period years − 1)
  degrees of freedom.
- **H2a:** the four new quarters' counts against the frozen pre-break log trend
  μ<sub>0,q</sub> = exp(α̂ + γ̂ t<sub>q</sub>). The log gap κ = log(Σ N / Σ μ<sub>0</sub>) is divided by
  the mean years since 2022Q4 of the new quarters (the gap a trend change of δ accumulates by then).
  Its variance is the frozen Pearson dispersion over Σ N plus the delta-method variance of
  log Σ μ<sub>0</sub> from the frozen HAC covariance; normal reference.

Code: `p8_estimators.look_growth` and `look_poisson`, tested in tests/estimators/test_p8_breaks.py.

**Expected tightening**, as formulas now and numbers at the dry run. A look adds twelve months, so a
replication on new data alone has the power of a 12-month sample. That is less than the original
for H1, and far less for H2. Updates can confirm a large new effect, but they cannot firm up a small
one.

**Tipping points** are stated in the first findings file as the new-data estimate that would move
each label.

**Successor sources (RP rule 6):**
- ECI: if Epoch stops the index, the Benchmarking Hub's per-benchmark scores (check 14 set) carry
  the lag, as a logged deviation run beside the frozen version.
- EIA-860M: Form EIA-860 annual final data.
- G.17: no named successor.
- Drugs@FDA: CDER's novel approval lists.

**Event-driven releases** are not looks, and analyses of them are exploratory. These include
open-weight releases, rating actions and GDPval versions (RC).

## 15. Prior art and where we expect to agree or differ

All references below were checked on 2026-10-28 against a primary or registry page: the
publisher, NBER, arXiv, Epoch AI, the authors' site, Crossref or a government page. Where a working
paper has several versions, the version read is named. Nothing here is cited from memory. Numbers
quoted from them are in section 0.2.

**What we take.**
- *Method for the lag.* Epoch AI's open-versus-closed analyses measure the lag as the horizontal
  gap between record curves on a capability index. We take the record-curve construction, but not
  Epoch's catch-up rule (author decision 2026-10-28, prior-art audit). Epoch declares catch-up when the frontier model is not
  significantly better than the open model; our F(t) and O(t) compare point estimates (section 1.3).
  The significance rule shortens the lag, and Epoch reports that a point-estimate rule raises its
  January–May 2026 lag from 4 to about 6 months. The section 9 row L<sub>O</sub><sup>E</sup>
  applies Epoch's rule to our data:
  - Cottier, You, Martemianova and Owen (2024), "How far behind are open models?", Epoch AI, 4
    November 2024, epoch.ai/blog/open-models-report;
  - Emberson (2025), "Open-weight models lag state-of-the-art by around 3 months on average",
    Epoch AI data insight, 30 October 2025;
  - Edwards and Emberson (2026), "Open models lag state-of-the-art closed models by 4 months",
    Epoch AI, 29 May 2026;
  - Emberson (2026), "Chinese AI models have lagged the US frontier by 7 months on average since
    2023", Epoch AI, 2 January 2026.

  We add three things: a fixed window, interval inference with ECI measurement error, a trend test
  (H1b) and the cost-coverage step (H1c).
- *Measurement caveat.* Somala and Emberson (2025), "Frontier AI performance becomes accessible on
  consumer hardware within a year", Epoch AI, 15 August 2025. The best-scoring open model is more
  likely to be overfit to benchmarks, so benchmark lags may understate the real-use lag. This is
  the reason for the LMArena and check-14 robustness rows. Chan (2026), "Benchmark Mineability and
  the Financing of AI Innovation", NBER WP 35641: when benchmark scores move capital, targeted
  effort erodes the benchmark signal, a further reason benchmark lags may understate real-use lags
  (author decision 2026-10-28, prior-art audit). Lee and Barry (2026), "Open-weight models trail closed models in cyber capabilities
  by 6–7 months", Epoch AI, 16 October 2026: a domain index can show a longer lag than the general
  ECI, which supports reporting H1c by task family (section 16, figure 3) (author decision 2026-10-28, prior-art audit).
- *Cost unit.* Paper 1, and through it Cottier, Snodin, Owen and Adamczewski (2025), "LLM inference
  prices have fallen rapidly but unequally across tasks", Epoch AI, 12 March 2025.
- *Throughput.* Aghion, Jones and Jones (2019), "Artificial Intelligence and Economic Growth", in
  *The Economics of Artificial Intelligence: An Agenda* (NBER WP 23928). Growth is constrained by
  what is essential yet hard to improve. Jones (2026), "A.I. and Our Economic Future", NBER WP 34779
  (revised June 2026; *JEP*, Summer 2026). These are the theory behind H2. Amodei (2024), "Machines
  of Loving Grace" (essay, darioamodei.com) gives the limiting factors (speed of the outside world,
  constraints from humans, physical laws) and the "compressed century" against which Δ<sub>H2</sub>
  is described.
- *Pipeline parameters for 10.4.*
  - Jayatunga, Ayers, Bruens, Jayanth and Meier (2024), "How successful are AI-discovered drugs in
    clinical trials? A first analysis and emerging lessons", *Drug Discovery Today* 29(6): 104009,
    doi 10.1016/j.drudis.2024.104009 (PubMed abstract): the labelled alternative scenario in 10.4
    (author decision 2026-10-28, prior-art audit).
  - Wong, Siah and Lo (2019), "Estimation of clinical trial success rates and related parameters",
    *Biostatistics* 20(2): 273–286, doi 10.1093/biostatistics/kxx069.
  - DiMasi, Grabowski and Hansen (2016), "Innovation in the pharmaceutical industry: New estimates
    of R&D costs", *Journal of Health Economics* 47: 20–33.
  - Rand et al. (2025), "Queued Up: 2025 Edition", Lawrence Berkeley National Laboratory, December
    2025.
- *Revenue against cost (10.3, 11)* (author decision 2026-10-28, prior-art audit).
  - Sevilla, Petrovic and Ho (2026), "Can AI companies become profitable? Lessons from GPT-5's
    economics", Epoch AI Gradient Updates, 28 January 2026 (rev. 6 March 2026).
  - Shin (2026), "Can Hyperscalers Earn Back Their AI Infrastructure Investment? Value Creation,
    Value Capture, and Investment Recovery", SSRN, doi 10.2139/ssrn.7325339 (Crossref abstract;
    OpenAlex lists the author as Donghyun Park).
- *Diffusion prior (S6).* Mansfield (1961), "Technical Change and the Rate of Imitation",
  *Econometrica* 29(4): 741–766, doi 10.2307/1911817.

**Closest work, and where we expect to agree or differ** (expectations written now, before any
data; the table is filled after the run whatever it shows).

| Paper | What it does | Our expectation, and why |
|---|---|---|
| Epoch AI lag series (Cottier et al. 2024; Emberson 2025; Edwards–Emberson 2026; Emberson 2026) | Open-vs-closed and China-vs-US lags on benchmarks and ECI: about a year in 2024, 3–4 months in 2025–26 | Record curves on the same index, but a different catch-up rule (author decision 2026-10-28, prior-art audit): Epoch declares catch-up when the frontier model is not significantly better than the open model, which shortens the lag; our primary L<sub>O</sub> uses point estimates, and Epoch's own point-estimate variant gives about 6 months for January–May 2026. Their 3.5 (October 2025) and 4 months (May 2026) are compared with the L<sub>O</sub><sup>E</sup> robustness lag (section 9), like with like, where *agreement* is expected if our window and classes match theirs; the primary L̄<sub>O</sub> is expected to be longer than their headline numbers by construction. Other differences can come from our accessibility classes (Q2), the fixed window and ECI revisions. We report their point estimates against our 90% interval. Our H1b tests what their series suggest informally (a shrinking lag) |
| Krasnov (2026), "Valuing Anthropic and OpenAI Under Model Distillation: The Lead over Open-Weight Models Implied by AI Lab Valuations, 2024–2026", SSRN, doi 10.2139/ssrn.7654759 (Crossref abstract; full text not read) (author decision 2026-10-28, prior-art audit) | A lab's ECI lead over the best open-weight model (about 1 month for Anthropic through 2025; 7.7 months in October 2026); OpenRouter capability price premium decaying with a time constant of 6.9 months (90% 5.2–11.0); closed weights at 2.6× the price of equally capable open weights; DCF inversion of lab valuations | A lab-specific lead, not our frontier-vs-best-open L<sub>O</sub>(t), so *not comparable* in level with H1a; comparable in sign with H1b (his 1 → 7.7 months suggests a lengthening lead for one lab). His 6.9-month time constant is the comparison for S2's premium decay. His 2.6× price ratio is a second comparison for H1c beside Demirer et al. *Agree* if inside our 90% intervals (S2) or of the same sign (H1b) |
| Stanford HAI, AI Index 2025, Technical Performance chapter | Closed-over-open Arena lead fell from 8.04% (January 2024) to 1.70% (February 2025) | A gap in score, not in months. *Not comparable* with H1a; the LMArena robustness lag is the nearest |
| Stanford HAI, AI Index 2026, hai.stanford.edu/ai-index/2026-ai-index-report (author decision 2026-10-28, prior-art audit) | "As of March 2026 Anthropic's top model leads by just 2.7%", in a US-vs-China comparison | A US-vs-China score gap, not open vs closed and not in months. *Not comparable* with H1a |
| Demirer, Fradkin, Tadelis and Peng (2025), "The Emerging Market for Intelligence: Pricing, Supply, and Demand for LLMs", NBER WP 34608 | OpenRouter and Azure data; open models about 90% cheaper than closed models of comparable intelligence; frequent turnover of leading models; short-run price elasticity just above 1 | The closest market evidence for H1. Their price gap implies high cost coverage (H1c above 0.5) on tasks where open models reach the capability. *Differ* if H1c is below 0.5, which would mean the frontier's success advantage outweighs its price on most usage-weighted tasks |
| Fradkin (2025), "Demand for LLMs: Descriptive Evidence on Substitution, Market Expansion, and Multihoming", arXiv 2504.15440 | Differentiation and multihoming may let providers keep demand and pricing power despite rapid progress | The main counter to H1. H1c measures list-price coverage, not choice. A high C<sub>O</sub> alongside a persistent frontier revenue share (10.3) would *agree* with Fradkin that buyers pay for something the cost unit misses |
| Egan, Russel, Shi and Yao (2026), "Competition in Generative AI: Evidence from Consumer Demand", NBER WP 35953 (author decision 2026-10-28, prior-art audit) | Card data for 174 million consumers: about 2.9% of US consumers pay for a major GenAI service (April 2026); annual retention 20–45%; switching rises around major releases; high price sensitivity and limited pricing power unless quality differentiates | Consumer side only (H1c uses API list prices). *Agrees* with H1's commoditisation premise and *differs* from Fradkin on the persistence of pricing power |
| Bergemann, Bonatti and Smolin (2026), "Menu Pricing of Large Language Models", arXiv 2502.07736 (v2) (author decision 2026-10-28, prior-art audit) | Optimal LLM contracts are committed-spend plans with tokens at marginal cost, extended to a proprietary leader competing with open-source alternatives | Theory for why list prices (H1c's input) may not be the margin on which frontier labs compete; read with Fradkin. *Not comparable* |
| Korinek and Vipra (2025), "Concentrating Intelligence: Scaling and Market Structure in Artificial Intelligence", *Economic Policy* 40(121): 225–256 (NBER w33139) | Economies of scale and scope push toward concentration and tipping at the frontier | Predicts concentration of the frontier, not erosion of its rent. H1 *agrees* that followers catch up below the frontier, and *differs* on whether the frontier's rent survives. H1a/H1c cannot settle the rent; 10.3 describes it |
| Azoulay, Krieger and Nagaraj (2024), "Old Moats for New Models: Openness, Control, and Competition in Generative AI", NBER WP 32474; Habibi (2025), "Open Sourcing GPTs: Economics of Open Sourcing Advanced AI Models", arXiv 2501.11581; Xu, Wang, Chen and Xie (2025), "The Economics of AI Foundation Models: Openness, Competition, and Governance", arXiv 2510.15200 (author decision 2026-10-28, prior-art audit) | Openness as a strategic choice: control of complementary assets favours concentration; the probability of open-sourcing falls as a model's lead grows (Habibi); an "openness trap" (Xu et al.) | Open releases are selected, so L<sub>O</sub> measures the *released* open frontier, not the followers' capability frontier (S1 covers closed followers). *Not comparable* in level; stated beside H1a |
| Gans (2024), "Market Power in Artificial Intelligence", NBER WP 32270 | Persistence of market power depends on data and complementary assets | Background; *not comparable* |
| UK Competition and Markets Authority (2023), "AI Foundation Models: Initial report" | Open models lower entry barriers | Agrees in direction with H1; no estimate to compare |
| Gundlach, Lynch, Mertens and Thompson (2025, v2 2026), "The Price of Progress: Price Performance and the Future of AI", arXiv 2511.23455 | Fixed-performance prices fall 5–10× a year; frontier running cost rises 3–18× a year | The two-price fact H1 rests on. Paper 1 tests the price side. H1c *agrees* if the frontier is the cheapest per completed task on only a minority of tasks |
| Du (2026), "Tiered Super-Moore's Law: Price Evolution, Production Frontiers, and Market Competition in LLM Inference Services", arXiv 2603.28576 (v1) (author decision 2026-10-28, prior-art audit) | Token prices fell about 600-fold (2020–2026); price half-life 1.10 years (economy tier) and 1.55 years (mid tier); flagship prices show a near-zero exponential fit; a break in May 2024 | A second source for the two-price fact beside Gundlach et al. Context; *not comparable* with H1a–c |
| Aghion–Jones–Jones (2019); Jones (2026); Jones and Tonetti (2026), "Past Automation and Future A.I.: How Weak Links Tame the Growth Explosion" (v0.5, May 2026) | Weak links and Baumol effects slow AI-driven acceleration | H2 *agrees* if throughput shows no acceleration of practical size. A detected acceleration in a sector would *differ* for that sector |
| Erdil and Besiroglu (2023, v3 2024), "Explosive growth from AI automation: A review of the arguments", arXiv 2309.11690; Davidson (2021), "Could Advanced AI Drive Explosive Economic Growth?", Open Philanthropy | Regulation and physical bottlenecks are unlikely to be decisive | The opposite expectation to H2. Our tests are early and low-powered (section 12), so neither side can be rejected by an inconclusive result, and we say so |
| Storm (2026), "Russell's Teapot: Dispatches From the Final Stage of the AI Bubble", INET WP 249, doi 10.36687/inetwp249 (author decision 2026-10-28, prior-art audit) | Net productivity effects too small to justify AI capex | The other side from Erdil–Besiroglu on H2's premise; *not comparable* with δ |
| Korinek and Suh (2024), "Scenarios for the Transition to AGI", NBER WP 32255; Trammell and Korinek (2023, rev. 2026), "Economic Growth under Transformative AI", NBER WP 31815 | Outcomes hinge on scarce, irreproducible factors and returns to scale | Frames 10.4; *not comparable* with δ |
| Lamb (2026), "AI Infrastructure and Regional Electricity Demand: Evidence from U.S. Interconnection Queues", SSRN, doi 10.2139/ssrn.6446446 (Crossref abstract) (author decision 2026-10-28, prior-art audit) | ERCOT demand up about 27% (2019–2025) against flat PJM and MISO; uses the LBNL queue data with synthetic control | Uses the same LBNL queue data as S4; regional evidence that load, not only generation, is queued. Context for H2b and S4; *not comparable* with δ<sub>b</sub> |
| Acemoglu (2025), "The Simple Macroeconomics of AI", *Economic Policy* 40(121): 13–58 (NBER w32487) | At most about 0.66% TFP over ten years | A low value for AI even on human tasks. *Not comparable* with H2's throughput rates |
| Bloom, Jones, Van Reenen and Webb (2020), "Are Ideas Getting Harder to Find?", *AER* 110(4): 1104–1144 | Research productivity is falling | Counter-pressure on H2's idea channel. Background for 10.4 |
| Wachter and Wachter (2026), "What Investment Data Implies about the AI Transition", NBER WP 35290 (June 2026, revised October 2026; title added; author decision 2026-10-28, prior-art audit) | Size of the AI capex buildout | The financing block (Q4); not used here |
| Kwa et al. (2025, v4 2026), "Measuring AI Ability to Complete Long Software Tasks", arXiv 2503.14499 | METR time horizons | Input through Paper 1's success model |

*Agree*: their estimate lies inside our 90% interval (or has the same sign, where measures
differ). *Differ*: it lies outside. *Not comparable*: the measure, unit or period differs, with the
reason given.

**Not verified, not cited:**
- a "1 July 2026 update" of LBNL's queue figures quoted in loving_grace_bottlenecks.md (2,061 GW,
  median over 5 years, 75% withdrawn). It does not match the 2025 edition, and emp.lbl.gov
  returned 403;
- all OpenRouter token-share figures (aggregators only);
- a student paper estimating OpenRouter demand (Lisk, NYU Stern, 2026; seen in search, not opened);
- Hagiu–Wright and Bresnahan on AI markets (not searched);
- the placement of Gans (2024) in the *Annual Review*.

The AI Index 2026 gap (now in the table above as a US-vs-China gap) and the CMA's April 2024 update
("AI Foundation Models: Update paper", 11 April 2024, updated 16 April 2024; landing page only)
were removed from this list after the prior-art audit verified them (author decision 2026-10-28, prior-art audit).

**The plan's novelty claim** (P8-AD3) (author decision 2026-10-28, prior-art audit). The plan says no paper found "models
frontier-lab economics jointly with open-weight competition and financing conditions" (search
incomplete). The prior-art audit found that at least six 2026 papers now cover parts of it:
- Van Nieuwerburgh (2026), "Financing the AI Buildout", NBER WP 35865, models the financing
  structures of the buildout;
- BIS Bulletins 137 (circular relationships among AI firms) and 140 (credit structures and
  spillovers) measure circularity and credit structures;
- Acedo (SSRN 7561480) tests where the off-balance-sheet risk sits;
- Fidelman and Wycherley (SSRN 7391119) price data-centre ABS;
- Fang (SSRN 7643251) compares the financing gap with the dot-com boom;
- Krasnov (SSRN 7654759) links the open-weight lead to lab valuations.

The remaining gap is narrower: joint modelling of open-weight catch-up *and* financing *and* the
link to labour markets. This document covers only the first part; the financing papers are carried
to Paper 8b (section 18; docs/research_notes/costs_financing.md). Demirer et al. and Korinek–Vipra
remain the nearest on market structure.

## 16. Figures (presentation only; docs/figure_style.md)

Python writes tidy files, and R draws them with `R/figures/theme_ailabor.R`. Each figure is
produced as light and dark PNGs and as a PDF.

1. **Record curves.** F(t), O(t) and F<sub>−ℓ</sub>(t) over time on the ECI scale, with the
   horizontal gap L<sub>O</sub>(t) drawn at quarterly marks. ECI-draw bands (50/90/95%) on O(t)
   only. Direct labels.
2. **Lag over time.** L<sub>O</sub>(t) with nested bands and the 6-month reference. Shaded:
   [6 − Δ, 6 + Δ] = [3, 9] months.
3. **Coverage.** C<sub>O</sub>(t) over Paper 1's window with nested bands, a 0.5 reference and
   shaded [0.4, 0.6]. A small-multiple panel by task-duration family.
4. **Estimates by family.** Two coefficient plots with nested 90/95% intervals, each against its
   ±Δ (shaded), and the label as a text column:
   - panel A, the confirmatory family H1a and H1b (Holm), with H1c beside it as a descriptive row (no label);
   - panel B, the secondary family H2a–c (BH), headed by its no-power statement.
5. **Throughput series.** One small multiple per sector of log throughput with the pre-break trend
   extrapolated (bands) and the post-break path. Upstream series (S3–S5) are shown in a second row.
   NBER recessions shaded.
6. **Catch-up times.** Kaplan–Meier curve of τ<sub>e</sub> (S6 context) with its band, and quantile
   dotplots of the Bayesian posterior lag under both priors.
7. **Money.** Frontier rent per generation and frontier-only spending share, with intervals and
   labelled ranges marked as such.

## 17. Reporting

- Every estimate listed here goes to papers/p8_frontier/analysis/findings.yaml, whatever its sign
  or label. Each entry carries the estimate, SEs, 90% and 95% intervals, raw and adjusted p, Δ,
  MDE, T and the number of models.
- Results lead with sizes in months, shares and dollars (section 11). The label is a column.
- One interpretation section, written after all results are in, covers every result with its label
  beside it (ES rule 8.4).
- Findings that support H1 or H2, contradict them, or are inconclusive get equal prominence.
- Exploratory analyses go in their own section and are never relabelled.
- A METHODS.md is mapped to code and tests, as for every paper.
- **Hand-offs.**
  - To Paper 9: the H1 lag distribution and coverage path (inputs to H3).
  - To the flagship: the lag in place of the plan's central 4–7-month assumption, with its interval.
  - To Paper 11: none from this document. Paper 11's expectation of correction probabilities is an
    open dependency on Paper 8b (Q4). Until 8b is run, Paper 11 keeps its frozen equal weights.

## 18. Out of scope for this document

- H3 (Paper 9).
- The financing block: capex, debt and lease commitments; spreads, CDS and ratings; equity
  valuations; event studies of rating actions; distress probabilities; expectation schemes.
- Paper 11's cell weights and Paper 12's term structure.
- Export controls.
- Lab-level private financials beyond labelled ranges.

**Decided (Q4, 2026-10-28):** the financing block is preregistered in a separate, later Paper 8b
document (`preregistration/p8b_financing.md`, not yet written). It must be frozen before any spread,
valuation or capex outcome is examined. It will also fix how Paper 8 supplies Paper 11's cell
weights, under Paper 11's frozen rule (weights only), and whether it adopts Paper 12's bust curve
as the term structure.

**Bubble tests and the financing literature go to Paper 8b, not here** (P8-AD3) (author decision 2026-10-28, prior-art audit).
This document's families (H1 confirmatory; H2 and S1–S6 secondary) contain no bubble or financing
hypothesis, so a bubble test added here would have no family to sit in and would only add an
unplanned exploratory result. Paper 8b will therefore pre-specify the technology-adjusted bubble
test of Chen, Chen, Huang, Li and Zhang (2026), "Technology Fundamentals and False Bubble
Detection", arXiv 2604.25826 (v3), wherever it uses a PSY/GSADF test (or state why not), because
raw PSY tests are oversized when fundamentals reflect GPT adoption (Chen et al.). When 8b
is drafted it will also treat Van Nieuwerburgh (NBER WP 35865) and Acedo (SSRN 7561480) as close
prior work with replication framing, take the ABS premium (Fidelman–Wycherley) and the financing-gap
measure (Fang) as candidate outcome series, and use Huang's GPU rental-value decay (17–32% a year)
for economic depreciation. The seed list is in docs/research_notes/costs_financing.md ("Paper 8b
seed").

## Appendix A. Author decisions (2026-10-28)

Every item was decided by the author on 2026-10-28 (docs/decisions.md). Two were decided
differently from the draft's proposal: Q5 (reference 6 months, not 12) and Q12 (H2 secondary). Rows
P8-AD1 to P8-AD4 come from the prior-art audit (docs/research_notes/prior_art_audit_p1_p8_p11_p12.md)
and were accepted as recommended (author decision 2026-10-28, prior-art audit).

| # | Item | Decision | Draft proposal and alternatives not taken | Why it matters |
|---|---|---|---|---|
| Q1 | Capability scale for H1a/H1b | **Decided 2026-10-28: as proposed.** ECI primary (release dates, accessibility and CIs for 270 models from 2023-02; capability, not price, is the question); Zhu θ as robustness | Zhu θ primary, matching Paper 1 B2; both co-primary | Paper 1 chose θ for a price question; ECI is Paper 1's own alternative scale, so neither contradicts Paper 1 |
| Q2 | Accessibility classes | **Decided 2026-10-28: as proposed.** Publicly usable = API, open weights (all three), hosted; open-weight = ECI group "Open weights"; unrestricted only as robustness; ECI label over Zhu's flag | Only unrestricted licences as open weights; "Limited access" in the frontier | Restricted and non-commercial licences may not cap commercial prices |
| Q3 | The plan's revenue-based ways to fail | **Decided 2026-10-28: as proposed.** Descriptive, labelled ranges, no verdict (section 10.3) | A confirmatory test of frontier revenue growth against cost growth on published figures | Private-lab figures are not measured data |
| Q4 | Financing block and the Paper 11 and 12 hand-offs | **Decided 2026-10-28: as proposed.** A separate, later Paper 8b preregistration, frozen before any spread, valuation or capex outcome is examined. Paper 11's expectation of correction probabilities is an open dependency (section 18; docs/decisions.md) | Fold into this document; keep financing descriptive for good | Paper 11 keeps equal weights until 8b is run |
| Q5 | Margins and references | **Decided 2026-10-28: H1a reference 6 months (not the proposed 12), Δ 3 months**; H1b Δ 2 months a year; H1c reference 0.5, Δ 0.10; H2 Δ 0.10 log points a year. Chosen knowing the published Epoch estimates of 3–7 months, so that the test can fail either way (section 0.2) | Proposed 12 months (the wording's boundary); Δ 1 month; H1c Δ 0.05; H2 Δ 0.05 or 0.20 | With 12 months the published estimates already pointed to one label |
| Q6 | Multiple testing | **Decided 2026-10-28:** Holm within H1 (H1a–c), the only confirmatory family; H2 as in Q12 | Proposed Holm within H1 and within H2; one Holm family of six | — |
| Q7 | OpenRouter token volumes | **Decided 2026-10-28: as proposed.** Not used for now; Paper 1's task weights; revisit only if permission is granted; no contact or account | Ask OpenRouter now; drop the question | No licensed volume source |
| Q8 | H2b and S4 details | **Decided 2026-10-28: as proposed.** All technologies including storage, storage also separately; LBNL queue data secondary only, after its terms are read | Exclude storage; LBNL durations as the main grid measure | Storage is a large share of recent additions |
| Q9 | H1 window | **Decided 2026-10-28: as proposed.** 2024-01 to the cut-off | 2023-06; 2025-01 | Era mixing against power |
| Q10 | ECI uncertainty | **Decided 2026-10-28: as proposed.** Independent normal draws from the published CIs | Epoch's own draws if published; ignore ECI error | Correlated errors would understate uncertainty |
| Q11 | Dollar translations | **Decided 2026-10-28: as proposed.** Published unit values chosen before the freeze and listed in config, each with its source | Physical units only | ES rule 8 asks for economic size |
| Q12 | Is H2 confirmatory? | **Decided 2026-10-28: H2 (H2a–c) is secondary (not the proposal).** It is reported in full with the no-power statement first, as its own Benjamini–Hochberg family at 10%, as Paper 2's H3/H4 | Proposed confirmatory with a no-power statement; H2c alone confirmatory | H2a/b are expected inconclusive at Δ |
| Q13 | Planned looks | **Decided 2026-10-28: as proposed.** L = 3 for every hypothesis, dates as in section 14 | L = 2; H2 looks every two years | Fixes the Bonferroni α now |
| P8-AD1 | Krasnov (2026) (author decision 2026-10-28, prior-art audit) | **Decided 2026-10-28: as recommended.** His numbers listed in section 0.2 as seen; a "Closest work" row in section 15 (not comparable in level with H1a; sign for H1b; S2 and H1c comparisons); the H1a reference and margins unchanged | Change the reference after seeing his 7.7 months | Changing the reference after seeing a published estimate would be tuning |
| P8-AD2 | Epoch's catch-up rule (author decision 2026-10-28, prior-art audit) | **Decided 2026-10-28: as recommended.** Point-estimate L<sub>O</sub> stays primary; robustness lag L<sub>O</sub><sup>E</sup> with Epoch's rule (section 9), outside all families; Epoch's point-estimate sensitivity (about 6 months) disclosed in section 0.2; section 15 says the definitions differ | Keep "same construction" and expect agreement | The significance rule shortens the lag mechanically |
| P8-AD3 | Novelty claim and Paper 8b (author decision 2026-10-28, prior-art audit) | **Decided 2026-10-28: as recommended.** Novelty sentence rewritten (section 15); Paper 8b seeded in costs_financing.md; the Chen et al. technology-adjusted bubble test goes to Paper 8b, because this document's families have no bubble or financing hypothesis (section 18) | Bubble test as exploratory here | 8b is not yet written, so adopting the 2026 papers costs no design freedom |
| P8-AD4 | Phase success rates (author decision 2026-10-28, prior-art audit) | **Decided 2026-10-28: as recommended.** Jayatunga et al. (2024) as a labelled alternative scenario in 10.4 beside the Wong–Siah–Lo baseline; H2a–c unchanged | Baseline only | The only published estimate found of an early- vs late-phase split |

## Appendix B. Author decisions on the dry run (2026-11-02)

Decided by the author on 2026-11-02, "all as recommended", before any real data and before the
freeze (docs/decisions.md, entries "Paper 8 dry run, author decisions 1–5" and their results).

| # | Item | Decision | Outcome |
|---|---|---|---|
| D1 | Noisy-lag bias (check 1) | Accept and disclose beside every lag with its MCSE; no correction | Section 6.1 |
| D2 | H1a interval (check 2) | Pre-freeze comparison of NW fixed-b (S = 1.3√T; b = 0.25, 0.5, 1) and EWC, each with and without Rubin's rule; most cells in band, ties by worst-cell distance from 90%, then order; fallback EWC of record | Selected EWC (point series), 12 of 21 cells; no candidate passed; EWC of record, disclosed |
| D3 | H1c (check 4) | Descriptive; out of the Holm family; Rubin/fixed-b variants as robustness only | Family H1 = {H1a, H1b}; R1 89–92%, R2 94–95% coverage |
| D4 | H1b (check 3 power) | Keep the union rule; disclose power at Δ | Section 6.2 |
| D5 | H2 size (check 5) | Bootstrap-calibrated critical values (restricted AR-sieve, B = 999) | Size in band in 4 of 10 null cells |
| D6 | H2 after the re-run | Bootstrap stays the test of record; each null cell's size and H2c's lower power disclosed beside every H2 result | Section 6.4 |
| D7 | H1a under persistence | Report the simulated EWC coverage at the real series' ρ̂ (nearest check-2 cell); reporting only | Section 6.1 |
| D8 | Other lag-level rows | S1 level and the lag robustness rows use EWC on the point series, NW fixed-b beside | Section 6.1 |


## Appendix C. Author decisions on the pre-freeze questions (2026-11-02)

Decided by the author on 2026-11-02 (PR #131 comment), "all as recommended", before any real
Paper 8 data and before the freeze (docs/decisions.md, entry "Paper 8, author decisions A1–A9").

| # | Item | Decision |
|---|---|---|
| A1 | Unit values and frontier task-volume range (section 11, Q11) | A research pass proposes published sources for each value; the author picks; the picks go into the config before the tag |
| A2 | Scenario model (section 10.4) | Pipeline model (starts × product of phase success rates, lagged by phase durations) times the A1 unit values, discounted over a stated WACC range; written as a design note for approval before the tag |
| A3 | Revenue and cost ranges (section 10.3) | Press and Epoch figures collected after the freeze (descriptive; no test depends on them) |
| A4 | OEWS weights (section 9) | An occupation's OEWS employment (national, May 2023) is split equally over its AEI tasks, so occupation shares equal OEWS employment shares |
| A5 | ECI↔Zhu crosswalk (section 4.3) | Model names and organisations (no ECI values) may be read at the layout step; match on normalised name plus organisation; the unmatched list is logged; fallback is Zhu's open-weights flag |
| A6 | H1 tipping points (section 14) | se of the 12 new months = first run's EWC se × √(T_first/12) (constant long-run variance); the H1b union threshold uses the same scaling |
| A7 | Looks, "both agree" (section 14) | The pooled interval carries the label the frozen rule would give the look's interval |
| A8 | Findings MDE and power at Δ (section 17) | H1a/H1b: the nearest check-2/3 cell at ρ̂ and T; H2: the cell matching the section 8 pretest's level process and, for H2a, the φ nearest the Pearson dispersion; MDE = first grid point with power ≥ 0.80 |
| A9 | Section 16 figures | Built after the freeze (presentation only) |


## Appendix D. Author decisions on the step-2 questions (2026-11-03)

Decided by the author on 2026-11-03 (PR #131 comment), before any Paper 8 outcome was computed
and before the freeze (docs/decisions.md, entry "Paper 8, author decisions on PR #131 step-2
questions").

| # | Item | Decision |
|---|---|---|
| D-A1 | Unit values and task-volume range (section 11) | As recommended: drugs CBO (2021) point, Prasad–Mailankody (2017) and Deloitte range ends; power EIA (2024) capital costs by technology mix, NREL ATB band; fabs Census ACES NAICS 3344 capex ÷ capacity change (derived), SIA–BCG (2024) and CHIPS awards range ends; task volume V3 (derived) low end, V1 ([unverified]) high end |
| D-A2 | Scenario model (section 10.4) | Approved as drafted (form, H = 15, s ∈ {0, 0.5, 1}, WACC drugs 7–12%, power 5–8%, fabs 8–12%, starts from the pre-break trend); "net of the higher cost of capital" = PV at the high end of the WACC range; the PV-difference reading is dropped |
| D-A5 | ECI↔Zhu model map (section 4, item 3) | A logged names-only map (ECI name ↔ Zhu API id ↔ organisation; no prices, scores or outcomes); normalisation rules fixed and committed first; ambiguous pairs hand-checked on names, organisations and release information and logged; committed before the tag; unmatched models keep Zhu's open-weights flag |
| D-L | LMArena licence map (section 9) | Proprietary → API access; Apache/MIT → open weights (unrestricted); non-commercial → open weights (non-commercial); any other named licence → open weights (restricted use); missing or unrecognised → "unknown", never guessed |
| D-LD | Loaders (section 5, S3) | H2a NDA chemical types 1 and 1,4 (plus original BLAs); H2b includes retired generators by online date; S3 reads an untyped past date as actual (count disclosed) and an untyped future date as estimated; Phase 1 starts typed estimated are excluded even when past (count disclosed; decided 2026-11-03 after the step-2 report) |
| D-M | Manual downloads | BLS OEWS May 2023 and LBNL Queued Up downloaded by the author into data/raw/manual/; provenance and layout check follow. OEWS and LBNL Queued Up both done 2026-11-04 (see docs/decisions.md) |
