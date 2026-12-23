#!/usr/bin/env bash
# One command from the stored record (analysis/lag_record.json) to the three
# PDFs: supplement, paper and pop-sci version. Run from the repository root of a checkout of the commit
# built:   make paper OUT=<dir>
# PYTHON defaults to `uv run python` (environment from uv.lock); R packages come from renv.lock.
set -euo pipefail
ROOT=$(git rev-parse --show-toplevel)
cd "$ROOT"
OUT=${OUT:-$ROOT/build}
PY=${PYTHON:-uv run python}
TECTONIC=${TECTONIC:-tectonic}
P=open_weight_lags
mkdir -p "$OUT"

# 1. tables and macros (checks the sha256 of the stored record)
(cd $P/paper && $PY make_tables.py)

# 2. figures: tidy inputs, then R (renv library restored from renv.lock)
$PY $P/analysis/figures/make_inputs.py $P/figures/data
Rscript -e 'if (!isTRUE(renv::status()$synchronized)) renv::restore(prompt = FALSE)' >/dev/null
Rscript $P/analysis/figures/make_figures.R $P/figures/data $P/figures $P/popsci/figures

# 3. the three PDFs (two passes each for cross-references)
(cd $P/paper && for i in 1 2; do $TECTONIC -k supplement.tex >/dev/null && $TECTONIC -k paper.tex >/dev/null; done)
(cd $P/popsci && $TECTONIC -X compile popsci.tex --outdir "$OUT" >/dev/null)
cp $P/paper/paper.pdf "$OUT/paper.pdf"
cp $P/paper/supplement.pdf "$OUT/supplement.pdf"
mv "$OUT/popsci.pdf" "$OUT/article.pdf"
ls -l "$OUT"/{paper,supplement,article}.pdf
