"""Create a distinct administrator locally. Never promote a public account by email."""

from getpass import getpass

from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.accounts import hasher
from backend.contracts import Registration
from backend.database import configured_engine
from backend.models import Audit, User


def main():
    try:
        data = Registration(
            name=input("Admin name: "),
            email=input("Admin email: "),
            password=getpass("New password (15-128 characters): "),
        )
    except ValidationError:
        raise SystemExit("Check name, email and password length") from None
    if data.password.get_secret_value() != getpass("Confirm password: "):
        raise SystemExit("Passwords differ")
    with Session(configured_engine()) as db:
        user = User(
            name=data.name,
            email=str(data.email).lower(),
            role="admin",
            password_hash=hasher.hash(data.password.get_secret_value()),
        )
        db.add(user)
        try:
            db.flush()
            db.add(Audit(actor_id=user.id, action="admin_created_locally"))
            db.commit()
        except IntegrityError:
            raise SystemExit("Account unavailable") from None
    print("Administrator created")


if __name__ == "__main__":
    main()
