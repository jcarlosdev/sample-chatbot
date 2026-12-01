import sqlite3

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

# The database is a single file called "app.db" in the project folder
DATABASE_FILE = "app.db"

# Turns passwords into Argon2 hashes and checks them
password_hasher = PasswordHasher()


def connect():
    # Open a connection to the database (the file is created if it doesn't exist)
    connection = sqlite3.connect(DATABASE_FILE)
    # Lets us read columns by name, for example user["password"]
    connection.row_factory = sqlite3.Row
    return connection


def create_database():
    connection = connect()

    # Create the "users" table (does nothing if it already exists)
    # The password column holds the Argon2 hash, never the password itself
    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    # Add the sample "admin" user if it isn't there yet
    if find_user("admin") is None:
        hashed = password_hasher.hash("admin")
        connection.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            ("admin", hashed),
        )

    connection.commit()  # save the changes
    connection.close()


def find_user(username):
    # Look up a user by username. Returns None if there is no such user.
    # The "?" is replaced safely by the value, which prevents SQL injection.
    # Never build SQL by joining strings with user input.
    connection = connect()
    user = connection.execute(
        "SELECT id, username, password FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    connection.close()
    return user


def check_password(password, hashed_password):
    # True if the password matches the stored hash, False if it doesn't
    try:
        return password_hasher.verify(hashed_password, password)
    except VerifyMismatchError:
        return False
