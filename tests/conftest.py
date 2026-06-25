import os

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from src.database.models import Base


@pytest.fixture(scope="session")
def db_engine():
    """Usa DATABASE_URL (servicio db-test de docker-compose) cuando esta definida;
    si no, levanta un contenedor Postgres efimero via TestContainers para correr
    las pruebas localmente sin depender de docker-compose."""
    database_url = os.environ.get("DATABASE_URL")

    if database_url:
        engine = create_engine(database_url)
        Base.metadata.create_all(engine)
        yield engine
        engine.dispose()
        return

    from testcontainers.postgres import PostgresContainer

    with PostgresContainer("postgres:16-alpine") as container:
        url = container.get_connection_url().replace(
            "postgresql://", "postgresql+psycopg2://"
        )
        engine = create_engine(url)
        Base.metadata.create_all(engine)
        yield engine
        engine.dispose()


@pytest.fixture
def db_session(db_engine):
    """Abre una conexion + transaccion externa por prueba y hace rollback al final,
    dejando la base de datos limpia sin importar si la prueba pasa o falla."""
    connection = db_engine.connect()
    transaction = connection.begin()

    SessionFactory = sessionmaker(bind=connection)
    session = SessionFactory()

    nested = connection.begin_nested()

    @event.listens_for(session, "after_transaction_end")
    def restart_savepoint(sess, trans):
        nonlocal nested
        if not nested.is_active:
            nested = connection.begin_nested()

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session):
    from fastapi.testclient import TestClient

    from src.carrito.api import app
    from src.database.config import get_db

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
