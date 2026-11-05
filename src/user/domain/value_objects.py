import string
from dataclasses import dataclass
from typing import ClassVar, Self

from .errors import InvalidPasswordFormatError, InvalidUsernameFormatError


@dataclass(frozen=True)
class Username:
    _ALPHABET: ClassVar[str] = string.ascii_letters + string.digits

    value: str

    @classmethod
    def create(cls, value: str) -> Self:
        """Create a username from a raw string.

        The value is lowercased and stripped of surrounding whitespace, then it
        must be non-empty and contain only Latin letters and digits.

        :param value: Raw username.
        :type value: str
        :return: A new valid username.
        :rtype: Username
        :raises InvalidUsernameFormatError: If the normalized value is empty or
            contains characters other than Latin letters and digits.
        """
        value = value.lower().strip()
        all_in_alphabet = all(symbol in cls._ALPHABET for symbol in value)
        is_valid = bool(value) and all_in_alphabet

        if not is_valid:
            raise InvalidUsernameFormatError

        return cls(value=value)


@dataclass(frozen=True)
class Password:
    _SPECIAL_SYMBOLS: ClassVar[str] = "!@#$%^&*()_+-="
    _ALPHABET: ClassVar[str] = string.ascii_letters + string.digits + _SPECIAL_SYMBOLS

    value: str

    @classmethod
    def create(cls, value: str) -> Self:
        """Create a password from a raw string.

        Surrounding whitespace is stripped before validation. The value must be
        at least 5 characters long and contain only Latin letters, digits and
        symbols from ``!@#$%^&*()_+-=``.

        :param value: Raw password.
        :type value: str
        :return: A new valid password.
        :rtype: Password
        :raises InvalidPasswordFormatError: If the stripped value is too short or
            contains characters outside the allowed alphabet.
        """
        value = value.strip()

        is_length_correct = len(value) >= 5
        all_in_alphabet = all(symbol in cls._ALPHABET for symbol in value)
        is_valid = is_length_correct and all_in_alphabet

        if not is_valid:
            raise InvalidPasswordFormatError

        return cls(value=value)
