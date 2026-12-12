import os
import sqlite3

from flask import Flask, flash, redirect, render_template, request, url_for

from database import get_connection, init_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-clave-cambiar-en-produccion")
init_db()

POSICIONES = ("POR", "DEF", "MED", "DEL")
ESTADOS = ("Disponible", "Lesionado", "Sancionado")


@app.route("/")
def index():
    conn = get_connection()
    jugadores = conn.execute("SELECT * FROM players ORDER BY dorsal").fetchall()
    conn.close()

    resumen = {
        "total": len(jugadores),
        "goles": sum(j["goles"] for j in jugadores),
        "disponibles": sum(1 for j in jugadores if j["estado"] == "Disponible"),
        "goleador": max(jugadores, key=lambda j: j["goles"]) if jugadores else None,
    }
    return render_template(
        "index.html",
        jugadores=jugadores,
        resumen=resumen,
        posiciones=POSICIONES,
        estados=ESTADOS,
    )


def error_fichaje(mensaje):
    flash(mensaje, "error")
    return redirect(url_for("index", _anchor="fichar"))


@app.route("/fichar", methods=["POST"])
def fichar():
    nombre = request.form.get("nombre", "").strip()
    posicion = request.form.get("posicion", "")
    estado = request.form.get("estado", "Disponible")

    try:
        dorsal = int(request.form.get("dorsal", "").strip())
    except ValueError:
        dorsal = 0

    if not nombre or len(nombre) > 40:
        return error_fichaje("Escribe un nombre de máximo 40 caracteres.")
    if not 1 <= dorsal <= 99:
        return error_fichaje("El dorsal debe ser un número entre 1 y 99.")
    if posicion not in POSICIONES:
        return error_fichaje("Elige una posición válida.")
    if estado not in ESTADOS:
        return error_fichaje("Elige un estado válido.")

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO players (nombre, dorsal, posicion, estado) VALUES (?, ?, ?, ?)",
            (nombre, dorsal, posicion, estado),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return error_fichaje(f"El dorsal {dorsal} ya lo tiene otro jugador.")
    finally:
        conn.close()

    flash(f"{nombre} fichado con el dorsal {dorsal}.", "ok")
    return redirect(url_for("index", _anchor="plantilla"))


if __name__ == "__main__":
    app.run(debug=True)