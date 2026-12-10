import os
from contextlib import contextmanager
import psycopg2
from psycopg2.extras import RealDictCursor


def get_dsn() -> str:
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    name = os.getenv("DB_NAME", "wiremit")
    user = os.getenv("DB_USER", "wiremit_user")
    password = os.getenv("DB_PASSWORD", "wiremit_pass")
    return f"host={host} port={port} dbname={name} user={user} password={password}"


@contextmanager
def get_connection():
    conn = psycopg2.connect(get_dsn(), cursor_factory=RealDictCursor)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()