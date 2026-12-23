# How Far Behind Are Open-Weight AI Models?

Data, code and paper sources for Marek Kolodziej, *How Far Behind Are Open-Weight AI Models? Capability Lags, 2024–2026* (2026, version 14.2).

**Summary.** For each month from January 2024 to October 2026, we ask how long ago any public model first reached the score that the best downloadable model has now, on the Epoch Capabilities Index. This lag averaged 6.24 months, and 4.89 from July 2024 on. In the middle 90% of Epoch's own 500 bootstrap refits, the overall mean lies between 5.23 and 8.38 months. The lag was 10 to 15 months in the first half of 2024, fell to two in July 2024 and has moved between 1 and 8 since. The June 2024 peak is fragile: 15 months on the scores used here, 5 on a file Epoch published nine days later with a new method. Open-weight models matched 7 of the 17 public records that can be judged within six months, and the median wait was seven months. Whether the gap is closing remains unclear.

- Working paper with its supplement: [`working-paper/how_far_behind_open_weight_models.pdf`](working-paper/how_far_behind_open_weight_models.pdf) (version 14.2, 22 December 2026; paper pages 1–11, supplement pages 12–26).
- Archive: each GitHub release is archived on Zenodo, [doi.org/10.5281/zenodo.25554801](https://doi.org/10.5281/zenodo.25554801) (all versions).

## Rebuild the main numbers

This needs Python 3.10 or later, no packages and no download:

```bash
cd open_weight_lags/replication
python lag_table.py      # 212 lag-months over 34 months (mean 6.24); 7 of 17 records matched within six months
python joint_range.py    # 5.23 to 8.38 months over Epoch's 500 joint samples
```

[`open_weight_lags/replication/README.md`](open_weight_lags/replication/README.md) describes the inputs and outputs.

## Rebuild the rest

**Setup.** Python 3.12 and [uv](https://docs.astral.sh/uv/). `uv sync --locked --extra dev` installs the exact versions in `uv.lock`. [Tectonic](https://tectonic-typesetting.github.io/) builds the PDFs, and R 4.6 with `renv` redraws the figures.

```bash
uv sync --locked --extra dev
.venv/bin/python -m pytest tests -q
.venv/bin/python open_weight_lags/replication/rerun_estimates.py    # reruns the estimators, compares with the stored results
make paper OUT=/tmp/lags                                           # tables, figures and the three PDFs
```

`rerun_estimates.py` covers every result that reads the index. The single-benchmark and LMArena rows also need `--hub` and `--lmarena`, with the files listed in `data/provenance.jsonl`. Epoch overwrites its zip at each update, so the exact file may no longer be available.

| You can | You can't |
|--|--|
| rebuild every monthly lag, record and wait from the included scores | rebuild the single-benchmark rows without Epoch's file of 3 November 2026 |
| rerun the paper's intervals, tests and sensitivity checks on the index | see or rerun the withheld cost results or the dropped throughput tests |
| regenerate every table, figure and PDF from the stored results | check the dates in the internal decision log |

## Repository map

| Path | Contents |
|--|--|
| `open_weight_lags/replication/` | stand-alone scripts, Epoch's scores and samples, the monthly table and the record table |
| `open_weight_lags/analysis/` | `lag_record.json`, the stored results behind every number; the later calculations; the note on the interval correction |
| `open_weight_lags/paper/`, `popsci/`, `figures/` | the paper, the supplement, a plain-language version, the figures and their data |
| `src/open_weight_lags/` | the estimators, loaders and simulation checks |
| `preregistration/` | the analysis plan, frozen internally on 5 November 2026, and its two amendments |
| `config/` | the settings the lag results read |
| `data/provenance.jsonl` | the downloads of record: address, time, size, sha256 |
| `tests/` | tests of the estimators and of the replication scripts |
| `WITHHELD.json`, `MANIFEST.sha256` | what was left out, redacted or adapted, with the originals' sha256; checksums of this repository |

Version 14.2 changes names, not numbers: version 14.1 used the file names of the author's internal repository, and that release keeps them.

## What isn't here

- **Cost results.** The plan included a comparison of what open and closed models cost per task. Its inputs originate with Artificial Analysis, and whether results derived from them may be published was unclear. They are withheld; the paper says so in Section 6.1.
- **Throughput tests.** Tests of drug approvals, generating capacity and chip capacity were computed and dropped, because the paper is now only about lags. The supplement states their outcome; the estimates aren't here.
- **Internal files.** The author's internal decision log, named in the paper and the plan, isn't here. The commit hashes and the tag
  `prereg-p8-v1` that the paper gives as evidence of the freeze belong to the internal repository. The plan was frozen internally, not registered publicly.
- **References to other studies.** In the plan and its first amendment they are replaced by neutral wording. The plan's header gives the original's sha256.
- **Code and settings this paper doesn't use.** What is kept computes the same numbers as before.

## Data

| Source | Use | Terms | Here? |
|--|--|--|--|
| Epoch AI, "Capabilities & benchmarking", [epoch.ai/benchmarks](https://epoch.ai/benchmarks), files of 3 and 12 November 2026 | index scores, dates, access labels, joint samples | CC BY 4.0 | the index tables and samples only |
| LMArena, [leaderboard dataset](https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset) | one robustness row | CC BY 4.0 | no |
| METR, [Time Horizon 1.1](https://metr.org/blog/2026-01-29-time-horizon-1-1/) | doubling times | CC BY 4.0, by METR's permission of 18 November 2026 | no; aggregates only |

Epoch's zip also holds two benchmarks that Artificial Analysis runs or hosts (SciCode and CritPt). They aren't inputs to the index, no result uses them, and they aren't included here.

## How to cite

```bibtex
@unpublished{kolodziej2026howfar,
  author = {Kolodziej, Marek},
  title  = {How Far Behind Are Open-Weight {AI} Models? Capability Lags, 2024--2026},
  year   = {2026},
  note   = {Working paper. Code and data: https://github.com/mkolod/open-weight-lags}
}
```

## License

MIT for the code; CC BY 4.0 for the paper text, figures, tables, stored results and documentation. Epoch's data keep Epoch's credit. See [`LICENSE`](LICENSE).

AI disclosure: the author used an AI assistant (Claude, Anthropic) for coding and drafting and reviewed all content, for which the author is responsible.
