const reducirMovimiento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

if (!reducirMovimiento) {
  document.querySelectorAll("[data-carta]").forEach((carta) => {
    carta.addEventListener("mousemove", (e) => {
      const rect = carta.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const rotarX = (y / rect.height - 0.5) * -14;
      const rotarY = (x / rect.width - 0.5) * 14;

      // El brillo sigue al mouse
      carta.style.setProperty("--mx", x + "px");
      carta.style.setProperty("--my", y + "px");
      carta.style.transform =
        "perspective(900px) rotateX(" + rotarX + "deg) rotateY(" + rotarY + "deg) scale(1.03)";
    });

    carta.addEventListener("mouseleave", () => {
      carta.style.transform = "";
    });
  });
}