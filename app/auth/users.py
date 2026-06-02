from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from app.auth.schemas import UserInDB


# Demo-friendly Argon2 parameters keep local login fast while still avoiding
# plaintext passwords. Increase memory_cost/time_cost for production.
password_hash = PasswordHash((Argon2Hasher(time_cost=2, memory_cost=8192, parallelism=1),))


def build_user(
    username: str,
    full_name: str,
    password: str,
    permissions: list[str],
) -> UserInDB:
    return UserInDB(
        username=username,
        full_name=full_name,
        hashed_password=password_hash.hash(password),
        permissions=permissions,
    )


fake_users_db: dict[str, UserInDB] = {
    "admin": build_user(
        username="admin",
        full_name="Project Admin",
        password="admin123",
        permissions=[
            "articles:read",
            "articles:create",
            "articles:update:own",
            "articles:update:any",
            "articles:delete:own",
            "articles:delete:any",
        ],
    ),
    "student": build_user(
        username="student",
        full_name="Student User",
        password="student123",
        permissions=[
            "articles:read",
            "articles:create",
            "articles:update:own",
            "articles:delete:own",
        ],
    ),
}

DUMMY_HASH = password_hash.hash("not-a-real-password")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def authenticate_user(username: str, password: str) -> UserInDB | None:
    user = fake_users_db.get(username)
    if user is None:
        verify_password(password, DUMMY_HASH)
        return None
    if not verify_password(password, user.hashed_password):
        return None
    if user.disabled:
        return None
    return user
