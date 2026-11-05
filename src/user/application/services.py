from abc import ABC, abstractmethod

from user.domain.value_objects import Password, Username


class IPasswordService(ABC):

    @abstractmethod
    def hash(self, password: Password) -> str: ...

    @abstractmethod
    def verify(self, password: Password, password_hash: str) -> None:
        """Check that the password matches the hash.

        Returns nothing on success; a mismatch is reported by an exception.

        :param password: Password to check.
        :type password: Password
        :param password_hash: Stored hash to compare against.
        :type password_hash: str
        :raises InvalidCredentialsError: If the password does not match the hash.
        """


class IUserService(ABC):

    @abstractmethod
    def check_username_uniqueness(self, username: Username) -> None:
        """Ensure that the username is not used by another user.

        :param username: Username to check.
        :type username: Username
        :raises UsernameAlreadyTakenError: If the username is already used.
        """
