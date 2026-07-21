from datetime import date

from ..domain.entities import CierreCaja, EstadoCierre
from ..domain.repositories import CierreCajaRepository
from .database import db
from .models import CierreCajaModel


class SqlAlchemyCierreCajaRepository(CierreCajaRepository):
    def add(self, cierre: CierreCaja) -> CierreCaja:
        model = _to_model(cierre)
        db.session.add(model)
        db.session.commit()
        return _to_entity(model)

    def get(self, cierre_id: int) -> CierreCaja | None:
        model = db.session.get(CierreCajaModel, cierre_id)
        return _to_entity(model) if model else None

    def list_all(self) -> list[CierreCaja]:
        models = db.session.execute(
            db.select(CierreCajaModel).order_by(CierreCajaModel.id.desc())
        ).scalars()
        return [_to_entity(model) for model in models]

    def exists_for_shift(self, caja_id: str, fecha_turno: date, turno: str) -> bool:
        query = db.select(CierreCajaModel.id).where(
            CierreCajaModel.caja_id == caja_id,
            CierreCajaModel.fecha_turno == fecha_turno,
            CierreCajaModel.turno == turno,
        )
        return db.session.execute(query).scalar_one_or_none() is not None

    def update(self, cierre: CierreCaja) -> CierreCaja:
        model = db.session.get(CierreCajaModel, cierre.id)
        if model is None:
            return cierre
        _copy_to_model(cierre, model)
        db.session.commit()
        return _to_entity(model)

    def delete(self, cierre: CierreCaja) -> None:
        model = db.session.get(CierreCajaModel, cierre.id)
        if model:
            db.session.delete(model)
            db.session.commit()


def _to_model(cierre: CierreCaja) -> CierreCajaModel:
    model = CierreCajaModel()
    _copy_to_model(cierre, model)
    return model


def _copy_to_model(cierre: CierreCaja, model: CierreCajaModel) -> None:
    model.caja_id = cierre.caja_id
    model.cajero_id = cierre.cajero_id
    model.fecha_turno = cierre.fecha_turno
    model.turno = cierre.turno
    model.efectivo_esperado_centavos = cierre.efectivo_esperado_centavos
    model.comprobantes_esperados_centavos = cierre.comprobantes_esperados_centavos
    model.efectivo_real_centavos = cierre.efectivo_real_centavos
    model.comprobantes_reales_centavos = cierre.comprobantes_reales_centavos
    model.justificacion = cierre.justificacion
    model.evidencia_url = cierre.evidencia_url
    model.estado = cierre.estado.value
    model.supervisor_id = cierre.supervisor_id
    model.comentario_revision = cierre.comentario_revision


def _to_entity(model: CierreCajaModel) -> CierreCaja:
    return CierreCaja(
        id=model.id,
        caja_id=model.caja_id,
        cajero_id=model.cajero_id,
        fecha_turno=model.fecha_turno,
        turno=model.turno,
        efectivo_esperado_centavos=model.efectivo_esperado_centavos,
        comprobantes_esperados_centavos=model.comprobantes_esperados_centavos,
        efectivo_real_centavos=model.efectivo_real_centavos,
        comprobantes_reales_centavos=model.comprobantes_reales_centavos,
        justificacion=model.justificacion,
        evidencia_url=model.evidencia_url,
        estado=EstadoCierre(model.estado),
        supervisor_id=model.supervisor_id,
        comentario_revision=model.comentario_revision,
        creado_en=model.creado_en,
        actualizado_en=model.actualizado_en,
    )

