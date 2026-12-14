"""Agrega jugadores de prueba a la plantilla. Se ejecuta con: python datos_demo.py"""

from database import get_connection, init_db

# (nombre, dorsal, posicion, goles, asistencias, estado)
JUGADORES_DEMO = [
    ("Tomás Herrera", 12, "POR", 0, 0, "Disponible"),
    ("Esteban Cardona", 2, "DEF", 0, 1, "Disponible"),
    ("Mauricio Londoño", 3, "DEF", 1, 0, "Disponible"),
    ("Felipe Arango", 5, "DEF", 2, 1, "Disponible"),
    ("Daniel Restrepo", 6, "DEF", 0, 3, "Lesionado"),
    ("Nicolás Vélez", 15, "DEF", 1, 2, "Disponible"),
    ("Sergio Ospina", 7, "MED", 5, 8, "Disponible"),
    ("Iván Montoya", 10, "MED", 9, 11, "Disponible"),
    ("Lucas Giraldo", 14, "MED", 2, 4, "Disponible"),
    ("Brayan Zapata", 16, "MED", 1, 5, "Disponible"),
    ("Simón Cadavid", 20, "MED", 3, 3, "Disponible"),
    ("Alejandro Toro", 17, "DEL", 8, 2, "Disponible"),
    ("Yeison Quintero", 18, "DEL", 4, 1, "Disponible"),
]


def main():
    init_db()
    conn = get_connection()
    antes = conn.execute("SELECT COUNT(*) FROM players").fetchone()[0]
    conn.executemany(
        "INSERT OR IGNORE INTO players (nombre, dorsal, posicion, goles, asistencias, estado) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        JUGADORES_DEMO,
    )
    conn.commit()
    despues = conn.execute("SELECT COUNT(*) FROM players").fetchone()[0]
    conn.close()
    print(f"Se agregaron {despues - antes} jugadores (los dorsales repetidos se omiten).")


if __name__ == "__main__":
    main()
