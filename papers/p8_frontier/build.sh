#!/usr/bin/env bash
# Paper 8: one command from the stored record (analysis/lag_record.json) to the three
# PDFs: supplement, paper and pop-sci version. Run from the repository root of a checkout of the commit
# built:   make p8-paper OUT=<dir>
# PYTHON defaults to `uv run python` (environment from uv.lock); R packages come from renv.lock.
set -euo pipefail
ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
OUT=${OUT:-$ROOT/papers/p8_frontier/paper}
PY=${PYTHON:-uv run python}
TECTONIC=${TECTONIC:-tectonic}
P=papers/p8_frontier
mkdir -p "$OUT"

# 1. tables and macros (checks the sha256 of the stored record)
(cd $P/paper && $PY make_tables.py)

# 2. figures: tidy inputs, then R (renv library restored from renv.lock)
$PY $P/analysis/figures/make_inputs.py $P/figures/data
# RDIR: a checkout whose renv library is restored (default: this one); R/figures/theme_ailabor.R is read there
RDIR=${RDIR:-$ROOT}
(cd "$RDIR" && Rscript -e 'if (!isTRUE(renv::status()$synchronized)) renv::restore(prompt = FALSE)' >/dev/null &&
  Rscript "$ROOT/$P/analysis/figures/make_figures.R" "$ROOT/$P/figures/data" "$ROOT/$P/figures" "$ROOT/$P/popsci/figures")

# 3. the three PDFs (two passes each for cross-references)
(cd $P/paper && for i in 1 2; do $TECTONIC -k supplement.tex >/dev/null && $TECTONIC -k paper.tex >/dev/null; done)
(cd $P/popsci && $TECTONIC -X compile popsci.tex --outdir "$OUT" >/dev/null)
cp $P/paper/paper.pdf "$OUT/p8_frontier.pdf"
cp $P/paper/supplement.pdf "$OUT/p8_frontier_supplement.pdf"
mv "$OUT/popsci.pdf" "$OUT/p8_frontier_popsci.pdf"
ls -l "$OUT"/p8_frontier*.pdf
