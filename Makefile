# The three PDFs from the stored lag record: make p8-paper OUT=<dir>
.PHONY: p8-paper test
p8-paper:
	OUT=$(OUT) papers/p8_frontier/build.sh

test:
	uv run python -m pytest tests -q
