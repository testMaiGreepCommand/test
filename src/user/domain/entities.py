import uuid
from dataclasses import dataclass
from typing import Self
from uuid import UUID

from .errors import InsufficientFundsError
from .value_objects import Username


@dataclass
class User:
    id: UUID
    username: Username
    password_hash: str
    balance: int

    @classmethod
    def create(cls, username: Username, password_hash: str) -> Self:
        """Create a new user with a generated identifier and zero balance.

        :param username: User's username.
        :type username: Username
        :param password_hash: Hash of the user's password.
        :type password_hash: str
        :return: A new user.
        :rtype: User
        """
        return cls(
            id=uuid.uuid4(),
            username=username,
            password_hash=password_hash,
            balance=0,
        )

    def deposit(self, amount: int) -> None:
        self.balance += amount

    def withdraw(self, amount: int) -> None:
        """Withdraw money from the user's balance.

        :param amount: Amount to withdraw.
        :type amount: int
        :raises InsufficientFundsError: If the balance is lower than the amount.
        """
        if self.balance < amount:
            raise InsufficientFundsError

        self.balance -= amount
