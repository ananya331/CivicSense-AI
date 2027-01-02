"""Create a distinct administrator locally. Never promote a public account by email."""

from getpass import getpass

import pyotp
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.accounts import hasher
from backend.contracts import Registration
from backend.database import configured_engine
from backend.factors import blocked, factor_path
from backend.models import Audit, User


def enroll(key):
    path = factor_path(key)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise SystemExit("Already enrolled. Refusing to replace factor.")
    secret = pyotp.random_base32()
    print(
        "Privately enter this seed into your authenticator, then clear the terminal:",
        secret,
    )
    if not pyotp.TOTP(secret).verify(getpass("Current authenticator code: ")):
        raise SystemExit("Enrollment cancelled")
    with path.open("x", encoding="ascii") as target:
        target.write(secret)


def main():
    if input("Enroll an existing admin? [y/N] ").lower() == "y":
        with Session(configured_engine()) as db:
            user = db.scalar(
                select(User).where(
                    User.role == "admin",
                    User.email == input("Admin email: ").strip().lower(),
                )
            )
            if not user:
                raise SystemExit("Administrator not found")
            enroll(user.id)
        return
    try:
        data = Registration(
            name=input("Admin name: "),
            email=input("Admin email: "),
            password=getpass("New password (15-128 characters): "),
        )
    except ValidationError:
        raise SystemExit("Check name, email and password length") from None
    if blocked(data.password.get_secret_value()):
        raise SystemExit("Choose a different password")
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
            enroll(user.id)
            db.add(Audit(actor_id=user.id, action="admin_created_locally"))
            db.commit()
        except IntegrityError:
            raise SystemExit("Account unavailable") from None
    print("Administrator created")


if __name__ == "__main__":
    main()
