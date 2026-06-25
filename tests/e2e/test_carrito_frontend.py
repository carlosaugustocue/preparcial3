import os
import re

from playwright.sync_api import Page, expect

FRONTEND_BASE_URL = os.environ.get("FRONTEND_BASE_URL", "http://localhost:4200")


def test_agregar_producto_actualiza_total_carrito(page: Page):
    page.goto(f"{FRONTEND_BASE_URL}/carrito")

    page.get_by_test_id("input-nombre-producto").fill("Monitor")
    page.get_by_test_id("input-precio-producto").fill("1500000")
    page.get_by_test_id("input-cantidad-producto").fill("1")

    page.get_by_test_id("btn-agregar-producto").click()

    total = page.get_by_test_id("total-carrito")
    expect(total).to_contain_text(re.compile(r"1\.500\.000"))
