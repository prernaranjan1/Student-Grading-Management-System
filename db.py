import sqlite3

DB_NAME = "student_grading.db"


class DBError(Exception):
    pass


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row

    # Enable foreign keys
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def init_db():
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # ===================== STUDENTS =====================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                course TEXT NOT NULL,
                gender TEXT NOT NULL,
                email TEXT,
                contact TEXT
            )
        """)

        # ===================== COURSES =====================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                course_id TEXT PRIMARY KEY,
                course_name TEXT NOT NULL,
                course_type TEXT NOT NULL
            )
        """)

        # ===================== RESULTS =====================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT NOT NULL,
                subject TEXT NOT NULL,
                marks REAL NOT NULL,

                UNIQUE (roll_no, subject),

                FOREIGN KEY (roll_no)
                    REFERENCES students(roll_no)
                    ON DELETE CASCADE
            )
        """)

        # ===================== ATTENDANCE =====================
        # Create the new attendance table schema if it's missing. If an
        # existing (old) attendance table uses `student_id`/`date`, we'll
        # migrate its rows into the new schema afterwards.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no TEXT NOT NULL,
                att_date TEXT NOT NULL,
                status TEXT NOT NULL,

                UNIQUE(roll_no, att_date),

                FOREIGN KEY (roll_no)
                    REFERENCES students(roll_no)
                    ON DELETE CASCADE
            )
        """)

        # Detect old attendance schema and migrate if necessary. Old schema
        # used columns like `student_id`, `course_id`, and `date`.
        cursor.execute("PRAGMA table_info(attendance)")
        existing_cols = [r[1] for r in cursor.fetchall()]

        if "roll_no" not in existing_cols and "student_id" in existing_cols:
            # We have the old schema. Create a temporary new table and copy
            # rows across, mapping student_id -> roll_no using students table.
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS attendance_new (
                    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    roll_no TEXT NOT NULL,
                    att_date TEXT NOT NULL,
                    status TEXT NOT NULL,
                    UNIQUE(roll_no, att_date),
                    FOREIGN KEY (roll_no) REFERENCES students(roll_no) ON DELETE CASCADE
                )
            """)

            # Determine which column held the date in the old schema
            date_col = None
            if "att_date" in existing_cols:
                date_col = "att_date"
            elif "date" in existing_cols:
                date_col = "date"

            # Copy rows from old attendance to attendance_new
            if date_col is not None:
                cursor.execute(f"SELECT * FROM attendance")
                old_rows = cursor.fetchall()
                for old in old_rows:
                    # old is a sqlite3.Row (seq) so use column indexes by name
                    student_id = old[existing_cols.index("student_id")] if "student_id" in existing_cols else None
                    att_date = old[existing_cols.index(date_col)]
                    status = old[existing_cols.index("status")] if "status" in existing_cols else None

                    if student_id is None:
                        continue

                    cursor.execute("SELECT roll_no FROM students WHERE student_id = ?", (student_id,))
                    r = cursor.fetchone()
                    if not r:
                        continue
                    roll_no = r[0]

                    # Insert into new table; ignore duplicates
                    cursor.execute(
                        "INSERT OR IGNORE INTO attendance_new (roll_no, att_date, status) VALUES (?, ?, ?)",
                        (roll_no, att_date, status),
                    )

            # Replace old table with migrated table
            cursor.execute("DROP TABLE attendance")
            cursor.execute("ALTER TABLE attendance_new RENAME TO attendance")

        conn.commit()
        conn.close()

    except sqlite3.Error as e:
        raise DBError(f"Database initialization failed: {e}")


def run_query(query, params=(), fetch=False, fetchone=False):

    try:
        # Convert MySQL-style %s to SQLite ?
        query = query.replace("%s", "?")

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(query, params)

        # Return one row
        if fetchone:
            row = cursor.fetchone()
            conn.close()

            if row:
                return dict(row)

            return None

        # Return all rows
        if fetch:
            rows = cursor.fetchall()
            conn.close()

            return [dict(row) for row in rows]

        # INSERT / UPDATE / DELETE
        rowcount = cursor.rowcount

        conn.commit()
        conn.close()

        return None, rowcount

    except sqlite3.Error as e:
        raise DBError(f"Database error: {e}")