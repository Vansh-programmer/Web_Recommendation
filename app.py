from mysql.connector import Error

from pc_app import create_app
from pc_app.db import get_db_connection


app = create_app()


if __name__ == "__main__":
    try:
        connection = get_db_connection()
        connection.close()
        print("Connected to MySQL database")
    except Error as err:
        print(f"Database connection warning: {err}")
        print("Run setup_db.py first or verify your DB_* environment variables.")

    app.run(host="127.0.0.1", port=3000, debug=True)
