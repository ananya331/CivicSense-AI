"""One-time setup in a dedicated, freshly migrated local PostgreSQL cluster."""

import os

from psycopg import sql

from backend.database import configured_engine


def main():
    password = os.environ["CIVICSENSE_RUNTIME_PASSWORD"]
    if len(password) < 24:
        raise SystemExit("Choose at least 24 characters for the API database login")
    with configured_engine().begin() as connection:
        cursor = connection.connection.driver_connection.cursor()
        if cursor.execute(
            "SELECT 1 FROM pg_roles WHERE rolname='civic_api'"
        ).fetchone():
            raise SystemExit("Role already exists. No changes made.")
        cursor.execute(
            sql.SQL("CREATE ROLE civic_api LOGIN PASSWORD {}").format(
                sql.Literal(password)
            )
        )
        cursor.execute("""
        GRANT USAGE ON SCHEMA public TO civic_api;
        GRANT SELECT ON challenges, accounts, complaints, sessions, status_history, photos, audit_events TO civic_api;
        GRANT INSERT(id, name, email, password_hash), UPDATE(name, password_hash) ON accounts TO civic_api;
        GRANT UPDATE(last_factor) ON accounts TO civic_api;
        GRANT UPDATE(activity) ON sessions TO civic_api;
        GRANT SELECT,INSERT,DELETE ON review_links TO civic_api;
        GRANT INSERT, DELETE ON challenges, sessions TO civic_api;
        GRANT INSERT, UPDATE(status) ON complaints TO civic_api;
        GRANT SELECT, INSERT ON observations TO civic_api;
        GRANT INSERT ON photos, status_history, audit_events TO civic_api;
        GRANT USAGE ON SEQUENCE audit_events_id_seq, status_history_id_seq TO civic_api;
        """)
    print("Created restricted database login civic_api")


if __name__ == "__main__":
    main()
