
import sqlite3

from pathlib import Path
from contextlib import contextmanager
from backend.settings import DB_PATH


SCHEMA_SQL = """CREATE TABLE IF NOT EXISTS tickets (
            ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            issue_description TEXT NOT NULL,
            product TEXT,
            channel TEXT,
            region TEXT,
            language TEXT,
            subscription_type TEXT,
            customer_tenure_months INTEGER,
            previous_tickets INTEGER,
            predicted_category TEXT,
            confidence_score REAL,
            ai_response TEXT,
            retrieval_status TEXT,
            safety_override INTEGER DEFAULT 0,
            safety_flag INTEGER DEFAULT 0,
            approval_status TEXT NOT NULL
                DEFAULT 'PENDING_APPROVAL',
            approved_response TEXT,
            reviewed_at TEXT
        , classification_status TEXT, alternative_categories TEXT, classification_model TEXT, reviewed_category TEXT)"""


@contextmanager
def get_connection(db_path=None):

    path = Path(db_path) if db_path is not None else DB_PATH

    path.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(path), timeout=30)

    conn.row_factory = sqlite3.Row

    try:
        conn.execute("PRAGMA foreign_keys = ON")
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def initialize_database(db_path=None):

    with get_connection(db_path) as conn:
        conn.execute(SCHEMA_SQL)


def database_health(db_path=None):

    with get_connection(db_path) as conn:

        integrity = conn.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        total_tickets = conn.execute(
            "SELECT COUNT(*) FROM tickets"
        ).fetchone()[0]

        columns = conn.execute(
            "PRAGMA table_info(tickets)"
        ).fetchall()

    return {
        "integrity": integrity,
        "total_tickets": total_tickets,
        "total_columns": len(columns)
    }
