from uuid import UUID

from market.domain.entities import Flat
from market.domain.repository import IMarketRepository
from user.domain.repository import IUserRepository


class GetAllFlats:

    def __init__(self, market_repository: IMarketRepository) -> None:
        self._market_repository = market_repository

    def execute(self) -> list[Flat]:
        return self._market_repository.get_all()


class GetUserFlats:

    def __init__(self, market_repository: IMarketRepository) -> None:
        self._market_repository = market_repository

    def execute(self, user_id: UUID) -> list[Flat]:
        return self._market_repository.get_by_user(user_id)


class BuyFlat:

    def __init__(
        self,
        user_repository: IUserRepository,
        market_repository: IMarketRepository,
    ) -> None:
        self._user_repository = user_repository
        self._market_repository = market_repository

    def execute(self, user_id: UUID, flat_id: int) -> None:
        """Buy a flat: withdraw its price from the user and make the user its owner.

        The flat and the user are saved separately, so the operation is not atomic.

        :param user_id: Identifier of the buyer.
        :type user_id: UUID
        :param flat_id: Identifier of the flat to buy.
        :type flat_id: int
        :raises LookupError: If the user or the flat does not exist.
        :raises InsufficientFundsError: If the user's balance is lower than the price.
        :raises ItemAlreadySoldError: If the flat already has an owner.
        """
        flat = self._market_repository.get_by_id(flat_id)
        user = self._user_repository.get_by_id(user_id)

        user.withdraw(flat.price)
        flat.transfer_ownership(user.id)

        self._market_repository.save(flat)
        self._user_repository.save(user)


class SellFlat:

    def __init__(
        self,
        user_repository: IUserRepository,
        market_repository: IMarketRepository,
    ) -> None:
        self._user_repository = user_repository
        self._market_repository = market_repository

    def execute(self, user_id: UUID, flat_id: int) -> None:
        """Sell a flat back to the market and credit its current price to the user.

        The flat and the user are saved separately, so the operation is not atomic.

        :param user_id: Identifier of the seller.
        :type user_id: UUID
        :param flat_id: Identifier of the flat to sell.
        :type flat_id: int
        :raises LookupError: If the user or the flat does not exist.
        :raises NotOwnerActionError: If the user does not own the flat.
        """
        user = self._user_repository.get_by_id(user_id)
        flat = self._market_repository.get_by_id(flat_id)

        flat.check_ownership(user.id)
        user.deposit(flat.price)
        flat.release()

        self._market_repository.save(flat)
        self._user_repository.save(user)
