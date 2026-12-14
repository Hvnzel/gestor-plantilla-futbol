"""Lógica de la alineación: formaciones, puestos y estado del once titular."""

from valoracion import calcular_valoracion, nivel_carta

FORMACIONES = {
    "4-3-3": {"POR": 1, "DEF": 4, "MED": 3, "DEL": 3},
    "4-4-2": {"POR": 1, "DEF": 4, "MED": 4, "DEL": 2},
    "3-5-2": {"POR": 1, "DEF": 3, "MED": 5, "DEL": 2},
}
FORMACION_INICIAL = "4-3-3"
ORDEN_POSICIONES = ("POR", "DEF", "MED", "DEL")

# Altura de cada línea en la cancha, en % desde arriba (el ataque está arriba)
ALTURA_LINEA = {"POR": 90, "DEF": 70, "MED": 46, "DEL": 20}


def puestos_de(formacion):
    """Lista de puestos con su posición en la cancha, repartidos parejo a lo ancho."""
    puestos = []
    for pos, cantidad in FORMACIONES[formacion].items():
        for i in range(cantidad):
            puestos.append(
                {
                    "id": f"{pos}{i + 1}",
                    "pos": pos,
                    "x": round((i + 1) / (cantidad + 1) * 100, 1),
                    "y": ALTURA_LINEA[pos],
                }
            )
    return puestos


def formacion_actual(conn):
    fila = conn.execute("SELECT value FROM settings WHERE key = 'formacion'").fetchone()
    if fila and fila["value"] in FORMACIONES:
        return fila["value"]
    return FORMACION_INICIAL


def guardar_formacion(conn, formacion):
    """Cambia la formación y manda a la banca a quienes quedaron en puestos que ya no existen."""
    conn.execute(
        "INSERT OR REPLACE INTO settings (key, value) VALUES ('formacion', ?)", (formacion,)
    )
    ids = [p["id"] for p in puestos_de(formacion)]
    marcas = ",".join("?" * len(ids))  # solo genera los signos ?, nada del usuario
    conn.execute(f"DELETE FROM lineup WHERE slot NOT IN ({marcas})", ids)
    conn.commit()


def _jugador(fila):
    ovr = calcular_valoracion(fila["goles"], fila["asistencias"])
    return {
        "id": fila["id"],
        "nombre": fila["nombre"],
        "dorsal": fila["dorsal"],
        "posicion": fila["posicion"],
        "estado": fila["estado"],
        "ovr": ovr,
        "nivel": nivel_carta(ovr),
    }


def construir_estado(conn):
    """Todo lo que la página necesita para dibujar la alineación."""
    formacion = formacion_actual(conn)
    jugadores = {f["id"]: _jugador(f) for f in conn.execute("SELECT * FROM players")}
    asignados = {f["slot"]: f["player_id"] for f in conn.execute("SELECT slot, player_id FROM lineup")}

    puestos = []
    for p in puestos_de(formacion):
        puestos.append({**p, "jugador": jugadores.get(asignados.get(p["id"]))})

    en_campo = {p["jugador"]["id"] for p in puestos if p["jugador"]}
    banca = sorted(
        (j for j in jugadores.values() if j["id"] not in en_campo),
        key=lambda j: (ORDEN_POSICIONES.index(j["posicion"]), -j["ovr"], j["nombre"]),
    )

    valoraciones = [p["jugador"]["ovr"] for p in puestos if p["jugador"]]
    media = round(sum(valoraciones) / len(valoraciones)) if valoraciones else 0

    return {
        "formacion": formacion,
        "formaciones": list(FORMACIONES),
        "puestos": puestos,
        "banca": banca,
        "media": media,
        "titulares": len(valoraciones),
        "total": len(puestos),
    }


def asignar_jugador(conn, puesto_id, player_id):
    """Pone un jugador en un puesto. Devuelve None si salió bien, o el mensaje de error."""
    puesto = next((p for p in puestos_de(formacion_actual(conn)) if p["id"] == puesto_id), None)
    if puesto is None:
        return "Ese puesto no existe en esta formación."

    jugador = conn.execute("SELECT * FROM players WHERE id = ?", (player_id,)).fetchone()
    if jugador is None:
        return "Ese jugador no existe."
    if jugador["estado"] != "Disponible":
        return f"{jugador['nombre']} no está disponible ({jugador['estado'].lower()})."
    if jugador["posicion"] != puesto["pos"]:
        return f"{jugador['nombre']} es {jugador['posicion']} y ese puesto es de {puesto['pos']}."

    origen = conn.execute("SELECT slot FROM lineup WHERE player_id = ?", (player_id,)).fetchone()
    ocupante = conn.execute("SELECT player_id FROM lineup WHERE slot = ?", (puesto_id,)).fetchone()
    if ocupante and ocupante["player_id"] == player_id:
        return None  # ya estaba ahí

    # Primero se liberan los dos lugares y luego se escribe, para no chocar con las reglas UNIQUE
    conn.execute("DELETE FROM lineup WHERE player_id = ?", (player_id,))
    conn.execute("DELETE FROM lineup WHERE slot = ?", (puesto_id,))
    conn.execute("INSERT INTO lineup (slot, player_id) VALUES (?, ?)", (puesto_id, player_id))
    if ocupante and origen:  # si venía de otro puesto, intercambian lugares
        conn.execute(
            "INSERT INTO lineup (slot, player_id) VALUES (?, ?)",
            (origen["slot"], ocupante["player_id"]),
        )
    conn.commit()
    return None


def quitar_puesto(conn, puesto_id):
    conn.execute("DELETE FROM lineup WHERE slot = ?", (puesto_id,))
    conn.commit()
    return None