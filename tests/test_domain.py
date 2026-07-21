from datetime import date

import pytest

from cierre_caja.domain.entities import CierreCaja, EstadoCierre
from cierre_caja.domain.exceptions import DomainValidationError


def _cierre(**overrides):
    values = {
        "caja_id": "CAJA-01",
        "cajero_id": "CAJERO-01",
        "fecha_turno": date(2026, 7, 21),
        "turno": "NOCHE",
        "efectivo_esperado_centavos": 50000,
        "comprobantes_esperados_centavos": 30000,
        "efectivo_real_centavos": 50000,
        "comprobantes_reales_centavos": 30000,
    }
    values.update(overrides)
    return CierreCaja(**values)


def test_calcula_diferencia_en_centavos():
    cierre = _cierre(efectivo_real_centavos=49550)
    assert cierre.diferencia_centavos == -450


def test_un_cierre_aprobado_no_se_puede_aprobar_dos_veces():
    cierre = _cierre()
    cierre.aprobar("SUP-01")

    assert cierre.estado == EstadoCierre.CERRADO
    with pytest.raises(DomainValidationError):
        cierre.aprobar("SUP-01")

