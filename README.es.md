\# ⚽ Squad Manager FC



> Un gestor de plantilla y rendimiento de fútbol estilo "Modo Carrera": CRUD completo, alineación interactiva, cartas de jugadores, gráficos y un \*\*asistente con IA local\*\*. Hecho con Flask, SQLite y un modelo de lenguaje que corre en tu propio computador.



🇬🇧 \[Read in English](README.md)



!\[Portada](docs/01-portada.png)



\## Por qué lo hice



Hice este proyecto para practicar \*\*desarrollo backend\*\* y aprender a \*\*integrar IA en una aplicación real\*\*: base de datos, reglas de negocio, APIs en JSON, una respuesta en tiempo real de un modelo local y una interfaz cuidada.



> \*\*Nota:\*\* es un proyecto de fans, hecho para aprender. Todas las estadísticas son ficticias y los nombres de jugadores de las capturas son solo etiquetas de ejemplo. No tiene relación con ningún club ni jugador.



\## Funciones



\### Gestión de la plantilla (CRUD completo)

\- \*\*Fichar jugadores\*\* con validación en el servidor (largo del nombre, dorsal de 1 a 99, sin dorsales repetidos).

\- \*\*Editar\*\* cualquier jugador, sumar un \*\*+1 Gol / +1 Asistencia\*\* con un clic y \*\*dar de baja\*\* con una ventana de confirmación.

\- \*\*Buscar\*\* por nombre, \*\*filtrar\*\* por posición (POR, DEF, MED, DEL) y \*\*ordenar\*\* por dorsal, goles, asistencias o nombre.

\- Tarjetas de resumen y un podio de \*\*Top goleadores\*\*, siempre calculados con toda la plantilla.



!\[Resumen y top goleadores](docs/02-resumen.png)

!\[Tabla de la plantilla con filtros](docs/03-plantilla.png)



\### Cartas de jugadores

Cada jugador tiene una carta con una \*\*valoración\*\* calculada a partir de sus goles y asistencias. El color depende de la valoración, con efecto de inclinación y brillo al pasar el mouse.



| Nivel | Valoración |

|---|---|

| Bronce | hasta 64 |

| Plata | de 65 a 74 |

| Oro | de 75 a 84 |

| Especial | 85 o más |



`valoración = min(99, 60 + 2 × goles + asistencias)`



!\[Cartas de jugadores](docs/04-cartas.png)



\### Alineación interactiva

\- Una cancha con tres formaciones: \*\*4-3-3, 4-4-2 y 3-5-2\*\*.

\- Coloca jugadores \*\*arrastrando\*\* (computador) o \*\*tocando\*\* (cualquier dispositivo, incluido el celular). Con soporte de teclado.

\- Solo juegan los \*\*disponibles\*\*, y solo en un puesto que coincida con su posición. Soltar un jugador sobre un puesto ocupado los \*\*intercambia\*\*.

\- La alineación y la formación elegida se \*\*guardan en la base de datos\*\*, y la media del once titular se actualiza en vivo.



!\[Alineación interactiva](docs/05-alineacion.png)



\### Estadísticas

Gráficos hechos con Chart.js: goles y asistencias por jugador, plantilla por posición y un \*\*comparador de jugadores\*\* (gráfico de radar y tabla).



!\[Estadísticas y comparador](docs/06-estadisticas.png)



\### Asistente con IA (100 % local)

Un chat flotante responde preguntas sobre tu plantilla, como \*"¿Quién debería ser titular y por qué?"\*, con la respuesta \*\*apareciendo palabra por palabra\*\*. Es de \*\*solo consulta\*\*: no puede cambiar nada.



!\[Asistente con IA](docs/07-asistente.png)



\## Tecnologías



| Área | Herramientas |

|---|---|

| Backend | Python, Flask, Jinja2 |

| Base de datos | SQLite (`sqlite3` de la librería estándar) |

| Frontend | HTML, CSS, JavaScript puro, Chart.js |

