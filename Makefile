PYTHON ?= python
SCRIPT := dupcheck.py

.PHONY: help test run clean

help:
	@echo "make test   - run the test suite"
	@echo "make run    - show the CLI help"
	@echo "make clean  - remove caches and build artifacts"

test:
	$(PYTHON) -m pytest -q

run:
	$(PYTHON) $(SCRIPT) --help

clean:
	rm -rf __pycache__ .pytest_cache tests/__pycache__ *.egg-info build dist
