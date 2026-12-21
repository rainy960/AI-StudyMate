from datetime import datetime
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "studymate_progress.db"


def _get_conn() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create SQLite tables for quiz attempts and topic-level mistake tracking."""
    with _get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                percentage REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS topic_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                attempt_id INTEGER NOT NULL,
                topic TEXT NOT NULL,
                is_correct INTEGER NOT NULL,
                question TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(id)
            )
            """
        )
        conn.commit()


def save_quiz_attempt(filename: str, results: list[dict]) -> int:
    """
    Save a completed quiz attempt and its per-question topic results.
    Each item in results: {'topic': str, 'is_correct': bool, 'question': str}.
    """
    init_db()
    total = len(results)
    score = sum(1 for r in results if r["is_correct"])
    percentage = round((score / total) * 100.0, 1) if total > 0 else 0.0

    now_local = datetime.now().strftime("%Y-%m-%d %I:%M %p")

    with _get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO quiz_attempts (filename, score, total, percentage, created_at) VALUES (?, ?, ?, ?, ?)",
            (filename, score, total, percentage, now_local),
        )
        attempt_id = int(cur.lastrowid)
        conn.executemany(
            "INSERT INTO topic_results (attempt_id, topic, is_correct, question, created_at) VALUES (?, ?, ?, ?, ?)",
            [
                (attempt_id, r["topic"], 1 if r["is_correct"] else 0, r["question"], now_local)
                for r in results
            ],
        )
        conn.commit()
    return attempt_id


def get_progress_summary() -> dict:
    """Return aggregate quiz stats, weak topics, and recent quiz attempts."""
    init_db()
    with _get_conn() as conn:
        stats_row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_quizzes,
                COALESCE(ROUND(AVG(percentage), 1), 0.0) AS avg_score,
                COALESCE(MAX(percentage), 0.0) AS best_score
            FROM quiz_attempts
            """
        ).fetchone()

        weak_rows = conn.execute(
            """
            SELECT
                topic,
                COUNT(*) AS attempts,
                SUM(CASE WHEN is_correct = 0 THEN 1 ELSE 0 END) AS mistakes,
                ROUND(AVG(is_correct) * 100.0, 1) AS accuracy
            FROM topic_results
            GROUP BY topic
            HAVING mistakes > 0
            ORDER BY accuracy ASC, mistakes DESC
            LIMIT 8
            """
        ).fetchall()

        recent_rows = conn.execute(
            """
            SELECT filename, score, total, percentage, created_at
            FROM quiz_attempts
            ORDER BY id DESC
            LIMIT 10
            """
        ).fetchall()

    return {
        "total_quizzes": int(stats_row["total_quizzes"]),
        "avg_score": float(stats_row["avg_score"]),
        "best_score": float(stats_row["best_score"]),
        "weak_topics": [dict(r) for r in weak_rows],
        "recent_attempts": [dict(r) for r in recent_rows],
    }
