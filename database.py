"""
Database module for AI Mock Interview Agent.
Handles all SQLite operations using a clean, modular design.
"""

import sqlite3
import bcrypt
import json
from datetime import datetime
from typing import Optional
import os

# Support both local .env and Streamlit Cloud secrets
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    import streamlit as st
    def _get_secret(key, default=""):
        try:
            return st.secrets.get(key, os.getenv(key, default))
        except Exception:
            return os.getenv(key, default)
except ImportError:
    def _get_secret(key, default=""):
        return os.getenv(key, default)

DATABASE_PATH = _get_secret("DATABASE_PATH", "company.db")


def get_connection():
    """Return a SQLite connection with row_factory enabled."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Initialize all database tables."""
    conn = get_connection()
    cur = conn.cursor()

    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            email       TEXT    UNIQUE NOT NULL,
            password    TEXT    NOT NULL,
            avatar      TEXT    DEFAULT '',
            skills      TEXT    DEFAULT '[]',
            experience  TEXT    DEFAULT '0',
            target_role TEXT    DEFAULT '',
            resume_path TEXT    DEFAULT '',
            created_at  TEXT    DEFAULT (datetime('now')),
            last_login  TEXT    DEFAULT (datetime('now'))
        )
    """)

    # Interviews table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS interviews (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            interview_type  TEXT    NOT NULL,
            difficulty      TEXT    NOT NULL,
            num_questions   INTEGER NOT NULL,
            time_limit      INTEGER NOT NULL,
            status          TEXT    DEFAULT 'pending',
            started_at      TEXT    DEFAULT (datetime('now')),
            completed_at    TEXT    DEFAULT '',
            total_score     REAL    DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Questions table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            interview_id    INTEGER NOT NULL,
            question_text   TEXT    NOT NULL,
            question_type   TEXT    NOT NULL,
            difficulty      TEXT    NOT NULL,
            order_num       INTEGER NOT NULL,
            FOREIGN KEY (interview_id) REFERENCES interviews(id)
        )
    """)

    # Answers table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS answers (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id     INTEGER NOT NULL,
            interview_id    INTEGER NOT NULL,
            user_id         INTEGER NOT NULL,
            answer_text     TEXT    NOT NULL,
            time_taken      INTEGER DEFAULT 0,
            submitted_at    TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (question_id)  REFERENCES questions(id),
            FOREIGN KEY (interview_id) REFERENCES interviews(id),
            FOREIGN KEY (user_id)      REFERENCES users(id)
        )
    """)

    # Scores table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS scores (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            interview_id        INTEGER NOT NULL,
            question_id         INTEGER NOT NULL,
            user_id             INTEGER NOT NULL,
            overall_score       REAL    DEFAULT 0,
            technical_score     REAL    DEFAULT 0,
            communication_score REAL    DEFAULT 0,
            confidence_score    REAL    DEFAULT 0,
            grammar_score       REAL    DEFAULT 0,
            accuracy_score      REAL    DEFAULT 0,
            feedback            TEXT    DEFAULT '',
            suggestions         TEXT    DEFAULT '[]',
            FOREIGN KEY (interview_id) REFERENCES interviews(id),
            FOREIGN KEY (question_id)  REFERENCES questions(id),
            FOREIGN KEY (user_id)      REFERENCES users(id)
        )
    """)

    # Reports table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reports (
            id                  INTEGER PRIMARY KEY AUTOINCREMENT,
            interview_id        INTEGER NOT NULL,
            user_id             INTEGER NOT NULL,
            overall_score       REAL    DEFAULT 0,
            technical_score     REAL    DEFAULT 0,
            hr_score            REAL    DEFAULT 0,
            communication_score REAL    DEFAULT 0,
            problem_solving     REAL    DEFAULT 0,
            confidence          REAL    DEFAULT 0,
            strengths           TEXT    DEFAULT '[]',
            weaknesses          TEXT    DEFAULT '[]',
            improvement_plan    TEXT    DEFAULT '',
            summary             TEXT    DEFAULT '',
            pdf_path            TEXT    DEFAULT '',
            created_at          TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (interview_id) REFERENCES interviews(id),
            FOREIGN KEY (user_id)      REFERENCES users(id)
        )
    """)

    # History table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            interview_id    INTEGER NOT NULL,
            action          TEXT    NOT NULL,
            details         TEXT    DEFAULT '',
            timestamp       TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (user_id)      REFERENCES users(id),
            FOREIGN KEY (interview_id) REFERENCES interviews(id)
        )
    """)

    # Achievements table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS achievements (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            title       TEXT    NOT NULL,
            description TEXT    NOT NULL,
            icon        TEXT    DEFAULT '🏆',
            earned_at   TEXT    DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()


