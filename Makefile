.PHONY: setup dev seed test reset

setup:
	pip install -e .[dev]

dev:
	uvicorn app.main:app --reload --port 8000

seed:
	python scripts/seed.py

test:
	pytest -v

reset:
	rm -f settlerail.db
	python scripts/seed.py
