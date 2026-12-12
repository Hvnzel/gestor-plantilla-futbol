// Aplica los filtros apenas cambias una posición o el orden
const formFiltros = document.querySelector(".filtros");
if (formFiltros) {
  formFiltros.addEventListener("change", () => formFiltros.requestSubmit());
}