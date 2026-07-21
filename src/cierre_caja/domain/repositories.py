from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date

from .entities import CierreCaja


class CierreCajaRepository(ABC):
    @abstractmethod
    def add(self, cierre: CierreCaja) -> CierreCaja:
        raise NotImplementedError

    @abstractmethod
    def get(self, cierre_id: int) -> CierreCaja | None:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> list[CierreCaja]:
        raise NotImplementedError

    @abstractmethod
    def exists_for_shift(self, caja_id: str, fecha_turno: date, turno: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def update(self, cierre: CierreCaja) -> CierreCaja:
        raise NotImplementedError

    @abstractmethod
    def delete(self, cierre: CierreCaja) -> None:
        raise NotImplementedError

