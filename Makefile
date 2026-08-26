run:
	uvicorn backend.app.main:app --reload

test:
	pytest -v

stop:
	pkill -f "uvicorn backend.app.main:app"

restart:
	pkill -f "uvicorn backend.app.main:app" || true
	uvicorn backend.app.main:app --reload
