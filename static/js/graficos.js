(() => {
  const nodoDatos = document.getElementById("datos-jugadores");
  if (!nodoDatos || typeof Chart === "undefined") return;

  const jugadores = JSON.parse(nodoDatos.textContent);
  if (jugadores.length === 0) return;

  const COLORES = {
    granate: "#d63a6b",
    azul: "#3f8fe0",
    plata: "#c9ced6",
    oro: "#edbb00",
  };

  Chart.defaults.color = "#8a919c";
  Chart.defaults.font.family = "Inter, 'Segoe UI', system-ui, sans-serif";
  Chart.defaults.borderColor = "#1c2030";

  // ---------- 1. Goles y asistencias por jugador ----------
  new Chart(document.getElementById("grafico-rendimiento"), {
    type: "bar",
    data: {
      labels: jugadores.map((j) => j.nombre),
      datasets: [
        {
          label: "Goles",
          data: jugadores.map((j) => j.goles),
          backgroundColor: COLORES.granate,
          borderRadius: 6,
        },
        {
          label: "Asistencias",
          data: jugadores.map((j) => j.asistencias),
          backgroundColor: COLORES.azul,
          borderRadius: 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: { y: { beginAtZero: true, ticks: { precision: 0 } } },
    },
  });

  // ---------- 2. Plantilla por posición ----------
  const posiciones = ["POR", "DEF", "MED", "DEL"];
  new Chart(document.getElementById("grafico-posiciones"), {
    type: "doughnut",
    data: {
      labels: posiciones,
      datasets: [
        {
          data: posiciones.map((p) => jugadores.filter((j) => j.posicion === p).length),
          backgroundColor: [COLORES.plata, COLORES.azul, COLORES.oro, COLORES.granate],
          borderColor: "#07080d",
          borderWidth: 3,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "62%",
      plugins: { legend: { position: "bottom" } },
    },
  });

  // ---------- 3. Comparador de jugadores ----------
  const selectorA = document.getElementById("comparar-a");
  const selectorB = document.getElementById("comparar-b");
  const tabla = document.getElementById("tabla-comparador");
  const lienzoComparador = document.getElementById("grafico-comparador");

  if (jugadores.length < 2) {
    lienzoComparador.closest(".comparador-cuerpo").textContent =
      "Necesitas al menos 2 jugadores para comparar.";
    return;
  }

  jugadores.forEach((j) => {
    j.participaciones = j.goles + j.asistencias;
  });

  const metricas = [
    { clave: "goles", etiqueta: "Goles" },
    { clave: "asistencias", etiqueta: "Asistencias" },
    { clave: "participaciones", etiqueta: "Participaciones" },
    { clave: "ovr", etiqueta: "Valoración" },
  ];

  // Cada eje del radar se mide contra el mejor del equipo (0 a 100)
  const maximos = {};
  metricas.forEach((m) => {
    maximos[m.clave] = Math.max(1, ...jugadores.map((j) => j[m.clave]));
  });
  const porcentaje = (j, clave) => Math.round((j[clave] / maximos[clave]) * 100);

  const llenarSelector = (selector, indiceInicial) => {
    jugadores.forEach((j, i) => {
      const opcion = document.createElement("option");
      opcion.value = i;
      opcion.textContent = "#" + j.dorsal + " " + j.nombre;
      selector.appendChild(opcion);
    });
    selector.value = indiceInicial;
  };

  // Por defecto, los dos jugadores con mejor valoración
  const porValoracion = jugadores.map((_, i) => i).sort((a, b) => jugadores[b].ovr - jugadores[a].ovr);
  llenarSelector(selectorA, porValoracion[0]);
  llenarSelector(selectorB, porValoracion[1]);

  const radar = new Chart(lienzoComparador, {
    type: "radar",
    data: {
      labels: metricas.map((m) => m.etiqueta),
      datasets: [
        {
          label: "",
          data: [],
          borderColor: COLORES.granate,
          backgroundColor: "rgba(214, 58, 107, 0.25)",
          pointBackgroundColor: COLORES.granate,
          borderWidth: 2,
        },
        {
          label: "",
          data: [],
          borderColor: COLORES.azul,
          backgroundColor: "rgba(63, 143, 224, 0.25)",
          pointBackgroundColor: COLORES.azul,
          borderWidth: 2,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        r: {
          min: 0,
          max: 100,
          ticks: { display: false, stepSize: 25 },
          grid: { color: "#232838" },
          angleLines: { color: "#232838" },
          pointLabels: { color: "#c9ced6", font: { size: 12 } },
        },
      },
    },
  });

  const crearCelda = (tipo, texto, clase) => {
    const celda = document.createElement(tipo);
    celda.textContent = texto;
    if (clase) celda.className = clase;
    return celda;
  };

  const pintarTabla = (a, b) => {
    const cuerpo = document.createElement("tbody");

    const cabecera = document.createElement("tr");
    cabecera.append(crearCelda("th", a.nombre), crearCelda("th", ""), crearCelda("th", b.nombre));
    cuerpo.append(cabecera);

    const filas = metricas.map((m) => ({
      etiqueta: m.etiqueta,
      a: a[m.clave],
      b: b[m.clave],
      numerica: true,
    }));
    filas.push({ etiqueta: "Posición", a: a.posicion, b: b.posicion, numerica: false });
    filas.push({ etiqueta: "Estado", a: a.estado, b: b.estado, numerica: false });

    filas.forEach((f) => {
      const fila = document.createElement("tr");
      fila.append(
        crearCelda("td", f.a, f.numerica && f.a > f.b ? "gana" : ""),
        crearCelda("td", f.etiqueta),
        crearCelda("td", f.b, f.numerica && f.b > f.a ? "gana" : "")
      );
      cuerpo.append(fila);
    });

    tabla.replaceChildren(cuerpo);
  };

  const actualizar = () => {
    const a = jugadores[selectorA.value];
    const b = jugadores[selectorB.value];

    radar.data.datasets[0].label = a.nombre;
    radar.data.datasets[0].data = metricas.map((m) => porcentaje(a, m.clave));
    radar.data.datasets[1].label = b.nombre;
    radar.data.datasets[1].data = metricas.map((m) => porcentaje(b, m.clave));
    radar.update();

    pintarTabla(a, b);
  };

  selectorA.addEventListener("change", actualizar);
  selectorB.addEventListener("change", actualizar);
  actualizar();
})();