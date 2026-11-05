import csv
from pathlib import Path
from typing import Any
from uuid import UUID

from market.domain.entities import Flat
from market.domain.repository import IMarketRepository


class FlatMapper:

    @staticmethod
    def to_entity(data: dict[str, Any]) -> Flat:
        return Flat(
            id=int(data["id"]),
            address=data["address"],
            number=int(data["number"]),
            floor=int(data["floor"]),
            room_amount=int(data["room_amount"]),
            price=int(data["price"]),
            owner_id=UUID(data["owner_id"]) if data["owner_id"] else None,
        )

    @staticmethod
    def to_record(flat: Flat) -> dict[str, Any]:
        return dict(
            id=flat.id,
            address=flat.address,
            number=flat.number,
            floor=flat.floor,
            room_amount=flat.room_amount,
            price=flat.price,
            owner_id=str(flat.owner_id) if flat.owner_id else None,
        )


class LocalMarketRepository(IMarketRepository):
    """Flat repository backed by a local CSV file.

    The whole file is rewritten on every save, and concurrent access is not
    supported.
    """

    def __init__(self, table_path: str | Path) -> None:
        self._table_path = table_path

    def get_by_id(self, flat_id: int) -> Flat:
        with open(self._table_path, encoding="utf-8", newline="") as table:
            for row in csv.DictReader(table):
                flat = FlatMapper.to_entity(row)
                if flat.id == flat_id:
                    return flat

        raise LookupError

    def get_by_user(self, user_id: UUID) -> list[Flat]:
        user_property = []
        with open(self._table_path, encoding="utf-8", newline="") as table:
            for row in csv.DictReader(table):
                flat = FlatMapper.to_entity(row)
                if flat.owner_id == user_id:
                    user_property.append(flat)

        return user_property

    def get_all(self) -> list[Flat]:
        with open(self._table_path, encoding="utf-8", newline="") as table:
            return [FlatMapper.to_entity(row) for row in csv.DictReader(table)]

    def save(self, flat: Flat) -> None:
        with open(self._table_path, encoding="utf-8", newline="") as table:
            flats = [FlatMapper.to_entity(row) for row in csv.DictReader(table)]

        flat_ids = {f.id for f in flats}
        if flat.id not in flat_ids:
            flats.append(flat)
        else:
            flats = [db_flat if db_flat.id != flat.id else flat for db_flat in flats]

        records = [FlatMapper.to_record(f) for f in flats]
        with open(self._table_path, "w", encoding="utf-8", newline="") as table:
            writer = csv.DictWriter(table, fieldnames=records[0].keys())
            writer.writeheader()
            writer.writerows(records)
