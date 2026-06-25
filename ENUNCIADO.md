# Requisitos de finalización

**Apertura:** domingo, 21 de junio de 2026, 00:00

## Preparcial: Pruebas de Integración, Sistema y E2E

Pruebas de Software — Ingeniería de Software, Semestre V
Corporación Universitaria Empresarial Alexander von Humboldt

Este preparcial tiene como objetivo evaluar la capacidad práctica para implementar la mitad superior de la pirámide de pruebas. Partiendo de un código base funcional del dominio del Carrito de Compras de TiendaUV, usted deberá configurar el entorno de contenedores, implementar las pruebas de integración con una base de datos real, diseñar pruebas de sistema y automatizar un flujo End-to-End (E2E) en el frontend.

## 1. Código Base Proporcionado

Asuma que el siguiente código de la capa de persistencia y la API ya está implementado y validado mediante pruebas unitarias. Usted debe utilizar este código como base para sus pruebas.

### src/database/models.py

```python
from datetime import datetime
from sqlalchemy import String, Float, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class CarritoDB(Base):
    __tablename__ = "carritos"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    sesion_id: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    descuento_tipo: Mapped[str | None] = mapped_column(String(20), nullable=True)
    descuento_valor: Mapped[float] = mapped_column(Float, default=0.0)
    items: Mapped[list["ItemCarritoDB"]] = relationship("ItemCarritoDB", back_populates="carrito", cascade="all, delete-orphan")

class ItemCarritoDB(Base):
    __tablename__ = "items_carrito"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    carrito_id: Mapped[int] = mapped_column(Integer, ForeignKey("carritos.id", ondelete="CASCADE"), nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    precio: Mapped[float] = mapped_column(Float, nullable=False)
    cantidad: Mapped[int] = mapped_column(Integer, nullable=False)
    carrito: Mapped["CarritoDB"] = relationship("CarritoDB", back_populates="items")
```

### src/carrito/api.py (Fragmento)

```python
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from src.database.config import get_db
from src.database.repositorio import CarritoRepositorio
from pydantic import BaseModel

app = FastAPI()

class ProductoInput(BaseModel):
    nombre: str
    precio: float
    cantidad: int

@app.post("/carrito/{sesion_id}/productos", status_code=201)
def agregar_producto(sesion_id: str, producto: ProductoInput, db: Session = Depends(get_db)):
    repo = CarritoRepositorio(db)
    item = repo.agregar_item(sesion_id, producto.nombre, producto.precio, producto.cantidad)
    return {"mensaje": "Producto agregado", "item_id": item.id}

@app.get("/carrito/{sesion_id}", status_code=200)
def obtener_carrito(sesion_id: str, db: Session = Depends(get_db)):
    repo = CarritoRepositorio(db)
    total = repo.calcular_total(sesion_id)
    return {"sesion_id": sesion_id, "total": total}
```

## 2. Requerimiento 1: Contenerización (25%)

Para poder probar el sistema con una base de datos idéntica a la de producción, necesitamos contenerizar la aplicación.

**Tareas a realizar:**

- Escriba un Dockerfile optimizado para producción que instale las dependencias usando uv y exponga el puerto 8000.
- Escriba un Dockerfile.test que instale todas las dependencias (incluyendo desarrollo) y cuyo comando por defecto sea ejecutar pytest.
- Escriba un archivo docker-compose.test.yml que levante:
  - Un servicio `db-test` usando `postgres:16-alpine` con los datos montados en memoria (tmpfs).
  - Un servicio `api-test` que dependa de la base de datos y se conecte a ella mediante variables de entorno.

> **Nota:** No es necesario implementar el contenedor del frontend en este YAML para este requerimiento, concéntrese en el backend y la base de datos.

## 3. Requerimiento 2: Pruebas de Integración con TestContainers (25%)

Debe garantizar que el repositorio y la API se comunican correctamente con una base de datos PostgreSQL real.

**Sobre el patrón de Rollback:** En el repositorio de clase (carrito-compras), la estrategia para mantener la base de datos limpia entre pruebas consiste en utilizar un patrón de "rollback". Esto significa que cada prueba abre una transacción que, sin importar si la prueba pasa o falla, se deshace (rollback) al finalizar. La idea es que usted implemente este mismo mecanismo mediante fixtures en su configuración de pytest.

**Tareas a realizar:**

- Diseñe el archivo `tests/conftest.py` configurando los fixtures necesarios para usar TestContainers. Implemente la lógica de rollback mencionada anteriormente para la sesión de la base de datos.
- Escriba una prueba de integración para el repositorio (`test_repositorio_db.py`) que verifique que al llamar a `agregar_item`, los datos persisten físicamente en la base de datos verificando el objeto `CarritoDB` resultante.
- Escriba una prueba de integración para la API (`test_api_integracion.py`) que realice una petición POST al endpoint `/carrito/{sesion_id}/productos` utilizando TestClient con los overrides de dependencias adecuados, y valide que la respuesta HTTP es correcta y el dato existe en PostgreSQL.

## 4. Requerimiento 3: Pruebas de Sistema (25%)

El sistema completo debe ser probado desde la perspectiva de un cliente externo, enviando peticiones HTTP reales a la API desplegada en Docker.

**Tareas a realizar:**

- Escriba un archivo `tests/system/test_sistema_e2e.py` que utilice la librería httpx.
- Implemente un flujo de negocio completo (escenario E2E a nivel de API) donde un usuario virtual:
  - Agrega dos productos diferentes a un carrito específico.
  - Consulta el estado del carrito con una petición GET.
  - Valida que el total calculado en la respuesta de la API corresponde a la suma matemática esperada de los productos ingresados.

## 5. Requerimiento 4: Pruebas E2E de Frontend (25%)

Asuma que existe un frontend en Angular corriendo en `http://localhost:4200` (o proxiado adecuadamente en sus contenedores). La interfaz cuenta con los siguientes elementos identificables mediante atributos `data-testid`:

- `input-nombre-producto`
- `input-precio-producto`
- `input-cantidad-producto`
- `btn-agregar-producto`
- `total-carrito`

**Tareas a realizar:**

Seleccione la herramienta (Playwright, Cypress o Selenium) y el lenguaje de programación de su preferencia (Python, TypeScript, JavaScript, etc.). Implemente un script de prueba que automatice el siguiente flujo en el navegador:

1. Navegue a la ruta raíz `/carrito`.
2. Llene los campos del formulario con: Nombre="Monitor", Precio="1500000", Cantidad="1".
3. Haga clic en el botón de agregar.
4. Espere (utilizando las mecánicas de espera implícitas o dinámicas de la herramienta elegida) y afirme (assert) que el elemento `total-carrito` contenga el texto "1.500.000".

## Entregables

Debe entregar un repositorio o carpeta comprimida que contenga estrictamente la siguiente estructura de archivos:

- Archivos de configuración de Docker (`Dockerfile`, `Dockerfile.test`, `docker-compose.test.yml`).
- Archivo de configuración de fixtures (`tests/conftest.py`).
- Archivos de pruebas de integración (`tests/integration/test_repositorio_db.py` y `tests/integration/test_api_integracion.py`).
- Archivo de pruebas de sistema (`tests/system/test_sistema_e2e.py`).
- Script de prueba E2E de frontend en la carpeta `tests/e2e/` (con la extensión correspondiente al lenguaje de programación que haya elegido).

---

## Agregar entrega

| Campo | Valor |
|---|---|
| Estado de la entrega | Todavía no se han realizado envíos |
| Estado de la calificación | Sin calificar |
| Última modificación | - |
| Comentarios de la entrega | Comentarios (0) |
