"use strict";
(() => {
  const controls = document.getElementById("controls");
  const search = document.getElementById("search");
  const status = document.getElementById("status");
  const result = document.getElementById("result");
  const era = document.getElementById("migration-era");
  const mapRoutes = Array.from(document.querySelectorAll(".map-route"));
  const records = Array.from(document.querySelectorAll(".record"));
  const sections = Array.from(document.querySelectorAll("main section")).filter(s => s.id !== "founder");
  function update() {
    const terms = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const card of records) {
      const text = card.textContent.toLowerCase();
      const visible = terms.every(term => text.includes(term)) && (!status.value || card.dataset.status === status.value) && (!card.classList.contains("migration-record") || !era || !era.value || card.dataset.era === era.value);
      card.hidden = !visible;
      if (visible) count++;
    }
    for (const link of mapRoutes) {
      const card = document.getElementById(link.dataset.route);
      link.classList.toggle("route-hidden", !card || card.hidden);
    }
    for (const section of sections) section.hidden = section.id !== "migration" && !section.querySelector(".record:not([hidden])");
    result.textContent = count + " of " + records.length + " research records shown. Founder note is separate.";
  }
  function reset() { search.value = ""; status.value = ""; if (era) era.value = ""; update(); }
  controls.hidden = false;
  if (era) { document.getElementById("migration-controls").hidden = false; era.addEventListener("change", update); }
  search.addEventListener("input", update);
  status.addEventListener("change", update);
  document.getElementById("reset").addEventListener("click", reset);
  document.addEventListener("click", event => {
    const a = event.target.closest("a[href^='#']");
    if (!a) return;
    const target = document.getElementById(a.hash.slice(1));
    if (target && (target.hidden || target.closest("section[hidden]"))) reset();
  });
  update();
})();