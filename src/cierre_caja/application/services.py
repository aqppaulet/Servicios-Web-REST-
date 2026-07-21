from __future__ import annotations

from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

from ..domain.entities import CierreCaja, EstadoCierre
from ..domain.exceptions import ConflictError, DomainValidationError, NotFoundError
from ..domain.repositories import CierreCajaRepository


class CierreCajaService:
    def __init__(self, repository: CierreCajaRepository):
        self.repository = repository

    def registrar_conteo(self, data: dict[str, Any]) -> CierreCaja:
        fecha_turno = _parse_date(_required(data, "fecha_turno"))
        caja_id = str(_required(data, "caja_id")).strip()
        turno = str(_required(data, "turno")).strip().upper()

        if self.repository.exists_for_shift(caja_id, fecha_turno, turno):
            raise ConflictError("Ya existe un cierre para esa caja, fecha y turno")

        cierre = CierreCaja(
            caja_id=caja_id,
            cajero_id=str(_required(data, "cajero_id")).strip(),
            fecha_turno=fecha_turno,
            turno=turno,
            efectivo_esperado_centavos=_money_to_cents(
                _required(data, "efectivo_esperado"), "efectivo_esperado"
            ),
            comprobantes_esperados_centavos=_money_to_cents(
                _required(data, "comprobantes_esperados"),
                "comprobantes_esperados",
            ),
            efectivo_real_centavos=_money_to_cents(
                _required(data, "efectivo_real"), "efectivo_real"
            ),
            comprobantes_reales_centavos=_money_to_cents(
                _required(data, "comprobantes_reales"), "comprobantes_reales"
            ),
            justificacion=_optional_text(data.get("justificacion")),
            evidencia_url=_optional_text(data.get("evidencia_url")),
        )
        cierre.validar_conteo()
        return self.repository.add(cierre)

    def obtener(self, cierre_id: int) -> CierreCaja:
        cierre = self.repository.get(cierre_id)
        if cierre is None:
            raise NotFoundError(f"No existe el cierre {cierre_id}")
        return cierre

    def listar(self) -> list[CierreCaja]:
        return self.repository.list_all()

    def revisar(self, cierre_id: int, data: dict[str, Any]) -> CierreCaja:
        cierre = self.obtener(cierre_id)
        accion = str(_required(data, "accion")).strip().upper()
        supervisor_id = str(_required(data, "supervisor_id")).strip()
        comentario = _optional_text(data.get("comentario"))

        if accion == "APROBAR":
            cierre.aprobar(supervisor_id, comentario)
        elif accion == "SOLICITAR_CORRECCION":
            cierre.solicitar_correccion(supervisor_id, comentario or "")
        else:
            raise DomainValidationError(
                "accion debe ser APROBAR o SOLICITAR_CORRECCION"
            )
        return self.repository.update(cierre)

    def corregir(self, cierre_id: int, data: dict[str, Any]) -> CierreCaja:
        cierre = self.obtener(cierre_id)
        cierre.corregir_conteo(
            efectivo_real_centavos=_money_to_cents(
                _required(data, "efectivo_real"), "efectivo_real"
            ),
            comprobantes_reales_centavos=_money_to_cents(
                _required(data, "comprobantes_reales"), "comprobantes_reales"
            ),
            justificacion=_optional_text(data.get("justificacion")),
            evidencia_url=_optional_text(data.get("evidencia_url")),
        )
        return self.repository.update(cierre)

    def eliminar(self, cierre_id: int) -> None:
        cierre = self.obtener(cierre_id)
        if cierre.estado == EstadoCierre.CERRADO:
            raise DomainValidationError("Un cierre aprobado no puede eliminarse")
        self.repository.delete(cierre)


def _required(data: dict[str, Any], field: str) -> Any:
    if field not in data or data[field] is None or data[field] == "":
        raise DomainValidationError(f"{field} es obligatorio")
    return data[field]


def _parse_date(value: Any) -> date:
    try:
        return date.fromisoformat(str(value))
    except ValueError as error:
        raise DomainValidationError("fecha_turno debe usar el formato YYYY-MM-DD") from error


def _money_to_cents(value: Any, field: str) -> int:
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError) as error:
        raise DomainValidationError(f"{field} debe ser un número") from error

    if not amount.is_finite():
        raise DomainValidationError(f"{field} debe ser un número finito")
    if amount.as_tuple().exponent < -2:
        raise DomainValidationError(f"{field} admite como máximo dos decimales")
    return int(amount * 100)


def _optional_text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None

