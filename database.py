from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import create_engine, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

# The database is a single file called "app.db" in the project folder
engine = create_engine("sqlite:///app.db")

# Turns passwords into Argon2 hashes and checks them
password_hasher = PasswordHasher()


# Every table we create will be based on this class
class Base(DeclarativeBase):
    pass


# The "users" table, with one row per user
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)
    # This holds the Argon2 hash of the password, never the password itself
    password: Mapped[str]


def create_database():
    # Create the tables (does nothing if they already exist)
    Base.metadata.create_all(engine)

    # Add the sample "admin" user if it isn't there yet
    with Session(engine) as session:
        admin = session.scalar(select(User).where(User.username == "admin"))
        if admin is None:
            hashed = password_hasher.hash("admin")
            session.add(User(username="admin", password=hashed))
            session.commit()


def find_user(username):
    # Look up a user by username. Returns None if there is no such user.
    with Session(engine) as session:
        return session.scalar(select(User).where(User.username == username))


def check_password(password, hashed_password):
    # True if the password matches the stored hash, False if it doesn't
    try:
        return password_hasher.verify(hashed_password, password)
    except VerifyMismatchError:
        return False
