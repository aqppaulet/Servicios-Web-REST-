from flask import Blueprint, jsonify, request

from ..application.services import CierreCajaService
from ..domain.entities import CierreCaja
from ..domain.exceptions import DomainValidationError
from ..infrastructure.sqlalchemy_repository import SqlAlchemyCierreCajaRepository


caja_bp = Blueprint("caja", __name__)


def _service() -> CierreCajaService:
    return CierreCajaService(SqlAlchemyCierreCajaRepository())


@caja_bp.get("/api/salud")
def health_check():
    return jsonify({"estado": "ok"})


@caja_bp.post("/api/cierres-caja")
def crear_cierre():
    cierre = _service().registrar_conteo(_json_body())
    return jsonify({"data": _serialize(cierre)}), 201


@caja_bp.get("/api/cierres-caja")
def listar_cierres():
    cierres = [_serialize(cierre) for cierre in _service().listar()]
    return jsonify({"data": cierres, "total": len(cierres)})


@caja_bp.get("/api/cierres-caja/<int:cierre_id>")
def obtener_cierre(cierre_id: int):
    return jsonify({"data": _serialize(_service().obtener(cierre_id))})


@caja_bp.put("/api/cierres-caja/<int:cierre_id>")
def corregir_cierre(cierre_id: int):
    cierre = _service().corregir(cierre_id, _json_body())
    return jsonify({"data": _serialize(cierre)})


@caja_bp.post("/api/cierres-caja/<int:cierre_id>/revision")
def revisar_cierre(cierre_id: int):
    cierre = _service().revisar(cierre_id, _json_body())
    return jsonify({"data": _serialize(cierre)})


@caja_bp.delete("/api/cierres-caja/<int:cierre_id>")
def eliminar_cierre(cierre_id: int):
    _service().eliminar(cierre_id)
    return "", 204


def _json_body() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise DomainValidationError("El cuerpo debe ser un objeto JSON")
    return data


def _money(cents: int) -> float:
    return round(cents / 100, 2)


def _serialize(cierre: CierreCaja) -> dict:
    return {
        "id": cierre.id,
        "caja_id": cierre.caja_id,
        "cajero_id": cierre.cajero_id,
        "fecha_turno": cierre.fecha_turno.isoformat(),
        "turno": cierre.turno,
        "efectivo_esperado": _money(cierre.efectivo_esperado_centavos),
        "comprobantes_esperados": _money(
            cierre.comprobantes_esperados_centavos
        ),
        "total_esperado": _money(cierre.total_esperado_centavos),
        "efectivo_real": _money(cierre.efectivo_real_centavos),
        "comprobantes_reales": _money(cierre.comprobantes_reales_centavos),
        "total_real": _money(cierre.total_real_centavos),
        "diferencia": _money(cierre.diferencia_centavos),
        "justificacion": cierre.justificacion,
        "evidencia_url": cierre.evidencia_url,
        "estado": cierre.estado.value,
        "supervisor_id": cierre.supervisor_id,
        "comentario_revision": cierre.comentario_revision,
        "creado_en": cierre.creado_en.isoformat() if cierre.creado_en else None,
        "actualizado_en": (
            cierre.actualizado_en.isoformat() if cierre.actualizado_en else None
        ),
    }

