from src.database.models import CarritoDB


def test_post_agregar_producto_responde_201_y_persiste_en_postgres(client, db_session):
    payload = {"nombre": "Monitor", "precio": 1500000.0, "cantidad": 1}

    response = client.post("/carrito/sesion-api-1/productos", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["mensaje"] == "Producto agregado"
    assert "item_id" in data

    carrito_db = (
        db_session.query(CarritoDB)
        .filter(CarritoDB.sesion_id == "sesion-api-1")
        .first()
    )

    assert carrito_db is not None
    assert len(carrito_db.items) == 1
    assert carrito_db.items[0].nombre == "Monitor"
    assert carrito_db.items[0].precio == 1500000.0


def test_get_carrito_devuelve_total_correcto(client):
    client.post(
        "/carrito/sesion-api-2/productos",
        json={"nombre": "Mouse", "precio": 80000.0, "cantidad": 2},
    )

    response = client.get("/carrito/sesion-api-2")

    assert response.status_code == 200
    data = response.json()
    assert data["sesion_id"] == "sesion-api-2"
    assert data["total"] == 160000.0
