import os
import sqlite3

from flask import Flask, flash, redirect, render_template, request, url_for

from database import get_connection, init_db

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-clave-cambiar-en-produccion")
init_db()

POSICIONES = ("POR", "DEF", "MED", "DEL")
ESTADOS = ("Disponible", "Lesionado", "Sancionado")

# Los nombres de columna no pueden ir como parámetro (?), así que solo
# permitimos estas opciones fijas y nunca texto que venga del usuario.
ORDENES = {
    "dorsal": "dorsal ASC",
    "goles": "goles DESC, nombre ASC",
    "asistencias": "asistencias DESC, nombre ASC",
    "nombre": "nombre COLLATE NOCASE ASC",
}
ORDEN_ETIQUETAS = {
    "dorsal": "Dorsal",
    "goles": "Más goles",
    "asistencias": "Más asistencias",
    "nombre": "Nombre A-Z",
}


@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    pos = request.args.get("pos", "")
    orden = request.args.get("orden", "dorsal")
    if orden not in ORDENES:
        orden = "dorsal"
    if pos not in POSICIONES:
        pos = ""

    consulta = "SELECT * FROM players WHERE 1 = 1"
    parametros = []
    if q:
        consulta += " AND nombre LIKE ?"
        parametros.append(f"%{q}%")
    if pos:
        consulta += " AND posicion = ?"
        parametros.append(pos)
    consulta += f" ORDER BY {ORDENES[orden]}"

    conn = get_connection()
    jugadores = conn.execute(consulta, parametros).fetchall()

    # El resumen y el top son de TODA la plantilla, no dependen del filtro
    stats = conn.execute(
        "SELECT COUNT(*) AS total, "
        "COALESCE(SUM(goles), 0) AS goles, "
        "COALESCE(SUM(estado = 'Disponible'), 0) AS disponibles "
        "FROM players"
    ).fetchone()
    goleador = conn.execute(
        "SELECT nombre, goles FROM players ORDER BY goles DESC, asistencias DESC LIMIT 1"
    ).fetchone()
    top = conn.execute(
        "SELECT nombre, dorsal, posicion, goles FROM players "
        "WHERE goles > 0 ORDER BY goles DESC, asistencias DESC LIMIT 3"
    ).fetchall()
    conn.close()

    resumen = {
        "total": stats["total"],
        "goles": stats["goles"],
        "disponibles": stats["disponibles"],
        "goleador": goleador,
    }
    return render_template(
        "index.html",
        jugadores=jugadores,
        resumen=resumen,
        top=top,
        posiciones=POSICIONES,
        estados=ESTADOS,
        ordenes=ORDEN_ETIQUETAS,
        filtros={"q": q, "pos": pos, "orden": orden},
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