// Shared by every page: helpers for the illustrations, sparks, theme, menus,
// enlarged screenshots, the index of an area page, commands to copy.
window.SL = (() => {
  "use strict";

  const NS = "http://www.w3.org/2000/svg";
  const T = 3; // material thickness of the illustrations, mm
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const locale = document.documentElement.lang === "en" ? "en-GB" : "it-IT";
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const ease = (t) => t * t * (3 - 2 * t);
  const lerp = (a, b, t) => a + (b - a) * t;
  const ramp = (v, from, length) => clamp((v - from) / length);
  const fmt = (v, digits = 0) =>
    v.toLocaleString(locale, { minimumFractionDigits: digits, maximumFractionDigits: digits });
  const fill = (text, values) => text.replace(/\{(\w+)\}/g, (_, key) => values[key]);

  function svgEl(name, attrs = {}, parent) {
    const node = document.createElementNS(NS, name);
    for (const key in attrs) node.setAttribute(key, attrs[key]);
    if (parent) parent.appendChild(node);
    return node;
  }
  function div(className, parent) {
    const node = document.createElement("div");
    node.className = className;
    if (parent) parent.appendChild(node);
    return node;
  }

  // One edge with finger joints. g: 1 tabs outward, -1 notches inward, 0 straight.
  function edge(points, x, y, dx, dy, nx, ny, length, g) {
    let count = Math.max(3, Math.round(length / 12));
    if (count % 2 === 0) count += 1;
    const step = length / count;
    for (let i = 0; i < count; i += 1) {
      const level = g && i % 2 === 1 ? g * T : 0;
      const a = i * step, b = (i + 1) * step;
      points.push([x + dx * a + nx * level, y + dy * a + ny * level]);
      points.push([x + dx * b + nx * level, y + dy * b + ny * level]);
    }
  }
  // The four edges of a box panel (top, right, bottom, left) as point lists.
  function panelEdges(w, h, [top, right, bottom, left]) {
    const e = [[], [], [], []];
    edge(e[0], 0, 0, 1, 0, 0, -1, w, top);
    edge(e[1], w, 0, 0, 1, 1, 0, h, right);
    edge(e[2], w, h, -1, 0, 0, 1, w, bottom);
    edge(e[3], 0, h, 0, -1, -1, 0, h, left);
    return e;
  }
  const line = (points) => "M" + points.map((q) => q[0].toFixed(2) + " " + q[1].toFixed(2)).join("L");
  // Outline of a box panel, simplified for illustration.
  const panel = (w, h, g) => line(panelEdges(w, h, g).flat()) + "Z";

  // ---- sparks, painted on one fixed canvas ------------------------------

  // The canvas is made on the first spark: most pages never light one.
  let canvas = null, ctx = null;
  let sparks = [], loop = 0;

  function sizeCanvas() {
    if (!canvas) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = innerWidth * ratio;
    canvas.height = innerHeight * ratio;
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  }

  function emit(x, y, count) {
    if (reduce || y < 0 || y > innerHeight) return;
    if (!canvas) {
      canvas = document.createElement("canvas");
      canvas.id = "sparks";
      canvas.setAttribute("aria-hidden", "true");
      document.body.appendChild(canvas);
      ctx = canvas.getContext("2d");
      sizeCanvas();
    }
    for (let i = 0; i < count; i += 1) {
      const angle = -Math.PI / 2 + (Math.random() - 0.5) * 2.8;
      const speed = 1 + Math.random() * 5;
      sparks.push({ x, y, vx: Math.cos(angle) * speed, vy: Math.sin(angle) * speed, life: 1, fade: 0.018 + Math.random() * 0.04 });
    }
    if (sparks.length > 500) sparks.splice(0, sparks.length - 500);
    if (!loop) loop = requestAnimationFrame(draw);
  }

  function draw() {
    ctx.clearRect(0, 0, innerWidth, innerHeight);
    // Additive light on the dark bench; on paper the sparks are drawn as ink.
    const paper = document.documentElement.dataset.theme === "light";
    ctx.globalCompositeOperation = paper ? "source-over" : "lighter";
    ctx.lineCap = "round";
    sparks = sparks.filter((s) => s.life > 0);
    for (const s of sparks) {
      const px = s.x, py = s.y;
      s.vy += 0.17;
      s.x += s.vx;
      s.y += s.vy;
      s.life -= s.fade;
      ctx.strokeStyle = paper
        ? `rgba(${Math.round(190 + 50 * s.life)}, ${Math.round(40 + 90 * s.life)}, 0, ${clamp(s.life)})`
        : `rgba(255, ${Math.round(120 + 135 * s.life)}, ${Math.round(40 + 160 * s.life * s.life)}, ${clamp(s.life)})`;
      ctx.lineWidth = 0.6 + 1.7 * s.life;
      ctx.beginPath();
      ctx.moveTo(px, py);
      ctx.lineTo(s.x, s.y);
      ctx.stroke();
    }
    loop = sparks.length ? requestAnimationFrame(draw) : 0;
    if (!loop) ctx.clearRect(0, 0, innerWidth, innerHeight);
  }

  // ---- recordings ---------------------------------------------------------

  // Of the two recordings of a figure only the one of the theme in use is
  // shown: it plays while it is in view, unless motion is unwelcome.
  const films = [...document.querySelectorAll(".film video")];
  const inView = new Set();
  function rollFilms() {
    for (const film of films) {
      if (!reduce && inView.has(film.parentElement) && film.offsetParent) film.play().catch(() => {});
      else film.pause();
    }
  }
  if (films.length && "IntersectionObserver" in window) {
    const watcher = new IntersectionObserver((entries) => {
      for (const entry of entries) inView[entry.isIntersecting ? "add" : "delete"](entry.target);
      rollFilms();
    }, { threshold: 0.4 });
    for (const figure of new Set(films.map((film) => film.parentElement))) watcher.observe(figure);
  }

  // ---- theme and menus ---------------------------------------------------

  document.getElementById("theme").addEventListener("click", () => {
    const root = document.documentElement;
    root.dataset.theme = root.dataset.theme === "light" ? "dark" : "light";
    try { localStorage.setItem("theme", root.dataset.theme); } catch (error) { /* private mode */ }
    rollFilms();
  });

  const top = document.querySelector(".top"), burger = document.getElementById("burger");
  const menus = [...document.querySelectorAll(".menu")];
  const narrow = matchMedia("(max-width: 1100px)");
  const menuLabel = burger.textContent;
  let pinned = null, hoverTimer;

  function openMenu(menu, pin = false) {
    clearTimeout(hoverTimer);
    pinned = pin ? menu : null;
    for (const other of menus) {
      other.classList.toggle("open", other === menu);
      other.firstElementChild.setAttribute("aria-expanded", other === menu);
    }
  }
  for (const menu of menus) {
    const trigger = menu.firstElementChild;
    // Hover previews the links. A click keeps them open while the pointer
    // crosses other headings, and only an explicit link changes the page.
    trigger.addEventListener("click", () => {
      openMenu(pinned === menu ? null : menu, true);
      if (narrow.matches && pinned) menu.parentElement.scrollTop = menu.offsetTop;
    });
    menu.addEventListener("pointerenter", (event) => {
      if (narrow.matches || pinned || event.pointerType !== "mouse") return;
      clearTimeout(hoverTimer);
      hoverTimer = setTimeout(() => openMenu(menu), 100);
    });
    menu.addEventListener("pointerleave", (event) => {
      if (narrow.matches || pinned || event.pointerType !== "mouse") return;
      clearTimeout(hoverTimer);
      if (!menu.querySelector(".panel:focus-within")) hoverTimer = setTimeout(() => openMenu(null), 180);
    });
  }
  function setNavigation(open) {
    openMenu(null);
    if (top.classList.contains("open") === open) return;
    top.classList.toggle("open", open);
    burger.setAttribute("aria-expanded", open);
    burger.setAttribute("aria-label", open ? burger.dataset.close : menuLabel);
    burger.firstElementChild.textContent = open ? burger.dataset.close : menuLabel;
    if (open) top.querySelector(".menubar").scrollTop = 0;
  }
  narrow.addEventListener("change", () => setNavigation(false));
  burger.addEventListener("click", () => setNavigation(!top.classList.contains("open")));
  addEventListener("keydown", (event) => {
    if (event.key !== "Escape") return;
    if (top.classList.contains("open")) burger.focus();
    else top.querySelector(".menu.open:focus-within > button")?.focus();
    setNavigation(false);
  });
  top.addEventListener("focusout", (event) => {
    const next = event.relatedTarget;
    if (!next) return;
    if (!next.closest(".menubar") && next !== burger) setNavigation(false);
    else if (!narrow.matches && !next.closest(".menu.open")) openMenu(null);
  });
  addEventListener("click", (event) => {
    if (!event.target.closest(".menubar, #burger") || event.target.closest(".menubar a")) setNavigation(false);
  });

  // ---- screenshots, enlarged in the page --------------------------------

  const box = document.getElementById("lightbox");
  if (box && box.showModal) {
    const picture = box.querySelector("img"), scale = box.querySelector(".scale");
    const frame = box.querySelector(".frame");
    function sizePicture(actual) {
      frame.classList.toggle("actual", actual);
      scale.setAttribute("aria-pressed", actual);
      frame.tabIndex = actual ? 0 : -1;
    }
    scale.addEventListener("click", () => sizePicture(!frame.classList.contains("actual")));
    function checkSize() {
      scale.hidden = picture.naturalWidth <= innerWidth * .96 && picture.naturalHeight <= innerHeight * .94;
      if (scale.hidden) sizePicture(false);
    }
    picture.addEventListener("load", checkSize);
    addEventListener("resize", () => { if (box.open) checkSize(); });
    addEventListener("click", (event) => {
      const link = event.target.closest(".shot a");
      if (!link || event.metaKey || event.ctrlKey || event.shiftKey) return;
      event.preventDefault();
      sizePicture(false);
      scale.hidden = true;
      picture.src = link.href;
      picture.alt = link.querySelector("img").alt;
      box.showModal();
    });
    // At actual size the picture is a scrollable surface, including on phones.
    box.addEventListener("click", (event) => {
      if (event.target === box || (event.target === picture && !frame.classList.contains("actual"))) box.close();
    });
  }

  // ---- area pages: the index marks the group in view -----------------------

  const local = document.querySelector(".local");
  if (local) {
    const row = local.querySelector(".more"), links = [...local.querySelectorAll("a")];
    const groups = links.map((link) => document.getElementById(link.hash.slice(1)));
    const shortcuts = [...top.querySelectorAll('.entry[aria-current="page"] + .nav-links a')];
    let shown = null, waiting = 0;
    const mark = () => {
      waiting = 0;
      // The group in view is the last one whose heading has passed the bar.
      const line = local.getBoundingClientRect().bottom + 90;
      let current = null;
      groups.forEach((group, i) => { if (group.getBoundingClientRect().top <= line) current = links[i]; });
      if (current === shown) return;
      if (shown) shown.removeAttribute("aria-current");
      for (const link of shortcuts) {
        if (link.hash === current?.hash) link.setAttribute("aria-current", "location");
        else link.removeAttribute("aria-current");
      }
      shown = current;
      if (!shown) return;
      shown.setAttribute("aria-current", "location");
      // On a phone the row scrolls sideways: keep the marked button in it.
      row.scrollLeft = shown.offsetLeft - row.offsetLeft - 18;
    };
    addEventListener("scroll", () => { if (!waiting) waiting = requestAnimationFrame(mark); }, { passive: true });
    mark();
  }

  // ---- commands that can be copied ----------------------------------------

  if (navigator.clipboard) {
    for (const button of document.querySelectorAll(".copy")) {
      const label = button.textContent, code = button.nextElementSibling;
      button.hidden = false;
      button.addEventListener("click", () => {
        navigator.clipboard.writeText(code.textContent).then(() => {
          button.textContent = button.dataset.done;
          setTimeout(() => { button.textContent = label; }, 1600);
        }, () => {
          // The browser refused: leave the commands selected, ready to copy by hand.
          const range = document.createRange();
          range.selectNodeContents(code);
          getSelection().removeAllRanges();
          getSelection().addRange(range);
        });
      });
    }
  }

  addEventListener("resize", sizeCanvas);
  // The canvas is fixed to the window: sparks in flight follow the page, so
  // they never hang over the text that scrolls in.
  let scrolled = scrollY;
  addEventListener("scroll", () => {
    for (const s of sparks) s.y -= scrollY - scrolled;
    scrolled = scrollY;
  }, { passive: true });

  return { T, reduce, clamp, ease, lerp, ramp, fmt, fill, svgEl, div, panel, panelEdges, line, emit };
})();
