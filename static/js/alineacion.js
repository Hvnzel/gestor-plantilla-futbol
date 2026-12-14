(() => {
  const seccion = document.getElementById("alineacion");
  const nodoDatos = document.getElementById("datos-alineacion");
  if (!seccion || !nodoDatos) return;

  // Toda la pantalla se dibuja a partir de este objeto
  let estado = JSON.parse(nodoDatos.textContent);
  let seleccion = null; // jugador elegido con un toque: { id, posicion }
  let arrastre = null; // jugador que se está arrastrando: { id, posicion, origen }

  const selector = document.getElementById("formacion");
  const contenedorPuestos = document.getElementById("puestos");
  const listaBanca = document.getElementById("banca");
  const zonaBanca = seccion.querySelector(".banca");
  const mediaOnce = document.getElementById("media-once");
  const contador = document.getElementById("contador-titulares");
  const aviso = document.getElementById("alineacion-aviso");

  // ---------- Utilidades ----------
  const crear = (etiqueta, clase, texto) => {
    const elemento = document.createElement(etiqueta);
    if (clase) elemento.className = clase;
    if (texto !== undefined) elemento.textContent = texto;
    return elemento;
  };

  const apellido = (nombre) => nombre.trim().split(/\s+/).pop();

  const mostrarAviso = (mensaje, esError = true) => {
    aviso.textContent = mensaje;
    aviso.classList.toggle("aviso-error", Boolean(mensaje) && esError);
  };

  const buscarJugador = (id) => {
    const enBanca = estado.banca.find((j) => j.id === id);
    if (enBanca) return enBanca;
    const puesto = estado.puestos.find((p) => p.jugador && p.jugador.id === id);
    return puesto ? puesto.jugador : null;
  };

  // Hace una petición al servidor y, si sale bien, redibuja con el estado nuevo
  const llamarAPI = async (ruta, cuerpo) => {
    try {
      const respuesta = await fetch(ruta, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(cuerpo),
      });
      const datos = await respuesta.json();
      if (!respuesta.ok) {
        mostrarAviso(datos.error || "No se pudo completar la acción.");
        return false;
      }
      estado = datos;
      mostrarAviso("");
      pintar();
      return true;
    } catch (error) {
      mostrarAviso("No se pudo conectar con el servidor.");
      return false;
    }
  };

  const asignar = (puestoId, jugadorId) =>
    llamarAPI("/api/alineacion/asignar", { puesto: puestoId, jugador: jugadorId });

  const quitar = (puestoId) => llamarAPI("/api/alineacion/quitar", { puesto: puestoId });

  // ---------- Dibujo ----------
  const pintarPuestos = () => {
    contenedorPuestos.replaceChildren();

    estado.puestos.forEach((p) => {
      const puesto = crear("div", "puesto-campo");
      puesto.dataset.puesto = p.id;
      puesto.dataset.pos = p.pos;
      puesto.style.left = p.x + "%";
      puesto.style.top = p.y + "%";
      puesto.tabIndex = 0;
      puesto.setAttribute("role", "button");

      if (p.jugador) {
        const j = p.jugador;
        const alerta = j.estado !== "Disponible" ? " mini-alerta" : "";
        const carta = crear("div", "mini nivel-" + j.nivel + alerta);
        carta.dataset.jugador = j.id;
        carta.draggable = true;
        carta.append(crear("span", "mini-ovr", j.ovr), crear("span", "mini-pos", p.pos));

        const botonQuitar = crear("button", "quitar", "×");
        botonQuitar.type = "button";
        botonQuitar.dataset.quitar = p.id;
        botonQuitar.title = "Mandar a la banca";
        botonQuitar.setAttribute("aria-label", "Mandar a la banca a " + j.nombre);

        puesto.setAttribute("aria-label", j.nombre + ", puesto " + p.id);
        puesto.append(carta, crear("span", "mini-nombre", apellido(j.nombre)), botonQuitar);
      } else {
        puesto.setAttribute("aria-label", "Puesto libre de " + p.pos);
        puesto.append(crear("div", "mini mini-vacio", p.pos));
      }

      contenedorPuestos.append(puesto);
    });
  };

  const pintarBanca = () => {
    listaBanca.replaceChildren();

    if (estado.banca.length === 0) {
      listaBanca.append(crear("li", "banca-vacia", "Todos los jugadores están en el campo."));
      return;
    }

    estado.banca.forEach((j) => {
      const disponible = j.estado === "Disponible";
      const item = crear("li", "banca-item" + (disponible ? "" : " no-disponible"));
      item.dataset.jugador = j.id;
      item.draggable = disponible;
      item.tabIndex = 0;
      item.setAttribute("role", "button");
      item.setAttribute("aria-label", j.nombre + ", " + j.posicion);
      item.append(
        crear("span", "banca-pos", j.posicion),
        crear("span", "banca-nombre", j.nombre),
        crear("span", "banca-ovr", j.ovr)
      );
      if (!disponible) item.append(crear("span", "banca-estado", j.estado));
      listaBanca.append(item);
    });
  };

  // Resalta el jugador elegido y los puestos donde puede jugar (sin redibujar nada)
  const actualizarMarcas = () => {
    contenedorPuestos.querySelectorAll(".puesto-campo").forEach((puesto) => {
      const ocupante = puesto.querySelector(".mini[data-jugador]");
      const mismoJugador = ocupante && seleccion && Number(ocupante.dataset.jugador) === seleccion.id;
      const compatible = Boolean(seleccion) && puesto.dataset.pos === seleccion.posicion && !mismoJugador;
      puesto.classList.toggle("compatible", compatible);
    });

    seccion.querySelectorAll("[data-jugador]").forEach((elemento) => {
      const elegido = Boolean(seleccion) && Number(elemento.dataset.jugador) === seleccion.id;
      elemento.classList.toggle("seleccionado", elegido);
    });
  };

  const pintar = () => {
    pintarPuestos();
    pintarBanca();
    selector.value = estado.formacion;
    mediaOnce.textContent = estado.media;
    contador.textContent = estado.titulares + " de " + estado.total + " puestos ocupados";
    actualizarMarcas();
  };

  // ---------- Modo "tocar" ----------
  const elegir = (id) => {
    const jugador = buscarJugador(id);
    if (!jugador) return;
    if (jugador.estado !== "Disponible") {
      mostrarAviso(jugador.nombre + " no está disponible (" + jugador.estado.toLowerCase() + ").");
      return;
    }
    seleccion = { id: jugador.id, posicion: jugador.posicion };
    actualizarMarcas();
    mostrarAviso(
      "Toca un puesto " + jugador.posicion + " resaltado para colocar a " + jugador.nombre + ".",
      false
    );
  };

  const deseleccionar = () => {
    seleccion = null;
    actualizarMarcas();
    mostrarAviso("");
  };

  contenedorPuestos.addEventListener("click", (e) => {
    const botonQuitar = e.target.closest("[data-quitar]");
    if (botonQuitar) {
      seleccion = null;
      quitar(botonQuitar.dataset.quitar);
      return;
    }

    const puesto = e.target.closest(".puesto-campo");
    if (!puesto) {
      if (seleccion) deseleccionar();
      return;
    }

    const carta = puesto.querySelector(".mini[data-jugador]");

    if (!seleccion) {
      if (carta) elegir(Number(carta.dataset.jugador));
      else mostrarAviso("Elige un jugador de la banca, o arrástralo, para ocupar este puesto.", false);
      return;
    }

    if (carta && Number(carta.dataset.jugador) === seleccion.id) {
      deseleccionar();
      return;
    }
    if (puesto.dataset.pos !== seleccion.posicion) {
      mostrarAviso(
        "Ese puesto es de " + puesto.dataset.pos + " y el jugador elegido es " + seleccion.posicion + "."
      );
      return;
    }

    const id = seleccion.id;
    seleccion = null;
    asignar(puesto.dataset.puesto, id);
  });

  listaBanca.addEventListener("click", (e) => {
    const item = e.target.closest(".banca-item");
    if (!item) return;
    const id = Number(item.dataset.jugador);
    if (seleccion && seleccion.id === id) deseleccionar();
    else elegir(id);
  });

  // Teclado: Enter o espacio equivalen a un clic, y Escape cancela la selección
  seccion.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      deseleccionar();
      return;
    }
    if ((e.key === "Enter" || e.key === " ") && e.target.matches(".puesto-campo, .banca-item")) {
      e.preventDefault();
      e.target.click();
    }
  });

  // ---------- Modo "arrastrar" ----------
  const iniciarArrastre = (e, jugadorId, origen) => {
    const jugador = buscarJugador(jugadorId);
    // Desde la banca solo se arrastran jugadores disponibles
    if (!jugador || (!origen && jugador.estado !== "Disponible")) {
      e.preventDefault();
      return;
    }
    arrastre = { id: jugador.id, posicion: jugador.posicion, origen };
    seleccion = { id: jugador.id, posicion: jugador.posicion };
    e.dataTransfer.effectAllowed = "move";
    e.dataTransfer.setData("text/plain", String(jugador.id)); // Firefox lo exige
    setTimeout(actualizarMarcas, 0);
  };

  contenedorPuestos.addEventListener("dragstart", (e) => {
    if (!(e.target instanceof Element)) return;
    const carta = e.target.closest(".mini[data-jugador]");
    if (!carta) return;
    iniciarArrastre(e, Number(carta.dataset.jugador), carta.closest(".puesto-campo").dataset.puesto);
  });

  listaBanca.addEventListener("dragstart", (e) => {
    if (!(e.target instanceof Element)) return;
    const item = e.target.closest(".banca-item");
    if (!item) return;
    iniciarArrastre(e, Number(item.dataset.jugador), null);
  });

  // Un puesto acepta la carta solo si es de su misma posición
  contenedorPuestos.addEventListener("dragover", (e) => {
    const puesto = e.target.closest(".puesto-campo");
    if (!puesto || !arrastre || puesto.dataset.pos !== arrastre.posicion) return;
    e.preventDefault(); // sin esto el navegador no permite soltar
    e.dataTransfer.dropEffect = "move";
    puesto.classList.add("soltar-aqui");
  });

  contenedorPuestos.addEventListener("dragleave", (e) => {
    const puesto = e.target.closest(".puesto-campo");
    if (puesto && !puesto.contains(e.relatedTarget)) puesto.classList.remove("soltar-aqui");
  });

  contenedorPuestos.addEventListener("drop", (e) => {
    e.preventDefault();
    const puesto = e.target.closest(".puesto-campo");
    if (!puesto || !arrastre) return;
    puesto.classList.remove("soltar-aqui");
    const id = arrastre.id;
    arrastre = null;
    seleccion = null;
    asignar(puesto.dataset.puesto, id);
  });

  // Soltar un titular sobre la banca lo manda a la banca
  zonaBanca.addEventListener("dragover", (e) => {
    if (!arrastre || !arrastre.origen) return;
    e.preventDefault();
    e.dataTransfer.dropEffect = "move";
    zonaBanca.classList.add("soltar-aqui");
  });

  zonaBanca.addEventListener("dragleave", (e) => {
    if (!zonaBanca.contains(e.relatedTarget)) zonaBanca.classList.remove("soltar-aqui");
  });

  zonaBanca.addEventListener("drop", (e) => {
    e.preventDefault();
    zonaBanca.classList.remove("soltar-aqui");
    if (!arrastre || !arrastre.origen) return;
    const origen = arrastre.origen;
    arrastre = null;
    seleccion = null;
    quitar(origen);
  });

  document.addEventListener("dragend", () => {
    arrastre = null;
    seleccion = null;
    seccion.querySelectorAll(".soltar-aqui").forEach((el) => el.classList.remove("soltar-aqui"));
    actualizarMarcas();
  });

  // ---------- Inicio ----------
  estado.formaciones.forEach((nombre) => {
    const opcion = crear("option", "", nombre);
    opcion.value = nombre;
    selector.append(opcion);
  });

  selector.addEventListener("change", async () => {
    const elegida = selector.value;
    const exito = await llamarAPI("/api/alineacion/formacion", { formacion: elegida });
    if (!exito) selector.value = estado.formacion;
  });

  pintar();
})();