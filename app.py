import os
import sqlite3

from flask import (
    Flask,
    Response,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    stream_with_context,
    url_for,
)

from alineacion import (
    FORMACIONES,
    asignar_jugador,
    construir_estado,
    guardar_formacion,
    quitar_puesto,
)
from asistente import construir_contexto, preparar_mensajes, responder
from database import get_connection, init_db
from valoracion import calcular_valoracion, nivel_carta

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
TIPOS_ESTADISTICA = {"gol": "goles", "asistencia": "asistencias"}
MENSAJES_ESTADISTICA = {
    "gol": "Gol de {nombre}.",
    "asistencia": "Asistencia de {nombre}.",
}


# ---------- Utilidades ----------
def leer_entero(texto, minimo, maximo):
    try:
        valor = int(texto.strip())
    except ValueError:
        return None
    return valor if minimo <= valor <= maximo else None


def validar_jugador(form, con_estadisticas=False):
    """Devuelve (datos, None) si todo está bien, o (None, mensaje_de_error)."""
    nombre = form.get("nombre", "").strip()
    posicion = form.get("posicion", "")
    estado = form.get("estado", "Disponible")
    dorsal = leer_entero(form.get("dorsal", ""), 1, 99)

    if not nombre or len(nombre) > 40:
        return None, "Escribe un nombre de máximo 40 caracteres."
    if dorsal is None:
        return None, "El dorsal debe ser un número entre 1 y 99."
    if posicion not in POSICIONES:
        return None, "Elige una posición válida."
    if estado not in ESTADOS:
        return None, "Elige un estado válido."

    datos = {"nombre": nombre, "dorsal": dorsal, "posicion": posicion, "estado": estado}

    if con_estadisticas:
        goles = leer_entero(form.get("goles", ""), 0, 999)
        asistencias = leer_entero(form.get("asistencias", ""), 0, 999)
        if goles is None or asistencias is None:
            return None, "Goles y asistencias deben ser números entre 0 y 999."
        datos["goles"] = goles
        datos["asistencias"] = asistencias

    return datos, None


def obtener_jugador(player_id):
    conn = get_connection()
    jugador = conn.execute("SELECT * FROM players WHERE id = ?", (player_id,)).fetchone()
    conn.close()
    if jugador is None:
        abort(404)
    return jugador


def con_valoracion(fila):
    """Convierte una fila de la base de datos en un diccionario con valoración y nivel."""
    ovr = calcular_valoracion(fila["goles"], fila["asistencias"])
    return {**dict(fila), "ovr": ovr, "nivel": nivel_carta(ovr)}


def volver(ancla):
    """Regresa a la página donde estaba el usuario (con sus filtros) y baja a un punto."""
    destino = request.form.get("next", "")
    # Solo aceptamos rutas internas para evitar redirecciones a otros sitios
    if destino.startswith("/") and not destino.startswith(("//", "/\\")):
        return redirect(destino.split("#")[0] + "#" + ancla)
    return redirect(url_for("index", _anchor=ancla))


# ---------- Página principal ----------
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

    # El resumen, el top, las estadísticas y la alineación son de TODA la plantilla
    todos = conn.execute("SELECT * FROM players ORDER BY dorsal").fetchall()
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
    alineacion = construir_estado(conn)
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
        cartas=[con_valoracion(j) for j in jugadores],
        datos=[con_valoracion(j) for j in todos],
        alineacion=alineacion,
        resumen=resumen,
        top=top,
        posiciones=POSICIONES,
        estados=ESTADOS,
        ordenes=ORDEN_ETIQUETAS,
        filtros={"q": q, "pos": pos, "orden": orden},
    )


# ---------- Create: fichar ----------
def error_fichaje(mensaje):
    flash(mensaje, "error")
    return redirect(url_for("index", _anchor="fichar"))


@app.route("/fichar", methods=["POST"])
def fichar():
    datos, error = validar_jugador(request.form)
    if error:
        return error_fichaje(error)

    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO players (nombre, dorsal, posicion, estado) "
            "VALUES (:nombre, :dorsal, :posicion, :estado)",
            datos,
        )
        conn.commit()
    except sqlite3.IntegrityError:
        return error_fichaje(f"El dorsal {datos['dorsal']} ya lo tiene otro jugador.")
    finally:
        conn.close()

    flash(f"{datos['nombre']} fichado con el dorsal {datos['dorsal']}.", "ok")
    return redirect(url_for("index", _anchor="plantilla"))


