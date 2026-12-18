\# ⚽ Squad Manager FC



> A football squad and performance manager in "Career Mode" style: full CRUD, an interactive lineup, player cards, charts and a \*\*local AI assistant\*\*. Built with Flask, SQLite and a language model that runs on your own computer.



🇪🇸 \[Leer en español](README.es.md)



!\[Cover](docs/01-portada.png)



\## Why I built this



I built this project to practice \*\*backend development\*\* and to learn how to \*\*integrate AI into a real application\*\*: a database, business rules, JSON APIs, a streamed response from a local model, and a polished interface.



> \*\*Note:\*\* this is a fan project made for learning. All stats are fictional, and the player names used in the screenshots are only demo labels. It is not affiliated with any club or player.



\## Features



\### Squad management (full CRUD)

\- \*\*Sign players\*\* with server-side validation (name length, dorsal from 1 to 99, no duplicated dorsal).

\- \*\*Edit\*\* any player, add a \*\*+1 Goal / +1 Assist\*\* with one click, and \*\*remove\*\* players with a confirmation window.

\- \*\*Search\*\* by name, \*\*filter\*\* by position (GK, DEF, MID, FWD) and \*\*sort\*\* by dorsal, goals, assists or name.

\- Summary cards and a \*\*Top scorers\*\* podium, always calculated from the whole squad.



!\[Summary and top scorers](docs/02-resumen.png)

!\[Squad table with filters](docs/03-plantilla.png)



\### Player cards

Every player gets a card with a \*\*rating\*\* calculated from goals and assists. The card color depends on the rating, with a tilt and shine effect on hover.



| Tier | Rating |

|---|---|

| Bronze | up to 64 |

| Silver | 65 to 74 |

| Gold | 75 to 84 |

| Special | 85 and above |



`rating = min(99, 60 + 2 × goals + assists)`



!\[Player cards](docs/04-cartas.png)



\### Interactive lineup

\- A pitch with three formations: \*\*4-3-3, 4-4-2 and 3-5-2\*\*.

\- Place players by \*\*dragging and dropping\*\* (desktop) or by \*\*tapping\*\* (any device, including phones). Keyboard support included.

\- Only \*\*available\*\* players can play, and only in a slot that matches their position. Dropping a player on an occupied slot \*\*swaps\*\* them.

\- The lineup and the chosen formation are \*\*saved in the database\*\*, and the average rating of the starting eleven updates live.



!\[Interactive lineup](docs/05-alineacion.png)



\### Statistics

Charts built with Chart.js: goals and assists per player, squad by position, and a \*\*player comparator\*\* (radar chart plus a table).



!\[Statistics and comparator](docs/06-estadisticas.png)



\### AI assistant (runs 100% locally)

A floating chat answers questions about your squad, such as \*"Who should start and why?"\*, with the answer \*\*streamed word by word\*\*. It is \*\*read-only\*\*: it can't change anything.



!\[AI assistant](docs/07-asistente.png)



\## Tech stack



| Area | Tools |

|---|---|

| Backend | Python, Flask, Jinja2 |

| Database | SQLite (`sqlite3` from the standard library) |

| Frontend | HTML, CSS, vanilla JavaScript, Chart.js |

