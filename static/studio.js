// Progressive enhancement. Every download and manual entry is present in HTML.
(() => {
  "use strict";
  const one = (selector, root = document) => root.querySelector(selector);
  const all = (selector, root = document) => [...root.querySelectorAll(selector)];
  const show = (items, index) => items.forEach((item, i) => { item.hidden = index !== i; });
  function choices(group, select, index = 0) {
    if (!group) return;
    const buttons = all("button", group);
    const choose = (at) => {
      buttons.forEach((button, i) => button.setAttribute("aria-pressed", String(i === at)));
      select(at);
    };
    buttons.forEach((button, i) => button.addEventListener("click", () => choose(i)));
    choose(index);
    group.hidden = false;
    return choose;
  }
  choices(one(".tour-choices"), (i) => show(all(".tour-pages > section"), i));
  choices(one(".file-options"), (i) => show(all(".file-option"), i));
  choices(one(".filters"), (i) => {
    for (const article of all(".design")) article.hidden = i > 0 && Number(article.dataset.kind) !== i;
  });

  // Offer a starting OS on a desktop. The visitor always selects the architecture.
  const system = navigator.userAgentData?.platform || navigator.platform || "";
  const os = /^win/i.test(system) ? 1 : /^linux/i.test(system) ? 2 : 0;
  for (const panel of all(".packages")) {
    const select = one("select", panel);
    const update = () => {
      show(all(".package-links a", panel), select.selectedIndex - 1);
      panel.classList.toggle("awaiting", !select.value);
    };
    one("label", panel).hidden = false;
    one("h2", panel).hidden = true;
    select.addEventListener("change", update);
    if (select.options[1].value === "win-setup" && !select.value) select.selectedIndex = 1;
    update();
  }
  choices(one(".systems"), (i) => show(all(".packages"), i), os);

  // Fragment links from search results open the exact command, including on reload.
  const reveal = () => {
    const id = location.hash.slice(1);
    const target = id && document.getElementById(id);
    if (!target) return;
    const details = target.closest("details");
    if (details) {
      details.open = true;
      requestAnimationFrame(() => target.scrollIntoView({ block: "start", behavior: "instant" }));
    }
    if (target.matches(".design[hidden]")) one(".filters button").click();
  };
  addEventListener("hashchange", reveal);
  reveal();
  for (const button of all(".expand")) {
    const rows = all("details", button.nextElementSibling);
    const start = button.textContent;
    const expanded = () => rows.every((row) => row.open);
    const refresh = () => { button.textContent = expanded() ? button.dataset.close : start; };
    button.addEventListener("click", () => {
      const open = !expanded();
      rows.forEach((row) => { row.open = open; });
    });
    rows.forEach((row) => row.addEventListener("toggle", refresh));
    button.hidden = false;
    refresh();
  }

  // Manual steps and optional timed playback use the same zoomable captures.
  for (const walkthrough of all(".walkthrough")) {
    const bar = one(".walkthrough-bar", walkthrough);
    const group = one(".choices", bar);
    const play = one(".replay", bar);
    const frames = all("figure", walkthrough);
    let current = 0;
    let timer;
    function pause() {
      clearInterval(timer);
      timer = undefined;
      play.textContent = play.dataset.playLabel;
      play.classList.remove("playing");
    }
    const choose = choices(group, index => {
      current = index;
      show(frames, index);
    });
    bar.hidden = false;
    group.addEventListener("click", pause);
    walkthrough.addEventListener("click", event => {
      if (event.target.closest(".shot a")) pause();
    });
    play.addEventListener("click", () => {
      if (timer) return pause();
      play.textContent = play.dataset.pauseLabel;
      play.classList.add("playing");
      timer = setInterval(() => {
        if (document.hidden || !walkthrough.getClientRects().length) return pause();
        choose((current + 1) % frames.length);
      }, 3200);
    });
    walkthrough.closest("details").addEventListener("toggle", event => {
      if (!event.target.open) pause();
    });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(([entry]) => {
        if (!entry.isIntersecting) pause();
      }).observe(walkthrough);
    }
  }

  const demo = one("[data-play]");
  if (!demo) return;
  const { panelEdges, line } = SL;
  // Parallel projection of the panels. The paper lid rotates about the moving back edge.
  function model(kind, amount) {
    const wood = kind === "box";
    const gap = wood ? amount * 26 : 0;
    const a = wood ? Math.PI / 2 : amount * Math.PI / 2;
    const c = Math.cos(a), s = Math.sin(a);
    const w = 88, d = 60, h = 42;
    const faces = [], points = [];
    function face(width, height, map, color, teeth) {
      const edges = panelEdges(width, height, wood ? teeth : [0, 0, 0, 0]);
      const vertices = edges.flat().map(([x, y]) => {
        const [u, v, z] = map(x, y);
        return [(u - v * .75), .39 * u + .52 * v - .92 * z];
      });
      points.push(...vertices);
      const outline = line(vertices) + "Z";
      const side = wood ? '<path d="' + outline + '" transform="translate(0 1.8)" fill="#8a5129" stroke="#57361f" stroke-width=".75"/>' : "";
      faces.push(side + '<path d="' + outline + '" fill="' + color + '" stroke="#654125" stroke-width=".75" stroke-linejoin="round"/>');
    }
    face(w, h, (x, y) => [x, -gap - y*c, y*s], "#b97e42", [-1, 1, 0, 1]);
    face(h, d, (x, y) => [-gap-x*c, y, x*s], "#e5aa66", [-1, 0, -1, 0]);
    face(w, d, (x, y) => [x, y, -gap*.5], "#efc481", [0, 0, 0, 0]);
    face(h, d, (x, y) => [w+gap+x*c, y, x*s], "#b67536", [-1, 0, -1, 0]);
    face(w, h, (x, y) => [x, d+gap+y*c, y*s], "#e4a462", [0, -1, 0, -1]);
    const b = wood ? Math.PI : 2*a;
    face(w, d, (x, y) => [x, -h*c-y*Math.cos(b), h*s + y*Math.sin(b)+gap], "#ffd59b", [0,0,0,0]);
    const xs = points.map(p => p[0]), ys = points.map(p => p[1]);
    const left = Math.min(...xs), top = Math.min(...ys);
    const width = Math.max(...xs) - left, height = Math.max(...ys) - top;
    const scale = Math.min(374 / width, 195 / height);
    return '<g transform="translate(200 108) scale(' + scale + ') translate(' + (-left-width/2) + ' ' + (-top-height/2) + ')">' + faces.join("") + '</g>';
  }
  function hanger(number, x, y) {
    const label = String(number).padStart(2, "0");
    return '<g transform="translate(' + x + ' ' + y + ')">' +
      '<path fill-rule="evenodd" d="M0 37a37 37 0 0 1 74 0v131q0 8-8 8H8q-8 0-8-8ZM16 37a21 21 0 1 0 42 0a21 21 0 1 0-42 0" fill="#edbc80" stroke="#674123" stroke-width="1.5"/>' +
      '<path d="M38 69a15 15 0 1 0 15 15A14 14 0 0 1 38 69m10-2 2 4 4 2-4 1-2 5-1-5-4-1 4-2Z" fill="#53301c"/>' +
      '<text x="37" y="115" font-size="7">NON DISTURBARE</text><text x="37" y="149" font-size="29">' + label + '</text></g>';
  }
  const svg = one("svg", demo);
  const group = one(".choices", demo);
  if (demo.dataset.play === "scatole") {
    const panels = all(".model", demo);
    for (const panel of panels) {
      const slider = one("input", panel);
      const draw = () => { one("svg", panel).innerHTML = model(panel.dataset.model, Number(slider.value)/100); };
      slider.addEventListener("input", draw);
      draw();
    }
    choices(group, i => show(panels, i));
  } else if (demo.dataset.play === "testo-e-simboli") {
    const input = one("input", demo);
    const draw = () => {
      const first = input.valueAsNumber;
      if (!input.validity.valid || !Number.isInteger(first)) return;
      const numbers = [first, first+1, first+2];
      svg.innerHTML = numbers.map((n,i) => hanger(n, 54+i*109, 20)).join("");
      one("output", demo).textContent = numbers.map(n => String(n).padStart(2, "0")).join(" · ");
    };
    input.required = true;
    input.addEventListener("input", draw);
    input.addEventListener("change", () => {
      if (!input.validity.valid) input.value = Math.max(1, Math.min(997, Math.round(input.valueAsNumber || 1)));
      draw();
    });
    draw();
  } else if (demo.dataset.play === "nesting") {
    svg.setAttribute("viewBox", "0 0 990 606");
    svg.innerHTML = '<rect width="990" height="606" rx="5" fill="#986535"/>' +
      '<rect class="offcut" x="754" y="0" width="236" height="606" fill="#354f47"/>' +
      '<text class="offcut" x="872" y="315" font-size="37" fill="#b9f4d8">236 mm</text>' +
      Array.from({length: 30}, (_, i) => hanger(i+1, 14+(i%10)*98, 14+Math.floor(i/10)*196)).join("");
    choices(group, i => {
      svg.classList.toggle("nested", i === 1);
      all("g", svg).forEach((tag, j) => {
        tag.style.transform = "translate(" + (14+(j%10)*(i ? 74 : 98)) + "px," +
          (14+Math.floor(j/10)*(i ? 176 : 196)) + "px)";
      });
      show(all(".response", demo), i);
    });
  } else {
    choices(group, i => {
      // Reproduce the two dimensions from the local screen recording. A round
      // stroke expands 3 mm on each side, leaving the original outline visible.
      const half = i ? 30 : 20;
      const path = 'M-' + half + ' 50V16L0 0 ' + half + ' 16V50Z';
      const outer = i ? '<path d="' + path + '" fill="none" stroke="#f3bd7a" stroke-width="6"/>' : "";
      svg.innerHTML = '<g transform="translate(200 17) scale(3.13)">' + outer +
        '<path d="' + path + '" fill="#f3bd7a" stroke="#8c542d" stroke-width=".45"/>' +
        '<circle cy="10" r="2" fill="#14282c"/><text y="34" font-size="8" fill="#663512"></text>' +
        '<path d="M-' + half + ' 56v3h' + (half*2) + 'v-3" stroke="currentColor" fill="none" stroke-width=".5"/>' +
        '<text y="66" font-size="5" fill="currentColor">' + (half*2) + ' mm</text></g>';
      one("text", svg).textContent = demo.dataset.word;
      show(all(".response", demo), i);
    });
  }
  demo.hidden = false;
})();