# ---------- Update: +1 gol / +1 asistencia ----------
@app.route("/jugador/<int:player_id>/sumar/<tipo>", methods=["POST"])
def sumar(player_id, tipo):
    if tipo not in TIPOS_ESTADISTICA:
        abort(404)
    jugador = obtener_jugador(player_id)
    columna = TIPOS_ESTADISTICA[tipo]  # viene de nuestro diccionario, no del usuario

    conn = get_connection()
    conn.execute(f"UPDATE players SET {columna} = {columna} + 1 WHERE id = ?", (player_id,))
    conn.commit()
    conn.close()

    flash(MENSAJES_ESTADISTICA[tipo].format(nombre=jugador["nombre"]), "ok")
    return volver(f"jugador-{player_id}")


# ---------- Update: editar jugador ----------
@app.route("/jugador/<int:player_id>/editar")
def editar_form(player_id):
    jugador = obtener_jugador(player_id)
    return render_template(
        "editar.html", jugador=jugador, posiciones=POSICIONES, estados=ESTADOS
    )


@app.route("/jugador/<int:player_id>/editar", methods=["POST"])
def editar(player_id):
    obtener_jugador(player_id)
    datos, error = validar_jugador(request.form, con_estadisticas=True)
    if error:
        flash(error, "error")
        return redirect(url_for("editar_form", player_id=player_id))

    datos["id"] = player_id
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE players SET nombre = :nombre, dorsal = :dorsal, posicion = :posicion, "
            "goles = :goles, asistencias = :asistencias, estado = :estado WHERE id = :id",
            datos,
        )
        conn.commit()
    except sqlite3.IntegrityError:
        flash(f"El dorsal {datos['dorsal']} ya lo tiene otro jugador.", "error")
        return redirect(url_for("editar_form", player_id=player_id))
    finally:
        conn.close()

    flash(f"{datos['nombre']} actualizado.", "ok")
    return redirect(url_for("index", _anchor=f"jugador-{player_id}"))


# ---------- Delete: dar de baja ----------
@app.route("/jugador/<int:player_id>/eliminar", methods=["POST"])
def eliminar(player_id):
    jugador = obtener_jugador(player_id)

    conn = get_connection()
    conn.execute("DELETE FROM players WHERE id = ?", (player_id,))  # su puesto en la alineación se borra solo
    conn.commit()
    conn.close()

    flash(f"{jugador['nombre']} fue dado de baja.", "ok")
    return volver("plantilla")


# ---------- API JSON de la alineación ----------
def responder_alineacion(accion):
    """Ejecuta una acción sobre la alineación y devuelve el estado nuevo en JSON."""
    conn = get_connection()
    try:
        error = accion(conn)
        if error:
            return jsonify(error=error), 400
        return jsonify(construir_estado(conn))
    finally:
        conn.close()


@app.route("/api/alineacion")
def api_alineacion():
    return responder_alineacion(lambda conn: None)


@app.route("/api/alineacion/formacion", methods=["POST"])
def api_alineacion_formacion():
    formacion = (request.get_json(silent=True) or {}).get("formacion")
    if formacion not in FORMACIONES:
        return jsonify(error="Formación no válida."), 400
    return responder_alineacion(lambda conn: guardar_formacion(conn, formacion))


@app.route("/api/alineacion/asignar", methods=["POST"])
def api_alineacion_asignar():
    datos = request.get_json(silent=True) or {}
    puesto = datos.get("puesto")
    jugador = datos.get("jugador")
    if not isinstance(puesto, str) or not isinstance(jugador, int):
        return jsonify(error="Datos incompletos."), 400
    return responder_alineacion(lambda conn: asignar_jugador(conn, puesto, jugador))


@app.route("/api/alineacion/quitar", methods=["POST"])
def api_alineacion_quitar():
    puesto = (request.get_json(silent=True) or {}).get("puesto")
    if not isinstance(puesto, str):
        return jsonify(error="Datos incompletos."), 400
    return responder_alineacion(lambda conn: quitar_puesto(conn, puesto))


# ---------- API del asistente DT (respuesta en streaming) ----------
@app.route("/api/asistente", methods=["POST"])
def api_asistente():
    historial = (request.get_json(silent=True) or {}).get("mensajes")
    if not isinstance(historial, list):
        return jsonify(error="Faltan los mensajes."), 400

    mensajes = preparar_mensajes(historial)
    if not mensajes or mensajes[-1]["role"] != "user":
        return jsonify(error="El último mensaje debe ser una pregunta tuya."), 400

    # El contexto se arma en cada pregunta, así el asistente siempre ve la plantilla actual
    conn = get_connection()
    try:
        contexto = construir_contexto(conn)
    finally:
        conn.close()

    return Response(
        stream_with_context(responder(mensajes, contexto)),
        mimetype="text/plain",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if __name__ == "__main__":
    app.run(debug=True)