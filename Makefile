.PHONY: install test check-links run-backend run-frontend

install:
	python -m pip install -r requirements.txt
	python -m pip install -e . --no-deps

test:
	python -m pytest

check-links:
	python scripts/check_links.py

run-backend:
	python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

run-frontend:
	cd frontend && npm run dev
