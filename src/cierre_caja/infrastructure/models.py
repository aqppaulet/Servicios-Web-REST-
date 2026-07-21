from datetime import date, datetime, timezone

from sqlalchemy import Date, DateTime, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .database import db


class CierreCajaModel(db.Model):
    __tablename__ = "cierres_caja"
    __table_args__ = (
        UniqueConstraint(
            "caja_id", "fecha_turno", "turno", name="uq_caja_fecha_turno"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    caja_id: Mapped[str] = mapped_column(String(50), nullable=False)
    cajero_id: Mapped[str] = mapped_column(String(50), nullable=False)
    fecha_turno: Mapped[date] = mapped_column(Date, nullable=False)
    turno: Mapped[str] = mapped_column(String(30), nullable=False)
    efectivo_esperado_centavos: Mapped[int] = mapped_column(Integer, nullable=False)
    comprobantes_esperados_centavos: Mapped[int] = mapped_column(
        Integer, nullable=False
    )
    efectivo_real_centavos: Mapped[int] = mapped_column(Integer, nullable=False)
    comprobantes_reales_centavos: Mapped[int] = mapped_column(Integer, nullable=False)
    justificacion: Mapped[str | None] = mapped_column(Text)
    evidencia_url: Mapped[str | None] = mapped_column(String(500))
    estado: Mapped[str] = mapped_column(String(30), nullable=False)
    supervisor_id: Mapped[str | None] = mapped_column(String(50))
    comentario_revision: Mapped[str | None] = mapped_column(Text)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

