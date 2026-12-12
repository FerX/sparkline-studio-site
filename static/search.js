// All results remain ordinary links in the static directory without JavaScript.
(() => {
  "use strict";
  const finder = document.getElementById("search");
  const field = finder.querySelector("input");
  const clear = document.getElementById("clear");
  const status = document.getElementById("result-count");
  const hint = status.textContent;
  const details = finder.querySelector("details");
  const list = document.getElementById("matches");
  const normalize = (text) => text.normalize("NFD").replace(/\p{M}/gu, "")
    .toLowerCase().replace(/ctrl\/⌘|cmd\/ctrl|⌘|cmd/g, "ctrl").replace(/\s*\+\s*/g, "+").trim();
  const index = [...list.children].map((node) => {
    const name = normalize(node.querySelector("strong").textContent);
    const key = normalize(node.querySelector("kbd")?.textContent || "");
    const group = normalize(node.querySelector("small").textContent);
    return { node, name, key, words: [name, key, group, normalize(node.dataset.words)].join(" ") };
  });
  const update = () => {
    const term = normalize(field.value);
    const parts = term.split(/\s+/);
    const hits = [];
    for (const item of index) {
      if (!parts.every((word) => item.words.includes(word))) continue;
      const rank = item.name === term || item.key === term ? 0
        : item.name.startsWith(term) ? 1 : item.name.includes(term) ? 2 : 3;
      hits.push({ node: item.node, rank });
    }
    hits.sort((a, b) => a.rank - b.rank);
    list.replaceChildren(...hits.map((item) => item.node));
    clear.hidden = !field.value;
    details.open = Boolean(term && hits.length);
    status.textContent = !term ? hint : hits.length
      ? status.dataset.count.replace("{n}", hits.length) : status.dataset.none;
  };
  const reset = () => {
    field.value = "";
    update();
    field.focus();
  };
  field.addEventListener("input", update);
  field.addEventListener("keydown", (event) => {
    if (event.isComposing) return;
    if (event.key === "Escape") {
      event.preventDefault();
      reset();
    } else if (event.key === "Enter" && details.open) {
      event.preventDefault();
      list.querySelector("a")?.click();
    }
  });
  clear.addEventListener("click", reset);
  finder.querySelector('[role="search"]').hidden = false;
  details.querySelector("summary").hidden = true;
  const focusSearch = () => {
    if (location.hash === "#search") field.focus({ preventScroll: true });
  };
  document.querySelector(".find-link").addEventListener("click", () => field.focus());
  addEventListener("pageshow", () => {
    update();
    requestAnimationFrame(focusSearch);
  });
  addEventListener("hashchange", focusSearch);
})();
