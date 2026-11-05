from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from .entities import User
from .value_objects import Username


class IUserRepository(ABC):

    @abstractmethod
    def get_by_id(self, user_id: UUID) -> User:
        """Get a user by identifier.

        :param user_id: User's unique identifier.
        :type user_id: UUID
        :return: The found user.
        :rtype: User
        :raises LookupError: If there is no user with this identifier.
        """

    @abstractmethod
    def get_by_username(self, username: Username) -> Optional[User]:
        """Get a user by username.

        :param username: Username to search for.
        :type username: Username
        :return: The found user, or ``None`` if there is no such user.
        :rtype: Optional[User]
        """

    @abstractmethod
    def save(self, user: User) -> None:
        """Save the user: create it if it is new, update it otherwise.

        :param user: User to save.
        :type user: User
        """
