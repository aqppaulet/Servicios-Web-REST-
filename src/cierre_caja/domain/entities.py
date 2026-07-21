from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum

from .exceptions import DomainValidationError


class EstadoCierre(str, Enum):
    PENDIENTE_REVISION = "PENDIENTE_REVISION"
    REQUIERE_CORRECCION = "REQUIERE_CORRECCION"
    CERRADO = "CERRADO"


@dataclass
class CierreCaja:
    caja_id: str
    cajero_id: str
    fecha_turno: date
    turno: str
    efectivo_esperado_centavos: int
    comprobantes_esperados_centavos: int
    efectivo_real_centavos: int
    comprobantes_reales_centavos: int
    justificacion: str | None = None
    evidencia_url: str | None = None
    estado: EstadoCierre = EstadoCierre.PENDIENTE_REVISION
    supervisor_id: str | None = None
    comentario_revision: str | None = None
    id: int | None = None
    creado_en: datetime | None = None
    actualizado_en: datetime | None = None

    @property
    def total_esperado_centavos(self) -> int:
        return self.efectivo_esperado_centavos + self.comprobantes_esperados_centavos

    @property
    def total_real_centavos(self) -> int:
        return self.efectivo_real_centavos + self.comprobantes_reales_centavos

    @property
    def diferencia_centavos(self) -> int:
        return self.total_real_centavos - self.total_esperado_centavos

    def validar_conteo(self) -> None:
        identificadores = {
            "caja_id": self.caja_id,
            "cajero_id": self.cajero_id,
            "turno": self.turno,
        }
        for nombre, valor in identificadores.items():
            if not valor or not valor.strip():
                raise DomainValidationError(f"{nombre} es obligatorio")

        montos = (
            self.efectivo_esperado_centavos,
            self.comprobantes_esperados_centavos,
            self.efectivo_real_centavos,
            self.comprobantes_reales_centavos,
        )
        if any(monto < 0 for monto in montos):
            raise DomainValidationError("Los montos no pueden ser negativos")

        if self.diferencia_centavos != 0:
            if not self.justificacion or not self.justificacion.strip():
                raise DomainValidationError(
                    "Una diferencia de caja requiere justificación"
                )
            if not self.evidencia_url or not self.evidencia_url.strip():
                raise DomainValidationError(
                    "Una diferencia de caja requiere evidencia_url"
                )

    def solicitar_correccion(self, supervisor_id: str, comentario: str) -> None:
        if self.estado != EstadoCierre.PENDIENTE_REVISION:
            raise DomainValidationError(
                "Solo un cierre pendiente puede enviarse a corrección"
            )
        if not supervisor_id.strip():
            raise DomainValidationError("supervisor_id es obligatorio")
        if not comentario.strip():
            raise DomainValidationError(
                "El comentario es obligatorio al solicitar corrección"
            )
        self.supervisor_id = supervisor_id
        self.comentario_revision = comentario
        self.estado = EstadoCierre.REQUIERE_CORRECCION

    def corregir_conteo(
        self,
        efectivo_real_centavos: int,
        comprobantes_reales_centavos: int,
        justificacion: str | None,
        evidencia_url: str | None,
    ) -> None:
        if self.estado != EstadoCierre.REQUIERE_CORRECCION:
            raise DomainValidationError(
                "Solo un cierre observado puede ser corregido"
            )
        self.efectivo_real_centavos = efectivo_real_centavos
        self.comprobantes_reales_centavos = comprobantes_reales_centavos
        self.justificacion = justificacion
        self.evidencia_url = evidencia_url
        self.validar_conteo()
        self.supervisor_id = None
        self.comentario_revision = None
        self.estado = EstadoCierre.PENDIENTE_REVISION

    def aprobar(self, supervisor_id: str, comentario: str | None = None) -> None:
        if self.estado != EstadoCierre.PENDIENTE_REVISION:
            raise DomainValidationError(
                "Solo un cierre pendiente puede ser aprobado"
            )
        if not supervisor_id.strip():
            raise DomainValidationError("supervisor_id es obligatorio")
        self.validar_conteo()
        self.supervisor_id = supervisor_id
        self.comentario_revision = comentario
        self.estado = EstadoCierre.CERRADO

