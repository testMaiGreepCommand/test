import csv
from pathlib import Path
from typing import Any
from uuid import UUID

from user.domain.entities import User
from user.domain.repository import IUserRepository
from user.domain.value_objects import Username


class UserMapper:

    @staticmethod
    def to_entity(data: dict[str, Any]) -> User:
        return User(
            id=UUID(data["id"]),
            username=Username(data["username"]),
            password_hash=data["password_hash"],
            balance=int(data["balance"]),
        )

    @staticmethod
    def to_record(user: User) -> dict[str, Any]:
        return dict(
            id=str(user.id),
            username=user.username.value,
            password_hash=user.password_hash,
            balance=user.balance,
        )


class LocalUserRepository(IUserRepository):
    """User repository backed by a local CSV file.

    The whole file is rewritten on every save, and concurrent access is not
    supported.
    """

    def __init__(self, table_path: str | Path) -> None:
        self._table_path = table_path

    def get_by_id(self, user_id: UUID) -> User:
        with open(self._table_path, encoding="utf-8", newline="") as table:
            for row in csv.DictReader(table):
                user = UserMapper.to_entity(row)
                if user.id == user_id:
                    return user

        raise LookupError

    def get_by_username(self, username: Username) -> User | None:
        with open(self._table_path, encoding="utf-8", newline="") as table:
            for row in csv.DictReader(table):
                user = UserMapper.to_entity(row)
                if user.username.value == username.value:
                    return user

        return None

    def save(self, user: User) -> None:
        with open(self._table_path, encoding="utf-8", newline="") as table:
            users = [UserMapper.to_entity(row) for row in csv.DictReader(table)]

        user_ids = {u.id for u in users}
        if user.id not in user_ids:
            users.append(user)
        else:
            users = [db_user if db_user.id != user.id else user for db_user in users]

        records = [UserMapper.to_record(u) for u in users]
        with open(self._table_path, "w", encoding="utf-8", newline="") as table:
            writer = csv.DictWriter(table, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)
