PYTHON  ?= python3
VENV    := venv
PY      := $(VENV)/bin/python
PIP     := $(VENV)/bin/pip
CONFIG  ?= config.json
MAZEGEN := mazegenerator-2.1.0-py3-none-any.whl

.PHONY: install run debug clean lint lint-strict test package

$(PY):
	$(PYTHON) -m venv $(VENV)

install: $(PY)
	$(PIP) install --upgrade pip
	$(PIP) install $(MAZEGEN)
	$(PIP) install -r requirements-dev.txt

run:
	$(PY) pac-man.py $(CONFIG)

debug:
	$(PY) -m pdb pac-man.py $(CONFIG)

clean:
	find . -path ./$(VENV) -prune -o -type d -name __pycache__ -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache build dist

lint:
	$(VENV)/bin/flake8 .
	$(VENV)/bin/mypy . --warn-return-any --warn-unused-ignores \
		--ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(VENV)/bin/flake8 .
	$(VENV)/bin/mypy . --strict

test:
	$(VENV)/bin/pytest tests

package:
	$(VENV)/bin/pyinstaller --noconfirm pacman.spec
