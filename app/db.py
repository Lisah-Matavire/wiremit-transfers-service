import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()  # reads .env locally; in Docker the variables are already set


def get_conn():
    return psycopg.connect(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        row_factory=dict_row,   # rows come back as dicts
    )


def get_db():
    """One connection per request. Commits on success, rolls back on error."""
    with get_conn() as conn:
        yield conn
