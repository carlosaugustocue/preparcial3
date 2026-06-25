from src.database.models import CarritoDB
from src.database.repositorio import CarritoRepositorio


def test_agregar_item_persiste_en_base_de_datos(db_session):
    repo = CarritoRepositorio(db_session)

    item = repo.agregar_item(
        sesion_id="sesion-integracion-1",
        nombre="Teclado Mecanico",
        precio=250000.0,
        cantidad=2,
    )

    assert item.id is not None

    carrito_db = (
        db_session.query(CarritoDB)
        .filter(CarritoDB.sesion_id == "sesion-integracion-1")
        .first()
    )

    assert carrito_db is not None
    assert len(carrito_db.items) == 1
    assert carrito_db.items[0].nombre == "Teclado Mecanico"
    assert carrito_db.items[0].precio == 250000.0
    assert carrito_db.items[0].cantidad == 2


def test_agregar_multiples_items_al_mismo_carrito(db_session):
    repo = CarritoRepositorio(db_session)

    repo.agregar_item("sesion-integracion-2", "Mouse", 80000.0, 1)
    repo.agregar_item("sesion-integracion-2", "Audifonos", 120000.0, 1)

    carrito_db = (
        db_session.query(CarritoDB)
        .filter(CarritoDB.sesion_id == "sesion-integracion-2")
        .first()
    )

    assert carrito_db is not None
    assert len(carrito_db.items) == 2
    nombres = {item.nombre for item in carrito_db.items}
    assert nombres == {"Mouse", "Audifonos"}
