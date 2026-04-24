Run migrations with Flask-Migrate:

1. `set FLASK_APP=run.py` (Windows PowerShell: `$env:FLASK_APP='run.py'`)
2. `flask db init` (only first time; already prepared here)
3. `flask db migrate -m "initial schema"`
4. `flask db upgrade`

If you prefer manual bootstrap, use `scripts/init_db.sql`.

