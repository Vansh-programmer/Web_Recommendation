import mysql.connector

from pc_app.config import get_settings


def get_db_connection():
    settings = get_settings()
    return mysql.connector.connect(
        host=settings["DB_HOST"],
        port=settings["DB_PORT"],
        user=settings["DB_USER"],
        password=settings["DB_PASSWORD"],
        database=settings["DB_NAME"],
    )


def run_query(query, params=None, fetch="all", commit=False):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        cursor.execute(query, params or ())
        if commit:
            connection.commit()
        if fetch == "one":
            return cursor.fetchone()
        if fetch == "all":
            return cursor.fetchall()
        return None
    finally:
        cursor.close()
        connection.close()
