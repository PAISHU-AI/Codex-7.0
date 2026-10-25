from __future__ import annotations

import argparse
import os
from pathlib import Path

import psycopg

from .config import get_settings, load_service_environment


MIGRATIONS = Path(
    os.environ.get(
        "<UserName>_KB_MIGRATIONS_DIR",
        str(Path(__file__).resolve().parents[2] / "migrations"),
    )
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply <UserName> vector knowledge service migrations.")
    parser.add_argument("--env-file", type=Path, help="Path to the service .env file.")
    args = parser.parse_args()
    load_service_environment(args.env_file)
    settings = get_settings()
    migrations = sorted(MIGRATIONS.glob("*.sql"))
    if not migrations:
        raise SystemExit("No SQL migrations found.")
    with psycopg.connect(settings.database_url, autocommit=False) as conn:
        installed_extensions = {
            row[0]
            for row in conn.execute(
                "SELECT extname FROM pg_extension WHERE extname IN ('vector', 'pg_trgm')"
            )
        }
        missing_extensions = {"vector", "pg_trgm"} - installed_extensions
        if missing_extensions:
            names = ", ".join(sorted(missing_extensions))
            raise SystemExit(
                f"Missing database extension(s): {names}. "
                "Run the approved installer as the local PostgreSQL administrator."
            )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW())"
        )
        applied = {row[0] for row in conn.execute("SELECT version FROM schema_migrations")}
        for path in migrations:
            if path.name in applied:
                continue
            with conn.transaction():
                conn.execute(path.read_text(encoding="utf-8"))
                conn.execute("INSERT INTO schema_migrations (version) VALUES (%s)", (path.name,))
            print(f"applied {path.name}")
    print("migration status: ok")


if __name__ == "__main__":
    main()
