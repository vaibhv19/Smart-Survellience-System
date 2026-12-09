.PHONY: install test check-links run-backend run-frontend demo reset-demo

install:
	python -m pip install -r requirements.txt
	python -m pip install -e . --no-deps

test:
	python -m pytest
	cd frontend && npm test

check-links:
	python scripts/check_links.py

run-backend:
	python -m uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000

run-frontend:
	cd frontend && npm run dev

demo:
	python scripts/run_demo.py

reset-demo:
	python scripts/reset_demo.py
