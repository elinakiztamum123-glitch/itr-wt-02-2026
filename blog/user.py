import hashlib
import hmac
import os
from dataclasses import dataclass, field

from blog.person.name import Name
from blog.uuid import UUID


@dataclass(frozen=True)
class User:
    uuid: UUID
    username: str
    hashed_password: str = field(repr=False)
    name: Name

    @staticmethod
    def _hash(password: str) -> str:
        salt = os.urandom(16)
        n, r, p = 2**14, 8, 1
        digest = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p)
        return f"scrypt${n}${r}${p}${salt.hex()}${digest.hex()}"

    @classmethod
    def create_from(cls, username: str, password: str, name: Name) -> "User":
        uuid = UUID.random()
        return cls(uuid, username, cls._hash(password), name)

    def check_password(self, password: str) -> bool:
        try:
            algorithm, n, r, p, salt, digest = self.hashed_password.split("$")
            if algorithm != "scrypt":
                return False
            actual = hashlib.scrypt(
                password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p)
            )
            return hmac.compare_digest(actual, bytes.fromhex(digest))
        except (ValueError, OverflowError):
            return False

    def __str__(self) -> str:
        return f"Пользователь {self.username}: {self.name}"
