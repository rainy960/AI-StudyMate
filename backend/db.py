from datetime import datetime
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent.parent / "studymate.db"


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create studymate.db with attempts and weak_topics tables."""
    with _get_conn() as conn:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pdf_name TEXT NOT NULL,
                doc_id TEXT DEFAULT '',
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        cols = {
            row["name"]
            for row in conn.execute("PRAGMA table_info(attempts)").fetchall()
        }
        if "doc_id" not in cols:
            conn.execute("ALTER TABLE attempts ADD COLUMN doc_id TEXT DEFAULT ''")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_attempts_doc_id ON attempts(doc_id)")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS weak_topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                attempt_id INTEGER NOT NULL,
                topic TEXT NOT NULL,
                FOREIGN KEY (attempt_id) REFERENCES attempts(id)
            )
            """
        )
        conn.commit()


def save_quiz_attempt(pdf_name: str, results: list[dict], doc_id: str = "") -> int:
    """
    Save quiz attempt and wrongly answered question topics using parameterised queries.
    Each item in results: {'topic': str, 'is_correct': bool, ...}.
    """
    init_db()
    total = len(results)
    score = sum(1 for r in results if r["is_correct"])
    now_local = datetime.now().strftime("%Y-%m-%d %I:%M %p")
    wrong_topics = [
        (r.get("topic") or "General").strip() or "General"
        for r in results
        if not r["is_correct"]
    ]

    with _get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO attempts (pdf_name, doc_id, score, total, created_at) VALUES (?, ?, ?, ?, ?)",
            (pdf_name, doc_id or "", score, total, now_local),
        )
        attempt_id = int(cur.lastrowid)
        if wrong_topics:
            conn.executemany(
                "INSERT INTO weak_topics (attempt_id, topic) VALUES (?, ?)",
                [(attempt_id, topic) for topic in wrong_topics],
            )
        conn.commit()
    return attempt_id


def get_progress_summary(doc_id: str | None = None, pdf_name: str | None = None) -> dict:
    """
    Return total attempts, average score, best score, weak topics, and recent attempts.
    When doc_id (and/or pdf_name) is provided, filters strictly to that document,
    matching legacy rows (empty doc_id) by pdf_name without deleting existing data.
    """
    init_db()
    where_sql = ""
    params: tuple = ()
    if doc_id and pdf_name:
        where_sql = "WHERE (doc_id = ? OR ((doc_id IS NULL OR doc_id = '') AND pdf_name = ?))"
        params = (doc_id, pdf_name)
    elif doc_id:
        where_sql = "WHERE doc_id = ?"
        params = (doc_id,)
    elif pdf_name:
        where_sql = "WHERE pdf_name = ?"
        params = (pdf_name,)

    weak_where_sql = where_sql.replace("doc_id", "a.doc_id").replace("pdf_name", "a.pdf_name")

    with _get_conn() as conn:
        stats_row = conn.execute(
            f"""
            SELECT
                COUNT(*) AS total_quizzes,
                COALESCE(ROUND(AVG(CASE WHEN total > 0 THEN score * 100.0 / total ELSE 0 END), 1), 0.0) AS avg_score,
                COALESCE(ROUND(MAX(CASE WHEN total > 0 THEN score * 100.0 / total ELSE 0 END), 1), 0.0) AS best_score
            FROM attempts
            {where_sql}
            """,
            params,
        ).fetchone()

        weak_rows = conn.execute(
            f"""
            SELECT
                wt.topic AS topic,
                COUNT(*) AS frequency
            FROM weak_topics wt
            JOIN attempts a ON wt.attempt_id = a.id
            {weak_where_sql}
            GROUP BY wt.topic
            ORDER BY frequency DESC, wt.topic ASC
            LIMIT 8
            """,
            params,
        ).fetchall()

        recent_rows = conn.execute(
            f"""
            SELECT
                id,
                pdf_name AS filename,
                score,
                total,
                ROUND(CASE WHEN total > 0 THEN score * 100.0 / total ELSE 0 END, 1) AS percentage,
                created_at
            FROM attempts
            {where_sql}
            ORDER BY id DESC
            LIMIT 10
            """,
            params,
        ).fetchall()

    return {
        "total_quizzes": int(stats_row["total_quizzes"]),
        "avg_score": float(stats_row["avg_score"]),
        "best_score": float(stats_row["best_score"]),
        "weak_topics": [dict(r) for r in weak_rows],
        "recent_attempts": [dict(r) for r in recent_rows],
    }


__all__ = ["DB_PATH", "init_db", "save_quiz_attempt", "get_progress_summary"]
