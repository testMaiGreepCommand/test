import csv
import hashlib
from pathlib import Path

from user.application.errors import InvalidCredentialsError, UsernameAlreadyTakenError
from user.application.services import IPasswordService, IUserService
from user.domain.value_objects import Password, Username


class LocalUserService(IUserService):

    def __init__(self, table_path: str | Path) -> None:
        self._table_path = table_path

    def check_username_uniqueness(self, username: Username) -> None:
        with open(self._table_path, encoding="utf-8", newline="") as table:
            taken_usernames = [row["username"] for row in csv.DictReader(table)]

        if username.value in taken_usernames:
            raise UsernameAlreadyTakenError


class Sha256Hasher(IPasswordService):
    """Password service based on plain SHA-256.

    The hash is neither salted nor stretched, so this implementation is not
    suitable for production use.
    """

    def hash(self, password: Password) -> str:
        return hashlib.sha256(password.value.encode()).hexdigest()

    def verify(self, password: Password, password_hash: str) -> None:
        if self.hash(password) != password_hash:
            raise InvalidCredentialsError
