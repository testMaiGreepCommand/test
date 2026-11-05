from dataclasses import dataclass
from typing import Optional
from uuid import UUID

from .errors import ItemAlreadySoldError, NotOwnerActionError


@dataclass
class Flat:
    id: int
    address: str
    number: int
    floor: int
    room_amount: int
    price: int
    owner_id: Optional[UUID] = None

    @property
    def is_available(self) -> bool:
        return self.owner_id is None

    def check_ownership(self, user_id: UUID) -> None:
        """Ensure that the user owns the flat.

        :param user_id: Identifier of the user to check.
        :type user_id: UUID
        :raises NotOwnerActionError: If the user is not the owner of the flat.
        """
        if user_id != self.owner_id:
            raise NotOwnerActionError

    def transfer_ownership(self, owner_id: UUID) -> None:
        """Transfer the flat to a new owner.

        The flat must be available, i.e. it must have no owner yet.

        :param owner_id: Identifier of the new owner.
        :type owner_id: UUID
        :raises ItemAlreadySoldError: If the flat already has an owner.
        """
        if self.owner_id is not None:
            raise ItemAlreadySoldError

        self.owner_id = owner_id

    def release(self) -> None:
        self.owner_id = None
