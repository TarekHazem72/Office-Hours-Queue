import sqlite3
from pathlib import Path

# Store the database in the project directory.
DATABASE_PATH = Path(__file__).parent / "office_hours.db"

# Time columns added after the first version of the schema.
# initialize_database() adds them to an existing database in place.
QUEUE_ENTRY_TIME_COLUMNS = (
    ("called_at", "DATETIME"),
    ("done_at", "DATETIME"),
)


def get_connection():
    """
    Create and return a connection to the SQLite database.
    All other project files should use this function.
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    # Enable foreign key constraints.
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def has_column(conn, table, column):
    """Return True when the table already has the given column."""
    rows = conn.execute("PRAGMA table_info({0})".format(table)).fetchall()
    return any(row["name"] == column for row in rows)


def initialize_database():
    """
    Create the required database tables if they do not exist.
    This function should run once when the application starts.
    """

    conn = get_connection()
    cursor = conn.cursor()

    # Office-hours sessions.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            instructor_name TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open'
                CHECK (status IN ('Open', 'Closed')),
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            closed_at DATETIME
        )
    """)

    # Students registered in each session.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS queue_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            student_name TEXT NOT NULL,
            topic TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Waiting'
                CHECK (status IN ('Waiting', 'Called', 'Done', 'Left')),
            joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            called_at DATETIME,
            done_at DATETIME,

            FOREIGN KEY (session_id)
                REFERENCES sessions(id)
                ON DELETE CASCADE
        )
    """)

    # Upgrade a database created by an older version of this file.
    for column, column_type in QUEUE_ENTRY_TIME_COLUMNS:
        if not has_column(conn, "queue_entries", column):
            cursor.execute(
                "ALTER TABLE queue_entries ADD COLUMN {0} {1}".format(
                    column, column_type
                )
            )

    # Prevent duplicate active entries for the same student
    # in the same session.
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        unique_active_student_entry
        ON queue_entries(session_id, student_name)
        WHERE status IN ('Waiting', 'Called')
    """)

    conn.commit()
    conn.close()

    print("Database initialized successfully.")


if __name__ == "__main__":
    initialize_database()
