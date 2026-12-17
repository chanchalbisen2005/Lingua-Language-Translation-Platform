
import sqlite3
from pathlib import Path
from datetime import datetime


# --------------------------------------------------
# 1. DATABASE CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "translation_history.db"


# --------------------------------------------------
# 2. DATABASE CONNECTION
# --------------------------------------------------

def get_connection():

    connection = sqlite3.connect(DB_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# --------------------------------------------------
# 3. INITIALIZE DATABASE
# --------------------------------------------------

def initialize_database():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS translations (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                original_text TEXT NOT NULL,

                translated_text TEXT NOT NULL,

                source_language TEXT NOT NULL,

                target_language TEXT NOT NULL,

                created_at TEXT NOT NULL

            )
        """)

        connection.commit()

        print("Database initialized successfully!")

    except sqlite3.Error as error:

        connection.rollback()

        print(f"Database initialization error: {error}")

        raise

    finally:

        connection.close()


# --------------------------------------------------
# 4. SAVE TRANSLATION
# --------------------------------------------------

def add_translation(
    original_text,
    translated_text,
    source_language,
    target_language
):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        created_at = datetime.now().strftime(
            "%d-%m-%Y %I:%M:%S %p"
        )

        cursor.execute("""
            INSERT INTO translations (
                original_text,
                translated_text,
                source_language,
                target_language,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            original_text,
            translated_text,
            source_language,
            target_language,
            created_at
        ))

        connection.commit()

        saved_id = cursor.lastrowid

        print(f"Translation saved successfully! ID: {saved_id}")

        return saved_id

    except sqlite3.Error as error:

        connection.rollback()

        print(f"Error saving translation: {error}")

        raise

    finally:

        connection.close()


# --------------------------------------------------
# 5. GET ALL TRANSLATIONS
# --------------------------------------------------

def get_all_translations():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM translations
            ORDER BY id DESC
        """)

        records = cursor.fetchall()

        return [dict(record) for record in records]

    except sqlite3.Error as error:

        print(f"Error retrieving translations: {error}")

        raise

    finally:

        connection.close()


# --------------------------------------------------
# 6. GET TOTAL TRANSLATION COUNT
# --------------------------------------------------

def get_translation_count():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT COUNT(*)
            FROM translations
        """)

        count = cursor.fetchone()[0]

        return count

    finally:

        connection.close()


# --------------------------------------------------
# 7. DELETE INDIVIDUAL TRANSLATION
# --------------------------------------------------

def delete_translation(translation_id):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM translations
            WHERE id = ?
        """, (translation_id,))

        connection.commit()

        return cursor.rowcount > 0

    except sqlite3.Error as error:

        connection.rollback()

        print(f"Error deleting translation: {error}")

        raise

    finally:

        connection.close()


# --------------------------------------------------
# 8. CLEAR ALL TRANSLATIONS
# --------------------------------------------------

def clear_all_translations():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM translations
        """)

        connection.commit()

        print("All translation history cleared successfully!")

    except sqlite3.Error as error:

        connection.rollback()

        print(f"Error clearing history: {error}")

        raise

    finally:

        connection.close()


# --------------------------------------------------
# 9. TEST DATABASE
# --------------------------------------------------

if __name__ == "__main__":

    initialize_database()

    print("\nCurrent Translation History:")

    records = get_all_translations()

    if records:

        for record in records:

            print(record)

    else:

        print("No translation records found.")