| AI | \[Ollama](https://ollama.com) with a local model (`gemma3` by default) |

| HTTP client | `requests` |



\## Getting started



\*\*Requirements:\*\* Python 3.10 or newer, and Git. Ollama is only needed for the assistant.



```powershell

git clone https://github.com/Hvnzel/gestor-plantilla-futbol.git

cd gestor-plantilla-futbol



python -m venv venv

.\\venv\\Scripts\\Activate.ps1        # macOS / Linux: source venv/bin/activate

pip install -r requirements.txt



python datos\_demo.py               # optional: adds 13 demo players

python app.py

```



Open \*\*http://127.0.0.1:5000\*\*. On the first run the database (`plantilla.db`) is created with 5 sample players.



Optional: set `SECRET\_KEY` as an environment variable before running the app anywhere other than your own computer.



\### Enabling the AI assistant



1\. Install \[Ollama](https://ollama.com) and download a model: `ollama pull gemma3`

2\. Make sure Ollama is running. Check it at `http://localhost:11434`.

3\. Open the app and click the \*\*IA Asistente DT\*\* button.



You can test the assistant from the terminal, without the web page:



```powershell

python probar\_asistente.py "Who is the top scorer?"

```



| Environment variable | Default | Purpose |

|---|---|---|

| `MODELO\_OLLAMA` | `gemma3:latest` | Which local model to use |

| `OLLAMA\_URL` | `http://localhost:11434` | Where Ollama is running |



\## How the AI assistant works



1\. Python builds a text summary of the squad: players, stats, current lineup, and an \*\*ideal starting eleven calculated in code\*\*.

2\. That summary goes to the model as context, together with strict rules (answer only from the data, read-only, stay on topic).

3\. The model only \*\*explains and talks\*\*. The math is done by Python, because small local models are bad at calculating.

4\. The answer is \*\*streamed\*\* from Ollama through Flask to the browser.



\*\*Prompt injection:\*\* player names are typed by users and end up inside the prompt, so they are cleaned (no line breaks or control characters, limited length) and the model is told that the data is information, never instructions. These defenses are not perfect, so the assistant also has \*\*no ability to act\*\*: the worst case is a strange answer.



\## Project structure



```

gestor-plantilla-futbol/

├── app.py                 # Flask routes (pages and JSON APIs)

├── database.py            # SQLite connection, schema and sample data

├── valoracion.py          # Rating and card tier rules

├── alineacion.py          # Lineup logic: formations, slots, assignments

├── asistente.py           # AI assistant: context builder and Ollama streaming

├── datos\_demo.py          # Optional: fills the squad with demo players

├── probar\_asistente.py    # Test the assistant from the terminal

├── requirements.txt

├── docs/                  # Screenshots

├── templates/             # base.html, index.html, editar.html

└── static/

&#x20;   ├── css/               # One stylesheet per section

&#x20;   └── js/                # Filters, modal, cards, charts, lineup, assistant

```



\## API



| Method | Endpoint | Description |

|---|---|---|

| GET | `/api/alineacion` | Current lineup, bench and average rating |

| POST | `/api/alineacion/formacion` | Change formation `{ "formacion": "4-4-2" }` |

| POST | `/api/alineacion/asignar` | Put a player in a slot `{ "puesto": "DEL1", "jugador": 7 }` |

| POST | `/api/alineacion/quitar` | Send a starter to the bench `{ "puesto": "DEL1" }` |

| POST | `/api/asistente` | Ask the assistant `{ "mensajes": \[...] }`. Plain text, streamed |



\## Design decisions



\- \*\*Business rules are separate from Flask\*\* (`valoracion.py`, `alineacion.py`), so they are easy to read and to test.

\- \*\*Parameterized SQL queries\*\* everywhere. `ORDER BY` only accepts values from a fixed allow-list.

\- \*\*Validation always happens on the server\*\*, even when the browser validates too.

\- \*\*Post/Redirect/Get\*\* after every form, so refreshing the page never repeats an action.

\- \*\*Database constraints\*\* enforce the rules: unique dorsal, one player per slot, `ON DELETE CASCADE` for lineup slots.

\- \*\*One state object, one render function\*\* in the lineup: the server returns the full state and the browser redraws it.

\- Dynamic text is inserted with `textContent`, never `innerHTML`.



\## Roadmap



\- \[ ] Automated tests with pytest (rating rules, lineup rules, API)

\- \[ ] JSON API for the players (`/api/players`)

\- \[ ] Deploy online

\- \[ ] Assistant with actions (sign a player, change the lineup), with explicit confirmation



\## Author



\*\*Santiago Vivas\*\*, Software Engineering student focused on AI, agents and automation.

GitHub: \[@Hvnzel](https://github.com/Hvnzel)

