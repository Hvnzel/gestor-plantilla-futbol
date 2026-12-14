import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "plantilla.db"

JUGADORES_PRUEBA = [
    ("Mateo Ríos", 1, "POR", 0, 0, "Disponible"),
    ("Andrés Salcedo", 4, "DEF", 1, 2, "Disponible"),
    ("Julián Duque", 8, "MED", 3, 6, "Lesionado"),
    ("Camilo Peña", 9, "DEL", 11, 3, "Disponible"),
    ("Sebastián Mora", 11, "DEL", 7, 5, "Sancionado"),
]


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # permite leer columnas por nombre
    conn.execute("PRAGMA foreign_keys = ON")  # sin esto, ON DELETE CASCADE no funciona
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            dorsal INTEGER NOT NULL UNIQUE,
            posicion TEXT NOT NULL CHECK (posicion IN ('POR', 'DEF', 'MED', 'DEL')),
            goles INTEGER NOT NULL DEFAULT 0,
            asistencias INTEGER NOT NULL DEFAULT 0,
            estado TEXT NOT NULL DEFAULT 'Disponible'
        )
        """
    )
    # Alineación: un puesto (slot) tiene como máximo un jugador y un jugador ocupa un solo puesto
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS lineup (
            slot TEXT PRIMARY KEY,
            player_id INTEGER NOT NULL UNIQUE REFERENCES players(id) ON DELETE CASCADE
        )
        """
    )
    # Configuraciones sueltas (por ahora, la formación elegida)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    total = conn.execute("SELECT COUNT(*) FROM players").fetchone()[0]
    if total == 0:
        conn.executemany(
            "INSERT INTO players (nombre, dorsal, posicion, goles, asistencias, estado) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            JUGADORES_PRUEBA,
        )
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print("Base de datos lista:", DB_PATH)