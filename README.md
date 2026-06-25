# Preparcial: Pruebas de Integración, Sistema y E2E — TiendaUV Carrito

Pruebas de Software — Ingeniería de Software, Semestre V
Corporación Universitaria Empresarial Alexander von Humboldt

## Estructura del proyecto

```
.
├── Dockerfile                 # Imagen de produccion (uv, puerto 8000)
├── Dockerfile.test            # Imagen de pruebas (deps dev + pytest)
├── docker-compose.test.yml    # db-test (postgres:16-alpine, tmpfs) + api-test
├── pyproject.toml
├── src/
│   ├── database/
│   │   ├── models.py          # CarritoDB, ItemCarritoDB (SQLAlchemy)
│   │   ├── config.py          # engine, SessionLocal, get_db
│   │   └── repositorio.py     # CarritoRepositorio
│   └── carrito/
│       └── api.py             # FastAPI app
└── tests/
    ├── conftest.py            # Fixtures: TestContainers/DATABASE_URL + rollback
    ├── integration/
    │   ├── test_repositorio_db.py
    │   └── test_api_integracion.py
    ├── system/
    │   └── test_sistema_e2e.py    # httpx contra la API desplegada
    └── e2e/
        └── test_carrito_frontend.py  # Playwright contra el frontend Angular
```

## Requerimiento 1 — Contenerización

Construye y corre el backend (producción):

```bash
docker build -t tiendauv-carrito .
docker run -p 8000:8000 -e DATABASE_URL=postgresql+psycopg2://postgres:postgres@<host>:5432/tiendauv tiendauv-carrito
```

Levanta `db-test` + `api-test` y ejecuta las pruebas de integración dentro de Docker:

```bash
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit
docker compose -f docker-compose.test.yml down -v
```

`api-test` espera a que `db-test` esté `healthy` y corre `pytest tests/integration`, conectándose a Postgres real vía la variable `DATABASE_URL`.

## Requerimiento 2 — Pruebas de integración

`tests/conftest.py` expone:

- `db_engine`: si `DATABASE_URL` está definida (caso `docker-compose`, apunta a `db-test`) se conecta directo; si no, levanta un Postgres efímero con **TestContainers** para correr local sin Docker Compose.
- `db_session`: abre una conexión + transacción externa por prueba con un *savepoint* anidado, y hace **rollback** al finalizar sin importar el resultado de la prueba — la base queda limpia entre tests.
- `client`: `TestClient` de FastAPI con `app.dependency_overrides[get_db]` apuntando a la sesión transaccional de la prueba.

Correr localmente (requiere Docker disponible para TestContainers):

```bash
pip install -e ".[dev]"
pytest tests/integration -v
```

## Requerimiento 3 — Pruebas de sistema

`tests/system/test_sistema_e2e.py` usa `httpx` para hablar con la API ya desplegada (por defecto `http://localhost:8000`, configurable con `API_BASE_URL`). Simula un cliente externo: agrega dos productos, consulta el carrito por `GET` y valida que el total coincide con la suma esperada.

```bash
# con la API corriendo (docker run o uvicorn local)
API_BASE_URL=http://localhost:8000 pytest tests/system -v
```

## Requerimiento 4 — E2E de frontend

`tests/e2e/test_carrito_frontend.py` usa **Playwright** (Python) contra el frontend Angular en `http://localhost:4200` (configurable con `FRONTEND_BASE_URL`). Llena el formulario de `/carrito` con Nombre="Monitor", Precio="1500000", Cantidad="1", hace clic en agregar y verifica que `total-carrito` contenga "1.500.000".

```bash
playwright install chromium
FRONTEND_BASE_URL=http://localhost:4200 pytest tests/e2e -v
```

## Resultado de la última corrida verificada

```bash
docker compose -f docker-compose.test.yml up --build --abort-on-container-exit
```

```
tests/integration/test_api_integracion.py::test_post_agregar_producto_responde_201_y_persiste_en_postgres PASSED
tests/integration/test_api_integracion.py::test_get_carrito_devuelve_total_correcto PASSED
tests/integration/test_repositorio_db.py::test_agregar_item_persiste_en_base_de_datos PASSED
tests/integration/test_repositorio_db.py::test_agregar_multiples_items_al_mismo_carrito PASSED

4 passed in 0.72s
```
