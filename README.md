# Lab 7 - Servicio REST de cierre de caja

Implementación mínima del proceso de **cierre de caja** descrito en el análisis de procesos de Little Caesars. El proyecto registra el conteo del cajero, compara montos reales y esperados, exige sustento para cualquier diferencia y permite que un supervisor apruebe el cierre o solicite una corrección.

## Alcance y reglas de negocio

El bounded context es **Gestión de Caja** y se implementa como un monolito modular con Flask, SQLAlchemy y SQLite.

1. Solo puede existir un cierre por caja, fecha y turno.
2. La diferencia se calcula como `total real - total esperado`.
3. Si la diferencia no es cero, se requieren `justificacion` y `evidencia_url`.
4. Un cierre nuevo queda en `PENDIENTE_REVISION`.
5. El supervisor puede `APROBAR` o `SOLICITAR_CORRECCION`.
6. Un cierre aprobado pasa a `CERRADO` y ya no puede modificarse ni eliminarse.

Flujo simplificado:

```mermaid
flowchart LR
    A[Contar efectivo y comprobantes] --> B[Registrar montos]
    B --> C{¿Diferencia?}
    C -- Sí --> D[Adjuntar justificación y evidencia]
    C -- No --> E[Solicitar revisión]
    D --> E
    E --> F{Decisión del supervisor}
    F -- Solicitar corrección --> G[Corregir conteo]
    G --> E
    F -- Aprobar --> H[Cierre registrado]
```

## Arquitectura

```mermaid
flowchart TB
    P[Presentación: controladores REST] --> A[Aplicación: CierreCajaService]
    A --> D[Dominio: CierreCaja y reglas]
    A --> R[CierreCajaRepository]
    I[Infraestructura: SqlAlchemyCierreCajaRepository] -. implementa .-> R
    I --> DB[(SQLite)]
```

La organización respeta las dependencias de Arquitectura Limpia:

```text
src/cierre_caja/
├── presentation/       # Endpoints Flask
├── application/        # Casos de uso y coordinación
├── domain/             # Entidad, reglas e interfaz de repositorio
└── infrastructure/     # SQLAlchemy y SQLite
```

Los diagramas UML editables están en [docs/arquitectura.puml](docs/arquitectura.puml) y [docs/modelo-dominio.puml](docs/modelo-dominio.puml). El contrato está en [docs/openapi.yaml](docs/openapi.yaml).

## Endpoints

| Método | Ruta | Caso de uso |
|---|---|---|
| GET | `/api/salud` | Comprobar disponibilidad |
| POST | `/api/cierres-caja` | Registrar conteo y solicitar revisión |
| GET | `/api/cierres-caja` | Listar cierres |
| GET | `/api/cierres-caja/{id}` | Consultar un cierre |
| PUT | `/api/cierres-caja/{id}` | Corregir un cierre observado |
| POST | `/api/cierres-caja/{id}/revision` | Aprobar o solicitar corrección |
| DELETE | `/api/cierres-caja/{id}` | Eliminar un cierre no aprobado |

Ejemplo de creación:

```json
{
  "caja_id": "CAJA-01",
  "cajero_id": "CAJERO-01",
  "fecha_turno": "2026-07-21",
  "turno": "NOCHE",
  "efectivo_esperado": 500,
  "comprobantes_esperados": 300,
  "efectivo_real": 490,
  "comprobantes_reales": 300,
  "justificacion": "Faltante pendiente de verificación",
  "evidencia_url": "https://ejemplo.local/evidencias/arqueo-01.jpg"
}
```

Ejemplo de aprobación:

```json
{
  "accion": "APROBAR",
  "supervisor_id": "SUP-01",
  "comentario": "Conteo y evidencia verificados"
}
```

## Ejecución

Desde PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
```

La API queda en `http://127.0.0.1:5000`. SQLite se crea automáticamente en `instance/cierre_caja.db`.

## Pruebas BDD

Pruebas automatizadas:

```powershell
pytest -q
```

Postman:

1. Importar `Pruebas de API/Cierre_de_Caja.postman_collection.json`.
2. Importar `Pruebas de API/Local.postman_environment.json`.
3. Iniciar la API y ejecutar la colección completa en orden.

La colección documenta cada escenario con `GIVEN`, `WHEN` y `THEN`, y cubre registro correcto, rechazo de un descuadre sin sustento, solicitud de corrección, reenvío y aprobación final.

## Relación con BPM/Bonita

Bonita conserva las tareas humanas **contar**, **revisar**, **corregir** y **aprobar**. Los conectores REST llaman a esta API para registrar el conteo y persistir cada decisión. Esta separación deja las decisiones humanas en el proceso BPM y las reglas determinísticas en el servicio.
