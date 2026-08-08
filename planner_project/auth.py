import bcrypt

from database import SessionLocal
from models import User


def hash_password(password):
    return bcrypt.hashpw(
        password.encode(),
        bcrypt.gensalt()
    ).decode()


def verify_password(password, hashed):
    return bcrypt.checkpw(
        password.encode(),
        hashed.encode()
    )


def register(username, password):

    db = SessionLocal()

    if db.query(User).filter_by(username=username).first():
        return False

    user = User(
        username=username,
        password=hash_password(password)
    )

    db.add(user)
    db.commit()

    return True


def login(username, password):

    db = SessionLocal()

    user = db.query(User).filter_by(username=username).first()

    if not user:
        return None

    if verify_password(password, user.password):
        return user

    return None