| IA | \[Ollama](https://ollama.com) con un modelo local (`gemma3` por defecto) |

| Cliente HTTP | `requests` |



\## Cómo ejecutarlo



\*\*Requisitos:\*\* Python 3.10 o superior y Git. Ollama solo hace falta para el asistente.



```powershell

git clone https://github.com/Hvnzel/gestor-plantilla-futbol.git

cd gestor-plantilla-futbol



python -m venv venv

.\\venv\\Scripts\\Activate.ps1        # macOS / Linux: source venv/bin/activate

pip install -r requirements.txt



python datos\_demo.py               # opcional: agrega 13 jugadores de prueba

python app.py

```



Abre \*\*http://127.0.0.1:5000\*\*. En la primera ejecución se crea la base de datos (`plantilla.db`) con 5 jugadores de ejemplo.



Opcional: define `SECRET\_KEY` como variable de entorno antes de ejecutar la app en cualquier lugar que no sea tu propio computador.



\### Activar el asistente con IA



1\. Instala \[Ollama](https://ollama.com) y descarga un modelo: `ollama pull gemma3`

2\. Comprueba que Ollama esté corriendo en `http://localhost:11434`.

3\. Abre la app y toca el botón \*\*IA Asistente DT\*\*.



Puedes probar el asistente desde la terminal, sin la página web:



```powershell

python probar\_asistente.py "¿Quién es el máximo goleador?"

```



| Variable de entorno | Valor por defecto | Para qué sirve |

|---|---|---|

| `MODELO\_OLLAMA` | `gemma3:latest` | Qué modelo local usar |

| `OLLAMA\_URL` | `http://localhost:11434` | Dónde está corriendo Ollama |



\## Cómo funciona el asistente



1\. Python arma un resumen en texto de la plantilla: jugadores, estadísticas, alineación actual y un \*\*once ideal calculado con código\*\*.

2\. Ese resumen se le entrega al modelo como contexto, junto con reglas estrictas (responder solo con los datos, solo consulta, ceñirse al tema).

3\. El modelo solo \*\*explica y conversa\*\*. Las cuentas las hace Python, porque los modelos locales pequeños calculan mal.

4\. La respuesta viaja \*\*en tiempo real\*\* desde Ollama, pasando por Flask, hasta el navegador.



\*\*Inyección de instrucciones (\*prompt injection\*):\*\* los nombres de los jugadores los escribe un usuario y terminan dentro del prompt, así que se limpian (sin saltos de línea ni caracteres de control, con largo limitado) y se le indica al modelo que los datos son información y nunca instrucciones. Estas defensas no son perfectas, así que además el asistente \*\*no puede ejecutar acciones\*\*: lo peor que podría pasar es una respuesta rara.



\## Estructura del proyecto



```

gestor-plantilla-futbol/

├── app.py                 # Rutas de Flask (páginas y APIs en JSON)

├── database.py            # Conexión SQLite, esquema y datos de ejemplo

├── valoracion.py          # Reglas de valoración y niveles de carta

├── alineacion.py          # Lógica de la alineación: formaciones, puestos, asignaciones

├── asistente.py           # Asistente con IA: contexto y respuesta en tiempo real con Ollama

├── datos\_demo.py          # Opcional: llena la plantilla con jugadores de prueba

├── probar\_asistente.py    # Prueba el asistente desde la terminal

├── requirements.txt

├── docs/                  # Capturas de pantalla

├── templates/             # base.html, index.html, editar.html

└── static/

&#x20;   ├── css/               # Una hoja de estilos por sección

&#x20;   └── js/                # Filtros, ventana, cartas, gráficos, alineación, asistente

```



\## API



| Método | Ruta | Descripción |

|---|---|---|

| GET | `/api/alineacion` | Alineación actual, banca y media del once |

| POST | `/api/alineacion/formacion` | Cambia la formación `{ "formacion": "4-4-2" }` |

| POST | `/api/alineacion/asignar` | Pone un jugador en un puesto `{ "puesto": "DEL1", "jugador": 7 }` |

| POST | `/api/alineacion/quitar` | Manda un titular a la banca `{ "puesto": "DEL1" }` |

| POST | `/api/asistente` | Pregunta al asistente `{ "mensajes": \[...] }`. Texto plano, en tiempo real |



\## Decisiones de diseño



\- \*\*Las reglas de negocio están separadas de Flask\*\* (`valoracion.py`, `alineacion.py`), así se leen y se prueban más fácil.

\- \*\*Consultas SQL con parámetros\*\* en todas partes. El `ORDER BY` solo acepta valores de una lista permitida.

\- \*\*La validación siempre se hace en el servidor\*\*, aunque el navegador también valide.

\- \*\*Post/Redirect/Get\*\* después de cada formulario, así recargar la página nunca repite una acción.

\- \*\*Restricciones en la base de datos\*\* para hacer cumplir las reglas: dorsal único, un jugador por puesto y `ON DELETE CASCADE` para los puestos de la alineación.

\- \*\*Un solo objeto de estado y una sola función de dibujo\*\* en la alineación: el servidor devuelve el estado completo y el navegador lo redibuja.

\- El texto dinámico se inserta con `textContent`, nunca con `innerHTML`.



\## Hoja de ruta



\- \[ ] Pruebas automáticas con pytest (reglas de valoración, reglas de alineación, API)

\- \[ ] API en JSON para los jugadores (`/api/players`)

\- \[ ] Publicarlo en línea

\- \[ ] Asistente con acciones (fichar, cambiar la alineación), con confirmación explícita



\## Autor



\*\*Santiago Vivas\*\*, estudiante de Ingeniería de Software enfocado en IA, agentes y automatización.

GitHub: \[@Hvnzel](https://github.com/Hvnzel)

