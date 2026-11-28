import sqlite3
import json
from datetime import datetime

DATABASE = "student_scores.db"


def get_connection():
    conn = sqlite3.connect(DATABASE)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def create_table():
    """Create all tables needed for the AI Self-Learning System."""

    connection = get_connection()
    cursor = connection.cursor()

    # Main learning sessions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS learning_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT NOT NULL,
            topic TEXT NOT NULL,
            pre_quiz TEXT,
            post_quiz TEXT,
            study_plan TEXT,
            learning_content TEXT,
            reflection TEXT,
            created_at TEXT
        )
    """)

    # Student scores table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            student_name TEXT NOT NULL,
            topic TEXT NOT NULL,
            test_type TEXT NOT NULL,
            score INTEGER NOT NULL,
            total_marks INTEGER NOT NULL,
            created_at TEXT,
            FOREIGN KEY(session_id)
                REFERENCES learning_sessions(id),
            UNIQUE(session_id, test_type)
        )
    """)

    # Prompt comparison log — tracks basic vs engineered prompts
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prompt_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            prompt_type TEXT NOT NULL,
            prompt_text TEXT NOT NULL,
            response_text TEXT,
            created_at TEXT,
            FOREIGN KEY(session_id)
                REFERENCES learning_sessions(id)
        )
    """)

    connection.commit()
    connection.close()


# --------------------------------------------------
# Session CRUD
# --------------------------------------------------

def create_session(student_name, topic):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO learning_sessions
        (student_name, topic, created_at)
        VALUES (?, ?, ?)
    """, (
        student_name,
        topic,
        datetime.now().isoformat()
    ))

    session_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return session_id


def get_session(session_id):

    connection = get_connection()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM learning_sessions
        WHERE id = ?
    """, (session_id,))

    result = cursor.fetchone()

    connection.close()

    return dict(result) if result else None


# --------------------------------------------------
# Quiz storage
# --------------------------------------------------

def save_quiz(session_id, test_type, questions):

    if test_type not in ["pre", "post"]:
        raise ValueError("Invalid test type")

    column = "pre_quiz" if test_type == "pre" else "post_quiz"

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        f"UPDATE learning_sessions SET {column} = ? WHERE id = ?",
        (json.dumps(questions), session_id)
    )

    connection.commit()
    connection.close()


# --------------------------------------------------
# Study plan & learning content
# --------------------------------------------------

def save_study_plan(session_id, plan):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE learning_sessions
        SET study_plan = ?
        WHERE id = ?
    """, (plan, session_id))

    connection.commit()
    connection.close()


def save_learning_content(session_id, content):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE learning_sessions
        SET learning_content = ?
        WHERE id = ?
    """, (content, session_id))

    connection.commit()
    connection.close()


# --------------------------------------------------
# Reflection
# --------------------------------------------------

def save_reflection(session_id, reflection):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE learning_sessions
        SET reflection = ?
        WHERE id = ?
    """, (reflection, session_id))

    connection.commit()
    connection.close()


# --------------------------------------------------
# Scores
# --------------------------------------------------

def save_score(
    session_id,
    student_name,
    topic,
    test_type,
    score,
    total_marks
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO student_scores
        (
            session_id,
            student_name,
            topic,
            test_type,
            score,
            total_marks,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(session_id, test_type)
        DO UPDATE SET
            score = excluded.score,
            total_marks = excluded.total_marks,
            created_at = excluded.created_at
    """, (
        session_id,
        student_name,
        topic,
        test_type,
        score,
        total_marks,
        datetime.now().isoformat()
    ))

    connection.commit()
    connection.close()


def get_session_scores(session_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT test_type, score, total_marks
        FROM student_scores
        WHERE session_id = ?
    """, (session_id,))

    scores = cursor.fetchall()

    connection.close()

    return scores


def get_scores():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT student_name, topic, test_type,
               score, total_marks
        FROM student_scores
        ORDER BY id
    """)

    scores = cursor.fetchall()

    connection.close()

    return scores


def get_all_sessions():

    connection = get_connection()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT ls.id, ls.student_name, ls.topic, ls.created_at,
               pre_s.score as pre_score, pre_s.total_marks as pre_total,
               post_s.score as post_score, post_s.total_marks as post_total
        FROM learning_sessions ls
        LEFT JOIN student_scores pre_s
            ON ls.id = pre_s.session_id AND pre_s.test_type = 'pre'
        LEFT JOIN student_scores post_s
            ON ls.id = post_s.session_id AND post_s.test_type = 'post'
        ORDER BY ls.id DESC
    """)

    sessions = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return sessions


# --------------------------------------------------
# Prompt logs
# --------------------------------------------------

def save_prompt_log(session_id, prompt_type, prompt_text, response_text):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO prompt_logs
        (session_id, prompt_type, prompt_text, response_text, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (
        session_id,
        prompt_type,
        prompt_text,
        response_text,
        datetime.now().isoformat()
    ))

    connection.commit()
    connection.close()


def get_prompt_logs(session_id):

    connection = get_connection()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM prompt_logs
        WHERE session_id = ?
        ORDER BY id
    """, (session_id,))

    logs = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return logs
