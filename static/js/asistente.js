(() => {
  const panel = document.getElementById("asistente-panel");
  if (!panel) return;

  const botonAbrir = document.getElementById("asistente-abrir");
  const botonCerrar = document.getElementById("asistente-cerrar");
  const botonLimpiar = document.getElementById("asistente-limpiar");
  const zonaMensajes = document.getElementById("asistente-mensajes");
  const sugerencias = document.getElementById("asistente-sugerencias");
  const formulario = document.getElementById("asistente-form");
  const entrada = document.getElementById("asistente-entrada");
  const botonEnviar = document.getElementById("asistente-enviar");

  const BIENVENIDA =
    "Hola, soy tu asistente DT. Respondo con los datos reales de tu plantilla. " +
    "No puedo fichar ni cambiar nada: eso lo haces tú en la página.";

  let historial = []; // lo que se le envía al servidor en cada pregunta
  let respondiendo = false;

  // ---------- Utilidades ----------
  const bajar = () => {
    zonaMensajes.scrollTop = zonaMensajes.scrollHeight;
  };

  const agregarMensaje = (rol, texto) => {
    const burbuja = document.createElement("div");
    burbuja.className = "mensaje mensaje-" + rol;
    burbuja.textContent = texto; // textContent: nunca se interpreta como HTML
    zonaMensajes.append(burbuja);
    bajar();
    return burbuja;
  };

  const reiniciar = () => {
    historial = [];
    zonaMensajes.replaceChildren();
    agregarMensaje("assistant", BIENVENIDA);
    sugerencias.hidden = false;
  };

  const abrir = () => {
    panel.hidden = false;
    botonAbrir.setAttribute("aria-expanded", "true");
    entrada.focus();
  };

  const cerrar = () => {
    panel.hidden = true;
    botonAbrir.setAttribute("aria-expanded", "false");
    botonAbrir.focus();
  };

  // ---------- Preguntar y mostrar la respuesta a medida que llega ----------
  const preguntar = async (texto) => {
    if (respondiendo || !texto) return;
    respondiendo = true;
    botonEnviar.disabled = true;
    sugerencias.hidden = true;

    historial.push({ role: "user", content: texto });
    agregarMensaje("user", texto);

    const burbuja = agregarMensaje("assistant", "");
    burbuja.classList.add("pensando");

    let respuesta = "";
    try {
      const resultado = await fetch("/api/asistente", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mensajes: historial }),
      });

      if (!resultado.ok) {
        const datos = await resultado.json().catch(() => ({}));
        throw new Error(datos.error || "El servidor no pudo responder.");
      }

      const lector = resultado.body.getReader();
      const decodificador = new TextDecoder();
      while (true) {
        const { done, value } = await lector.read();
        if (done) break;
        respuesta += decodificador.decode(value, { stream: true });
        burbuja.classList.remove("pensando");
        burbuja.textContent = respuesta;
        bajar();
      }
      respuesta += decodificador.decode();
      burbuja.textContent = respuesta;

      historial.push({ role: "assistant", content: respuesta });
    } catch (error) {
      burbuja.classList.remove("pensando");
      burbuja.classList.add("mensaje-error");
      burbuja.textContent = respuesta || error.message || "No se pudo conectar con el servidor.";
      historial.pop(); // la pregunta sin respuesta no se manda otra vez
    } finally {
      respondiendo = false;
      botonEnviar.disabled = false;
      entrada.focus();
    }
  };

  // ---------- Eventos ----------
  botonAbrir.addEventListener("click", abrir);
  botonCerrar.addEventListener("click", cerrar);
  botonLimpiar.addEventListener("click", () => {
    if (!respondiendo) reiniciar();
  });

  panel.addEventListener("keydown", (e) => {
    if (e.key === "Escape") cerrar();
  });

  sugerencias.addEventListener("click", (e) => {
    const boton = e.target.closest("[data-pregunta]");
    if (boton) preguntar(boton.dataset.pregunta);
  });

  formulario.addEventListener("submit", (e) => {
    e.preventDefault();
    const texto = entrada.value.trim();
    entrada.value = "";
    preguntar(texto);
  });

  reiniciar();
})();
