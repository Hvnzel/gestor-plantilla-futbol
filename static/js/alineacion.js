(() => {
  const nodoDatos = document.getElementById("datos-alineacion");
  if (!nodoDatos) return;

  // Toda la pantalla se dibuja a partir de este objeto
  let estado = JSON.parse(nodoDatos.textContent);

  const selector = document.getElementById("formacion");
  const contenedorPuestos = document.getElementById("puestos");
  const listaBanca = document.getElementById("banca");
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

  const mostrarAviso = (mensaje) => {
    aviso.textContent = mensaje;
    aviso.classList.toggle("aviso-error", Boolean(mensaje));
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

  // ---------- Dibujo ----------
  const pintarPuestos = () => {
    contenedorPuestos.replaceChildren();

    estado.puestos.forEach((p) => {
      const puesto = crear("div", "puesto-campo");
      puesto.dataset.puesto = p.id;
      puesto.style.left = p.x + "%";
      puesto.style.top = p.y + "%";

      if (p.jugador) {
        const j = p.jugador;
        const alerta = j.estado !== "Disponible" ? " mini-alerta" : "";
        const carta = crear("div", "mini nivel-" + j.nivel + alerta);
        carta.dataset.jugador = j.id;
        carta.append(crear("span", "mini-ovr", j.ovr), crear("span", "mini-pos", p.pos));
        puesto.append(carta, crear("span", "mini-nombre", apellido(j.nombre)));
      } else {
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
      item.append(
        crear("span", "banca-pos", j.posicion),
        crear("span", "banca-nombre", j.nombre),
        crear("span", "banca-ovr", j.ovr)
      );
      if (!disponible) item.append(crear("span", "banca-estado", j.estado));
      listaBanca.append(item);
    });
  };

  const pintar = () => {
    pintarPuestos();
    pintarBanca();
    selector.value = estado.formacion;
    mediaOnce.textContent = estado.media;
    contador.textContent = estado.titulares + " de " + estado.total + " puestos ocupados";
  };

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