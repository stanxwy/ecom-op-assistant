$env:BOOTSTRAP_EMAIL = "owner@example.com"
$env:BOOTSTRAP_PASSWORD = "Atguigu123!"
$env:BOOTSTRAP_DISPLAY_NAME = "课程管理员"
uv run python scripts/bootstrap_user.py
Remove-Item Env:BOOTSTRAP_PASSWORD