const modal = document.getElementById("modal-baja");

if (modal) {
  const form = document.getElementById("form-baja");
  const nombre = document.getElementById("baja-nombre");

  // Cada botón "Baja" prepara la ventana con los datos de su jugador
  document.querySelectorAll("[data-baja]").forEach((boton) => {
    boton.addEventListener("click", () => {
      nombre.textContent = boton.dataset.nombre;
      form.action = boton.dataset.action;
      modal.showModal();
    });
  });

  modal.querySelectorAll("[data-cerrar]").forEach((boton) => {
    boton.addEventListener("click", () => modal.close());
  });

  // Cerrar al hacer clic fuera de la ventana
  modal.addEventListener("click", (e) => {
    if (e.target === modal) modal.close();
  });
}