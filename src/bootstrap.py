from dataclasses import dataclass
from pathlib import Path

from market.domain.repository import IMarketRepository
from market.infrastructure.repository import LocalMarketRepository
from user.application.services import IPasswordService, IUserService
from user.domain.repository import IUserRepository
from user.infrastructure.repository import LocalUserRepository
from user.infrastructure.services import LocalUserService, Sha256Hasher

USERS_TABLE_PATH = Path(__file__).resolve().parent / "data" / "tables" / "users.csv"
FLATS_TABLE_PATH = Path(__file__).resolve().parent / "data" / "tables" / "flats.csv"


@dataclass(frozen=True)
class AppContainer:
    password_service: IPasswordService
    user_service: IUserService
    user_repository: IUserRepository
    market_repository: IMarketRepository


def bootstrap() -> AppContainer:
    return AppContainer(
        password_service=Sha256Hasher(),
        user_service=LocalUserService(USERS_TABLE_PATH),
        user_repository=LocalUserRepository(USERS_TABLE_PATH),
        market_repository=LocalMarketRepository(FLATS_TABLE_PATH),
    )
