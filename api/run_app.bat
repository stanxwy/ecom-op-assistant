call uv sync --extra dev
call uv run alembic current
call uv run alembic upgrade head --sql
call uv run alembic upgrade head
call uv run uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload