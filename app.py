from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = "stockmanager"

LIMITE_BAJO_STOCK = 5


def conectar():
    conexion = sqlite3.connect("inventario.db")
    conexion.row_factory = sqlite3.Row
    return conexion


def crear_tabla():
    conexion = conectar()
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            precio REAL NOT NULL,
            cantidad INTEGER NOT NULL
        )
    """)
    conexion.commit()
    conexion.close()


@app.route("/")
def index():
    busqueda = request.args.get("busqueda", "")
    bajo_stock = request.args.get("bajo_stock", "") == "1"

    conexion = conectar()

    if bajo_stock and busqueda:
        productos = conexion.execute(
            "SELECT * FROM productos WHERE cantidad <= ? AND nombre LIKE ?",
            (LIMITE_BAJO_STOCK, "%" + busqueda + "%")
        ).fetchall()

    elif bajo_stock:
        productos = conexion.execute(
            "SELECT * FROM productos WHERE cantidad <= ?",
            (LIMITE_BAJO_STOCK,)
        ).fetchall()

    elif busqueda:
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
        busqueda=busqueda,
        bajo_stock=bajo_stock,
        limite_bajo_stock=LIMITE_BAJO_STOCK
    )


@app.route("/registrar", methods=["POST"])
def registrar():
    nombre = request.form["nombre"].strip()

    try:
        precio = float(request.form["precio"])
        cantidad = int(request.form["cantidad"])

        if not nombre or precio < 0 or cantidad < 0:
            raise ValueError

    except ValueError:
        flash("Los datos ingresados no son validos.")
        return redirect(url_for("index"))

    conexion = conectar()
    conexion.execute(
        "INSERT INTO productos (nombre, precio, cantidad) VALUES (?, ?, ?)",
        (nombre, precio, cantidad)
    )
    conexion.commit()
    conexion.close()

    flash("Producto registrado correctamente.")
    return redirect(url_for("index"))


@app.route("/editar/<int:id>", methods=["GET", "POST"])
def editar(id):
    conexion = conectar()

    producto = conexion.execute(
        "SELECT * FROM productos WHERE id = ?", (id,)
    ).fetchone()

    if producto is None:
        conexion.close()
        flash("Producto no encontrado.")
        return redirect(url_for("index"))

    if request.method == "POST":
        nombre = request.form["nombre"].strip()

        try:
            precio = float(request.form["precio"])

            if not nombre or precio < 0:
                raise ValueError

        except ValueError:
            conexion.close()
            flash("Los datos ingresados no son validos.")
            return redirect(url_for("editar", id=id))

        conexion.execute(
            "UPDATE productos SET nombre = ?, precio = ? WHERE id = ?",
            (nombre, precio, id)
        )
        conexion.commit()
        conexion.close()

        flash("Producto actualizado correctamente.")
        return redirect(url_for("index"))

    conexion.close()
    return render_template("editar.html", producto=producto)


@app.route("/eliminar/<int:id>", methods=["POST"])
def eliminar(id):
    conexion = conectar()

    resultado = conexion.execute(
        "DELETE FROM productos WHERE id = ?", (id,)
    )

    conexion.commit()
    eliminado = resultado.rowcount
    conexion.close()

    if eliminado:
        flash("Producto eliminado correctamente.")
    else:
        flash("Producto no encontrado.")

    return redirect(url_for("index"))


@app.route("/entrada/<int:id>", methods=["GET", "POST"])
def entrada(id):
    conexion = conectar()

    producto = conexion.execute(
        "SELECT * FROM productos WHERE id = ?", (id,)
    ).fetchone()

    if producto is None:
        conexion.close()
        flash("Producto no encontrado.")
        return redirect(url_for("index"))

    if request.method == "POST":
        try:
            cantidad = int(request.form["cantidad"])

            if cantidad <= 0:
                raise ValueError

        except ValueError:
            conexion.close()
            flash("La cantidad debe ser un numero entero mayor que cero.")
            return redirect(url_for("entrada", id=id))

        conexion.execute(
            "UPDATE productos SET cantidad = cantidad + ? WHERE id = ?",
            (cantidad, id)
        )
        conexion.commit()
        conexion.close()

        flash("Entrada de inventario registrada correctamente.")
        return redirect(url_for("index"))

    conexion.close()
    return render_template("entrada.html", producto=producto)


@app.route("/salida/<int:id>", methods=["GET", "POST"])
def salida(id):
    conexion = conectar()

    producto = conexion.execute(
        "SELECT * FROM productos WHERE id = ?", (id,)
    ).fetchone()

    if producto is None:
        conexion.close()
        flash("Producto no encontrado.")
        return redirect(url_for("index"))

    if request.method == "POST":
        try:
            cantidad = int(request.form["cantidad"])

            if cantidad <= 0:
                raise ValueError

        except ValueError:
            conexion.close()
            flash("La cantidad debe ser un numero entero mayor que cero.")
            return redirect(url_for("salida", id=id))

        resultado = conexion.execute(
            "UPDATE productos SET cantidad = cantidad - ? WHERE id = ? AND cantidad >= ?",
            (cantidad, id, cantidad)
        )

        if resultado.rowcount == 0:
            conexion.close()
            flash("No hay suficiente cantidad disponible.")
            return redirect(url_for("salida", id=id))

        conexion.commit()
        conexion.close()

        flash("Salida de inventario registrada correctamente.")
        return redirect(url_for("index"))

    conexion.close()
    return render_template("salida.html", producto=producto)


if __name__ == "__main__":
    crear_tabla()
    app.run(debug=True)