# ── User operations ────────────────────────────────────────────────────────────

def create_user(name: str, email: str, password: str) -> bool:
    """Register a new user. Returns True on success."""
    try:
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        conn = get_connection()
        conn.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, hashed)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def authenticate_user(email: str, password: str) -> Optional[dict]:
    """Authenticate a user. Returns user dict or None."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    if row and bcrypt.checkpw(password.encode(), row["password"].encode()):
        conn = get_connection()
        conn.execute("UPDATE users SET last_login = ? WHERE id = ?",
                     (datetime.now().isoformat(), row["id"]))
        conn.commit()
        conn.close()
        return dict(row)
    return None


def get_user(user_id: int) -> Optional[dict]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def update_user_profile(user_id: int, **kwargs) -> bool:
    if not kwargs:
        return False
    fields = ", ".join(f"{k} = ?" for k in kwargs)
    values = list(kwargs.values()) + [user_id]
    conn = get_connection()
    conn.execute(f"UPDATE users SET {fields} WHERE id = ?", values)
    conn.commit()
    conn.close()
    return True


# ── Interview operations ───────────────────────────────────────────────────────

def create_interview(user_id: int, interview_type: str, difficulty: str,
                     num_questions: int, time_limit: int) -> int:
    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO interviews
           (user_id, interview_type, difficulty, num_questions, time_limit)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, interview_type, difficulty, num_questions, time_limit)
    )
    interview_id = cur.lastrowid
    conn.commit()
    conn.close()
    return interview_id


def update_interview_status(interview_id: int, status: str, total_score: float = 0):
    conn = get_connection()
    completed_at = datetime.now().isoformat() if status == "completed" else ""
    conn.execute(
        "UPDATE interviews SET status=?, total_score=?, completed_at=? WHERE id=?",
        (status, total_score, completed_at, interview_id)
    )
    conn.commit()
    conn.close()


def get_user_interviews(user_id: int) -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM interviews WHERE user_id=? ORDER BY started_at DESC",
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_interview(interview_id: int) -> Optional[dict]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM interviews WHERE id=?", (interview_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ── Question operations ────────────────────────────────────────────────────────

def save_question(interview_id: int, question_text: str, question_type: str,
                  difficulty: str, order_num: int) -> int:
    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO questions
           (interview_id, question_text, question_type, difficulty, order_num)
           VALUES (?, ?, ?, ?, ?)""",
        (interview_id, question_text, question_type, difficulty, order_num)
    )
    qid = cur.lastrowid
    conn.commit()
    conn.close()
    return qid


