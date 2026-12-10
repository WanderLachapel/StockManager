from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import math

app = Flask(__name__)
app.secret_key = "stockmanager-local"

DATABASE = "inventario.db"


def conectar_db():
    conexion = sqlite3.connect(DATABASE)
    conexion.row_factory = sqlite3.Row
    return conexion


def inicializar_db():
    conexion = conectar_db()
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL CHECK(precio >= 0),
            cantidad INTEGER NOT NULL CHECK(cantidad >= 0)
        )
    """)
    conexion.commit()
    conexion.close()


@app.route("/")
def inicio():
    busqueda = request.args.get("busqueda", "").strip()
    conexion = conectar_db()

    if busqueda:
        productos = conexion.execute(
            "SELECT * FROM productos WHERE nombre LIKE ?",
            ("%" + busqueda + "%",)
        ).fetchall()
    else:
        productos = conexion.execute(
            "SELECT * FROM productos"
        ).fetchall()

    conexion.close()

    return render_template(
        "index.html",
        productos=productos,
        busqueda=busqueda
    )


@app.route("/registrar", methods=["POST"])
def registrar():
    nombre = request.form.get("nombre", "").strip()

    try:
        precio = float(request.form["precio"])
        cantidad = int(request.form["cantidad"])
    except (ValueError, KeyError):
        flash("Los datos ingresados no son válidos.")
        return redirect(url_for("inicio"))

    if not nombre or not math.isfinite(precio) or precio < 0 or cantidad < 0:
        flash("Verifique los datos del producto.")
        return redirect(url_for("inicio"))

    conexion = conectar_db()
    conexion.execute(
        "INSERT INTO productos (nombre, precio, cantidad) VALUES (?, ?, ?)",
        (nombre, precio, cantidad)
    )
    conexion.commit()
    conexion.close()

    flash("Producto registrado correctamente.")
    return redirect(url_for("inicio"))


if __name__ == "__main__":
    inicializar_db()
    app.run(debug=True)