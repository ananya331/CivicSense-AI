"""Offline, operator-mediated erasure for local synthetic citizen accounts only."""

from getpass import getpass

from argon2.exceptions import VerificationError
from sqlalchemy import delete, or_, select, update
from sqlalchemy.orm import Session

from backend.accounts import digest, hasher
from backend.config import get_environment
from backend.database import configured_engine
from backend.factors import directory
from backend.models import (
    Audit,
    Challenge,
    Change,
    Complaint,
    Login,
    Observation,
    Photo,
    ReviewLink,
    User,
)


def erase(db: Session, email: str, password: str) -> int:
    """Caller owns transaction. No elevated connection in the application process."""
    if not email.endswith("@example.org"):
        raise ValueError("Synthetic accounts only")
    user = db.scalar(
        select(User)
        .where(User.email == email, User.role == "citizen")
        .with_for_update()
    )
    if user is None:
        raise ValueError("Unable to verify citizen")
    try:
        hasher.verify(user.password_hash, password)
    except VerificationError:
        raise ValueError("Unable to verify citizen") from None
    keys = list(
        db.scalars(
            select(Complaint.id)
            .where(Complaint.owner_id == user.id)
            .order_by(Complaint.id)
            .with_for_update()
        )
    )
    db.execute(delete(Login).where(Login.user_id == user.id))
    db.execute(delete(Challenge).where(Challenge.email == email))
    db.execute(
        delete(ReviewLink).where(
            or_(ReviewLink.source.in_(keys), ReviewLink.target.in_(keys))
        )
    )
    # Historical link actions embed the target UUID, even on someone else's report.
    for key in keys:
        db.execute(
            update(Audit)
            .where(Audit.action.in_(["linked." + str(key), "unlinked." + str(key)]))
            .values(action="link_target_erased")
        )
    db.execute(update(Audit).where(Audit.actor_id == user.id).values(actor_id=None))
    db.execute(
        update(Audit).where(Audit.complaint_id.in_(keys)).values(complaint_id=None)
    )
    for model in (Observation, Photo, Change):
        db.execute(delete(model).where(model.complaint_id.in_(keys)))
    db.execute(delete(Complaint).where(Complaint.id.in_(keys)))
    db.delete(user)
    db.add(Audit(action="citizen_erased"))
    db.flush()
    return len(keys)


def main():
    engine = configured_engine()
    if (
        get_environment() != "development"
        or engine.url.database != "civic_dev"
        or engine.url.username != "postgres"
        or engine.url.query
    ):
        raise SystemExit("Use an isolated local development owner session")
    email = getpass("Synthetic citizen email: ").strip().lower()
    password = getpass("Citizen must enter their own password: ")
    with Session(engine) as db, db.begin():
        count = erase(db, email, password)
        print(f"Pending removal of one account and {count} reports with evidence.")
        if input("Type ERASE to commit, anything else rolls back: ") != "ERASE":
            raise SystemExit("Rolled back")
    mail = directory() / "mail"
    if mail.resolve() != mail:
        raise SystemExit("Database erased. Review redirected mailbox manually.")
    for purpose in ("verify", "reset"):
        path = mail / (digest(email) + "-" + purpose + ".txt")
        if path.resolve() != path:
            raise SystemExit(
                "Database erased. Review redirected mailbox entry manually."
            )
        path.unlink(missing_ok=True)
    print("Local account erased. Check exports and backup retention separately.")


if __name__ == "__main__":
    main()
