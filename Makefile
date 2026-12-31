PYTHON ?= python3
TECTONIC ?= tectonic

.PHONY: all test results check paper profile storage

all: paper

test:
	$(PYTHON) -m unittest discover -s tests -v

results: test
	$(PYTHON) -m bcip.experiment

check: test
	$(PYTHON) -m bcip.experiment --check

paper: results
	cd paper && SOURCE_DATE_EPOCH=1798675200 $(TECTONIC) --keep-logs main.tex
	@if grep -E 'Overfull|Missing character|undefined references|undefined citations' paper/main.log; then exit 1; fi

profile:
	$(PYTHON) -m bcip.experiment --profile

storage:
	@$(PYTHON) -m bcip.storage
