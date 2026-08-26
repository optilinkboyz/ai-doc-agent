run:
	cd backend && venv/bin/uvicorn app.main:app --reload

test:
	cd backend && venv/bin/pytest -v

migrate:
	cd backend && venv/bin/alembic upgrade head

stop:
	pkill -f "uvicorn app.main:app" || true

restart: stop
	cd backend && venv/bin/uvicorn app.main:app --reload
