import os

import httpx
import pytest

API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000")


@pytest.fixture
def http_client():
    with httpx.Client(base_url=API_BASE_URL, timeout=10.0) as client:
        yield client


def test_flujo_completo_agregar_productos_y_validar_total(http_client):
    sesion_id = "sesion-sistema-e2e-1"

    producto_1 = {"nombre": "Teclado Mecanico", "precio": 250000.0, "cantidad": 1}
    producto_2 = {"nombre": "Mouse Inalambrico", "precio": 90000.0, "cantidad": 2}

    respuesta_1 = http_client.post(
        f"/carrito/{sesion_id}/productos", json=producto_1
    )
    assert respuesta_1.status_code == 201

    respuesta_2 = http_client.post(
        f"/carrito/{sesion_id}/productos", json=producto_2
    )
    assert respuesta_2.status_code == 201

    respuesta_carrito = http_client.get(f"/carrito/{sesion_id}")
    assert respuesta_carrito.status_code == 200

    data = respuesta_carrito.json()
    total_esperado = (
        producto_1["precio"] * producto_1["cantidad"]
        + producto_2["precio"] * producto_2["cantidad"]
    )

    assert data["sesion_id"] == sesion_id
    assert data["total"] == total_esperado
