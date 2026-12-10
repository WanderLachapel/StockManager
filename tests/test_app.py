import pytest
from app import app, crear_tabla, conectar


@pytest.fixture
def cliente(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(app.config, "TESTING", True)
    crear_tabla()

    with app.test_client() as cliente:
        yield cliente


def registrar_producto(cliente, nombre="Teclado", precio=1800, cantidad=10):
    return cliente.post("/registrar", data={
        "nombre": nombre,
        "precio": precio,
        "cantidad": cantidad
    }, follow_redirects=True)


def obtener_producto(id=1):
    conexion = conectar()
    producto = conexion.execute(
        "SELECT * FROM productos WHERE id = ?", (id,)
    ).fetchone()
    conexion.close()
    return producto


def test_registrar_producto(cliente):
    respuesta = registrar_producto(cliente)
    producto = obtener_producto()

    assert respuesta.status_code == 200
    assert producto["nombre"] == "Teclado"
    assert producto["precio"] == 1800
    assert producto["cantidad"] == 10


def test_listar_productos(cliente):
    registrar_producto(cliente)
    registrar_producto(cliente, "Mouse", 850, 15)

    respuesta = cliente.get("/")
    contenido = respuesta.get_data(as_text=True)

    assert respuesta.status_code == 200
    assert "Teclado" in contenido
    assert "Mouse" in contenido


def test_buscar_productos(cliente):
    registrar_producto(cliente)
    registrar_producto(cliente, "Mouse", 850, 15)

    respuesta = cliente.get("/?busqueda=Teclado")
    contenido = respuesta.get_data(as_text=True)

    assert "Teclado" in contenido
    assert "Mouse" not in contenido


def test_modificar_producto(cliente):
    registrar_producto(cliente)

    respuesta = cliente.post("/editar/1", data={
        "nombre": "Teclado Logitech",
        "precio": 2000
    }, follow_redirects=True)

    producto = obtener_producto()

    assert respuesta.status_code == 200
    assert producto["nombre"] == "Teclado Logitech"
    assert producto["precio"] == 2000
    assert producto["cantidad"] == 10


def test_eliminar_producto(cliente):
    registrar_producto(cliente)

    respuesta = cliente.post(
        "/eliminar/1", follow_redirects=True
    )

    assert respuesta.status_code == 200
    assert obtener_producto() is None


def test_entrada_inventario(cliente):
    registrar_producto(cliente)

    respuesta = cliente.post("/entrada/1", data={
        "cantidad": 5
    }, follow_redirects=True)

    assert respuesta.status_code == 200
    assert obtener_producto()["cantidad"] == 15


def test_salida_inventario(cliente):
    registrar_producto(cliente)

    respuesta = cliente.post("/salida/1", data={
        "cantidad": 3
    }, follow_redirects=True)

    assert respuesta.status_code == 200
    assert obtener_producto()["cantidad"] == 7


def test_bajo_stock(cliente):
    registrar_producto(cliente)
    registrar_producto(cliente, "Monitor", 8500, 5)

    respuesta = cliente.get("/?bajo_stock=1")
    contenido = respuesta.get_data(as_text=True)

    assert "Monitor" in contenido
    assert "Teclado" not in contenido
    assert "Bajo stock" in contenido


def test_validar_datos(cliente):
    registrar_producto(cliente, "   ", 500, 10)
    registrar_producto(cliente, "Mouse", -500, 10)
    registrar_producto(cliente, "Mouse", 500, -5)
    registrar_producto(cliente, "Mouse", 500, 2.5)

    assert obtener_producto() is None

    registrar_producto(cliente)

    respuesta = cliente.post("/salida/1", data={
        "cantidad": 100
    }, follow_redirects=True)

    assert "No hay suficiente cantidad disponible." in respuesta.get_data(as_text=True)
    assert obtener_producto()["cantidad"] == 10

    cliente.post("/entrada/1", data={
        "cantidad": 0
    }, follow_redirects=True)

    assert obtener_producto()["cantidad"] == 10


def test_valor_total_inventario(cliente):
    registrar_producto(cliente)
    registrar_producto(cliente, "Mouse", 850, 15)
    registrar_producto(cliente, "Monitor", 8500, 5)
    registrar_producto(cliente, "Bocina", 800, 10)
    registrar_producto(cliente, "Microfono", 500, 2)

    respuesta = cliente.get("/")
    contenido = respuesta.get_data(as_text=True)

    assert "RD$ 82,250.00" in contenido

    cliente.post("/entrada/4", data={
        "cantidad": 2
    }, follow_redirects=True)

    respuesta = cliente.get("/")
    assert "RD$ 83,850.00" in respuesta.get_data(as_text=True)

    cliente.post("/salida/4", data={
        "cantidad": 2
    }, follow_redirects=True)

    respuesta = cliente.get("/?bajo_stock=1")
    assert "RD$ 82,250.00" in respuesta.get_data(as_text=True)