from uuid import UUID

from user.domain.entities import User
from user.domain.errors import InvalidPasswordFormatError, InvalidUsernameFormatError
from user.domain.repository import IUserRepository
from user.domain.value_objects import Password, Username

from .errors import InvalidCredentialsError
from .services import IPasswordService, IUserService


class Register:

    def __init__(
        self,
        user_repository: IUserRepository,
        user_service: IUserService,
        password_service: IPasswordService,
    ) -> None:
        self._user_repository = user_repository
        self._user_service = user_service
        self._password_service = password_service

    def execute(self, username: str, password: str) -> None:
        """Register a new user.

        :param username: Raw username.
        :type username: str
        :param password: Raw password.
        :type password: str
        :raises InvalidUsernameFormatError: If the username format is invalid.
        :raises InvalidPasswordFormatError: If the password format is invalid.
        :raises UsernameAlreadyTakenError: If the username is already used.
        """
        valid_username = Username.create(username)
        valid_password = Password.create(password)

        password_hash = self._password_service.hash(valid_password)
        user = User.create(username=valid_username, password_hash=password_hash)

        self._user_service.check_username_uniqueness(user.username)
        self._user_repository.save(user)


class Login:

    def __init__(
        self,
        user_repository: IUserRepository,
        password_service: IPasswordService,
    ) -> None:
        self._user_repository = user_repository
        self._password_service = password_service

    def execute(self, username: str, password: str) -> UUID:
        """Authenticate a user by username and password.

        All failure reasons (invalid format, unknown user, wrong password) are
        reported by the same exception, so the caller cannot tell whether
        a username exists.

        :param username: Raw username.
        :type username: str
        :param password: Raw password.
        :type password: str
        :return: Identifier of the authenticated user.
        :rtype: UUID
        :raises InvalidCredentialsError: If the credentials are invalid.
        """
        try:
            valid_username = Username.create(username)
            valid_password = Password.create(password)
        except (InvalidUsernameFormatError, InvalidPasswordFormatError):
            raise InvalidCredentialsError

        user = self._user_repository.get_by_username(valid_username)

        if not user:
            raise InvalidCredentialsError

        self._password_service.verify(valid_password, user.password_hash)
        return user.id


class GetUser:

    def __init__(self, user_repository: IUserRepository) -> None:
        self._user_repository = user_repository

    def execute(self, user_id: UUID) -> User:
        return self._user_repository.get_by_id(user_id)
