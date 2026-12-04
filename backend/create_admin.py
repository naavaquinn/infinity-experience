from getpass import getpass

from sqlalchemy import inspect, select

from app.core.database import SessionLocal, engine
from app.core.security import hash_password
from app.models import User


def main():
    if "users" not in inspect(engine).get_table_names():
        print("ERROR: Users table does not exist.")
        print("Run: uv run alembic upgrade head")
        return

    email = input("Administrator email: ").strip().lower()

    if "@" not in email or "." not in email.split("@")[-1]:
        print("ERROR: Enter a valid email address.")
        return

    password = getpass("Create administrator password: ")
    confirmation = getpass("Confirm administrator password: ")

    if password != confirmation:
        print("ERROR: Passwords do not match.")
        return

    if len(password) < 12:
        print("ERROR: Password must contain at least 12 characters.")
        return

    db = SessionLocal()

    try:
        existing = db.scalar(
            select(User).where(User.email == email)
        )

        if existing:
            print("ERROR: An account with this email already exists.")
            return

        admin = User(
            email=email,
            hashed_password=hash_password(password),
            role="super_admin",
            is_active=True,
        )

        db.add(admin)
        db.commit()

        print("\nSUPER ADMIN CREATED SUCCESSFULLY")
        print("--------------------------------")
        print(f"Email: {email}")
        print("Role: super_admin")
        print("Status: Active")

    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
