from abc import ABC, abstractmethod
from uuid import UUID

from .entities import Flat


class IMarketRepository(ABC):

    @abstractmethod
    def get_by_id(self, flat_id: int) -> Flat:
        """Get a flat by identifier.

        :param flat_id: Flat's unique identifier.
        :type flat_id: int
        :return: The found flat.
        :rtype: Flat
        :raises LookupError: If there is no flat with this identifier.
        """

    @abstractmethod
    def get_by_user(self, user_id: UUID) -> list[Flat]: ...

    @abstractmethod
    def get_all(self) -> list[Flat]: ...

    @abstractmethod
    def save(self, flat: Flat) -> None:
        """Save the flat: create it if it is new, update it otherwise.

        :param flat: Flat to save.
        :type flat: Flat
        """
