from flask import Flask, render_template

from database import get_connection, init_db

app = Flask(__name__)
init_db()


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
    return render_template("index.html", jugadores=jugadores, resumen=resumen)


if __name__ == "__main__":
    app.run(debug=True)