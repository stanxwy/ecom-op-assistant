setlocal
set "ROOT=%~dp0"

REM ecom-op-assistant app
start "E-Com Operation Assistant App" /d "%ROOT%api" cmd /k "call run_app.bat"

REM ecom-op-assistant celery worker
start "E-Com Operation Assistant Worker" /d "%ROOT%api" cmd /k "call run_celery_worker.bat"

REM ecom-op-assistant celery beat
start "E-Com Operation Assistant Beat" /d "%ROOT%api" cmd /k "call run_celery_beat.bat"

REM ecom-op-assistant scheduler
start "E-Com Operation Assistant Scheduler" /d "%ROOT%api" cmd /k "call run_scheduler.bat"

REM ecom-op-assistant frontend
start "E-Com Operation Assistant Frontend" /d "%ROOT%web" cmd /k "call run.bat"