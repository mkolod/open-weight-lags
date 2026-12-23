# The three PDFs from the stored lag record: make paper OUT=<dir>
.PHONY: paper test
paper:
	OUT=$(OUT) open_weight_lags/build.sh

test:
	uv run python -m pytest tests -q
