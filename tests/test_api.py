def _payload(**overrides):
    data = {
        "caja_id": "CAJA-01",
        "cajero_id": "CAJERO-01",
        "fecha_turno": "2026-07-21",
        "turno": "NOCHE",
        "efectivo_esperado": 500.00,
        "comprobantes_esperados": 300.00,
        "efectivo_real": 500.00,
        "comprobantes_reales": 300.00,
    }
    data.update(overrides)
    return data


def test_salud(client):
    response = client.get("/api/salud")
    assert response.status_code == 200
    assert response.get_json() == {"estado": "ok"}


def test_registra_y_consulta_un_cierre_cuadrado(client):
    created = client.post("/api/cierres-caja", json=_payload())

    assert created.status_code == 201
    cierre = created.get_json()["data"]
    assert cierre["diferencia"] == 0
    assert cierre["estado"] == "PENDIENTE_REVISION"

    found = client.get(f"/api/cierres-caja/{cierre['id']}")
    assert found.status_code == 200
    assert found.get_json()["data"]["caja_id"] == "CAJA-01"


def test_rechaza_diferencia_sin_justificacion(client):
    response = client.post(
        "/api/cierres-caja", json=_payload(efectivo_real=490.00)
    )

    assert response.status_code == 400
    assert "justificación" in response.get_json()["error"]


def test_rechaza_diferencia_sin_evidencia(client):
    response = client.post(
        "/api/cierres-caja",
        json=_payload(efectivo_real=490.00, justificacion="Faltante detectado"),
    )

    assert response.status_code == 400
    assert "evidencia_url" in response.get_json()["error"]


def test_supervisor_aprueba_y_cierra(client):
    created = client.post("/api/cierres-caja", json=_payload()).get_json()["data"]

    response = client.post(
        f"/api/cierres-caja/{created['id']}/revision",
        json={"accion": "APROBAR", "supervisor_id": "SUP-01"},
    )

    assert response.status_code == 200
    cierre = response.get_json()["data"]
    assert cierre["estado"] == "CERRADO"
    assert cierre["supervisor_id"] == "SUP-01"


def test_ciclo_de_observacion_correccion_y_aprobacion(client):
    created = client.post("/api/cierres-caja", json=_payload()).get_json()["data"]
    cierre_id = created["id"]

    observed = client.post(
        f"/api/cierres-caja/{cierre_id}/revision",
        json={
            "accion": "SOLICITAR_CORRECCION",
            "supervisor_id": "SUP-01",
            "comentario": "Volver a contar el efectivo",
        },
    )
    assert observed.get_json()["data"]["estado"] == "REQUIERE_CORRECCION"

    corrected = client.put(
        f"/api/cierres-caja/{cierre_id}",
        json={"efectivo_real": 500.00, "comprobantes_reales": 300.00},
    )
    assert corrected.status_code == 200
    assert corrected.get_json()["data"]["estado"] == "PENDIENTE_REVISION"

    approved = client.post(
        f"/api/cierres-caja/{cierre_id}/revision",
        json={"accion": "APROBAR", "supervisor_id": "SUP-01"},
    )
    assert approved.get_json()["data"]["estado"] == "CERRADO"


def test_evitar_cierre_duplicado_por_caja_fecha_y_turno(client):
    assert client.post("/api/cierres-caja", json=_payload()).status_code == 201

    duplicate = client.post("/api/cierres-caja", json=_payload())

    assert duplicate.status_code == 409


def test_elimina_cierre_no_aprobado(client):
    created = client.post(
        "/api/cierres-caja", json=_payload(caja_id="CAJA-02")
    ).get_json()["data"]

    deleted = client.delete(f"/api/cierres-caja/{created['id']}")

    assert deleted.status_code == 204
    assert client.get(f"/api/cierres-caja/{created['id']}").status_code == 404

