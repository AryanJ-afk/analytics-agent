from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()
ADMIN_URL = os.getenv("ADMIN_DB_URL")
READONLY_URL = os.getenv("READONLY_DB_URL")
READONLY_PASSWORD = os.getenv("READONLY_PASSWORD")
READONLY_USER = os.getenv("READONLY_USER")


admin_engine = create_engine(ADMIN_URL, pool_pre_ping=True)
readonly_engine = create_engine(READONLY_URL, connect_args={"options": "-c statement_timeout=10000"})

def grants(conn):
    conn.execute(text(f"GRANT USAGE ON SCHEMA public TO {READONLY_USER};"))
    conn.execute(text(f"GRANT SELECT ON ALL TABLES IN SCHEMA public TO {READONLY_USER};"))
    conn.execute(text(f"ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO {READONLY_USER};"))

def bootstrap():
    with admin_engine.begin() as conn:
        conn.execute(text(f"""
                            DO $$ BEGIN
                            IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = '{READONLY_USER}') THEN
                                CREATE ROLE readonly LOGIN PASSWORD '{READONLY_PASSWORD}';
                            END IF;
                            END $$;
                        """))
        grants(conn)
        conn.execute(text(f"GRANT CONNECT ON DATABASE analytics TO {READONLY_USER};"))

def reset_schema():
    with admin_engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public;"))
        grants(conn)