def get_interview_questions(interview_id: int) -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM questions WHERE interview_id=? ORDER BY order_num",
        (interview_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Answer operations ──────────────────────────────────────────────────────────

def save_answer(question_id: int, interview_id: int, user_id: int,
                answer_text: str, time_taken: int = 0) -> int:
    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO answers
           (question_id, interview_id, user_id, answer_text, time_taken)
           VALUES (?, ?, ?, ?, ?)""",
        (question_id, interview_id, user_id, answer_text, time_taken)
    )
    aid = cur.lastrowid
    conn.commit()
    conn.close()
    return aid


# ── Score operations ───────────────────────────────────────────────────────────

def save_score(interview_id: int, question_id: int, user_id: int,
               scores: dict, feedback: str, suggestions: list) -> int:
    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO scores
           (interview_id, question_id, user_id,
            overall_score, technical_score, communication_score,
            confidence_score, grammar_score, accuracy_score,
            feedback, suggestions)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (interview_id, question_id, user_id,
         scores.get("overall", 0), scores.get("technical", 0),
         scores.get("communication", 0), scores.get("confidence", 0),
         scores.get("grammar", 0), scores.get("accuracy", 0),
         feedback, json.dumps(suggestions))
    )
    sid = cur.lastrowid
    conn.commit()
    conn.close()
    return sid


def get_interview_scores(interview_id: int) -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM scores WHERE interview_id=?", (interview_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_user_scores(user_id: int) -> list:
    conn = get_connection()
    rows = conn.execute(
        """SELECT s.*, i.interview_type, i.difficulty, i.started_at
           FROM scores s
           JOIN interviews i ON s.interview_id = i.id
           WHERE s.user_id=?
           ORDER BY i.started_at DESC""",
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Report operations ──────────────────────────────────────────────────────────

def save_report(interview_id: int, user_id: int, data: dict) -> int:
    conn = get_connection()
    cur = conn.execute(
        """INSERT INTO reports
           (interview_id, user_id, overall_score, technical_score, hr_score,
            communication_score, problem_solving, confidence,
            strengths, weaknesses, improvement_plan, summary, pdf_path)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (interview_id, user_id,
         data.get("overall_score", 0), data.get("technical_score", 0),
         data.get("hr_score", 0), data.get("communication_score", 0),
         data.get("problem_solving", 0), data.get("confidence", 0),
         json.dumps(data.get("strengths", [])),
         json.dumps(data.get("weaknesses", [])),
         data.get("improvement_plan", ""),
         data.get("summary", ""),
         data.get("pdf_path", ""))
    )
    rid = cur.lastrowid
    conn.commit()
    conn.close()
    return rid


def get_user_reports(user_id: int) -> list:
    conn = get_connection()
    rows = conn.execute(
        """SELECT r.*, i.interview_type, i.difficulty
           FROM reports r
           JOIN interviews i ON r.interview_id = i.id
           WHERE r.user_id=?
           ORDER BY r.created_at DESC""",
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_report_by_interview(interview_id: int) -> Optional[dict]:
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM reports WHERE interview_id=?", (interview_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


# ── Achievement operations ─────────────────────────────────────────────────────

def add_achievement(user_id: int, title: str, description: str, icon: str = "🏆"):
    conn = get_connection()
    # Avoid duplicate achievements
    exists = conn.execute(
        "SELECT id FROM achievements WHERE user_id=? AND title=?",
        (user_id, title)
    ).fetchone()
    if not exists:
        conn.execute(
            "INSERT INTO achievements (user_id, title, description, icon) VALUES (?, ?, ?, ?)",
            (user_id, title, description, icon)
        )
        conn.commit()
    conn.close()


def get_user_achievements(user_id: int) -> list:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM achievements WHERE user_id=? ORDER BY earned_at DESC",
        (user_id,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Dashboard stats ────────────────────────────────────────────────────────────

def get_user_stats(user_id: int) -> dict:
    conn = get_connection()

    total = conn.execute(
        "SELECT COUNT(*) as c FROM interviews WHERE user_id=? AND status='completed'",
        (user_id,)
    ).fetchone()["c"]

    avg_scores = conn.execute(
        """SELECT AVG(overall_score) as overall,
                  AVG(technical_score) as technical,
                  AVG(communication_score) as communication,
                  AVG(confidence_score) as confidence
           FROM scores WHERE user_id=?""",
        (user_id,)
    ).fetchone()

    today = datetime.now().strftime("%Y-%m-%d")
    today_count = conn.execute(
        "SELECT COUNT(*) as c FROM interviews WHERE user_id=? AND started_at LIKE ?",
        (user_id, f"{today}%")
    ).fetchone()["c"]

    conn.close()

    return {
        "total_interviews": total,
        "overall_score": round(avg_scores["overall"] or 0, 1),
        "technical_score": round(avg_scores["technical"] or 0, 1),
        "communication_score": round(avg_scores["communication"] or 0, 1),
        "confidence_score": round(avg_scores["confidence"] or 0, 1),
        "today_interviews": today_count,
    }
