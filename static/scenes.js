// Area pages: one small scene on a 200 × 120 mm plywood sheet. The finished
// drawing appears immediately. Its construction can be replayed on request.
// Each scene is a list of timed acts over t in 0..1. Illustrations only.
(() => {
  "use strict";

  const host = document.querySelector("[data-scene]");
  if (!host) return;
  const { reduce, clamp, ease, lerp, ramp, fmt, fill, svgEl, panel, emit } = SL;
  const TXT = JSON.parse(document.getElementById("strings").textContent);
  const W = 200, H = 120;

  const svg = svgEl("svg", { viewBox: `0 0 ${W} ${H}` }, host);
  svgEl("rect", { class: "wood-rect", width: W, height: H, rx: 1.5 }, svg);
  for (let i = 1; i < 8; i += 1) {
    const y = (H * i) / 8, bend = i % 2 ? 1.6 : -1.6;
    svgEl("path", { class: "grain", d: `M2 ${y}Q${W / 2} ${y + bend} ${W - 2} ${y}` }, svg);
  }

  const acts = [];
  let head = null;

  const group = (markup, attrs = {}) => {
    const g = svgEl("g", attrs, svg);
    g.innerHTML = markup;
    return g;
  };
  // Draws a path between t0 and t1. laser: "hot" (sparks), "cold", "red" or none.
  function trace(d, cls, t0, t1, laser) {
    const path = svgEl("path", { d, class: cls }, svg);
    const length = path.getTotalLength();
    path.style.strokeDasharray = length;
    acts.push((t) => {
      const k = ramp(t, t0, t1 - t0);
      path.style.strokeDashoffset = length * (1 - k);
      if (laser && k > 0 && k < 1) {
        const p = path.getPointAtLength(length * k);
        head = { x: p.x, y: p.y, kind: laser };
      }
    });
    return path;
  }
  function fade(node, t0, t1, out) {
    acts.push((t) => { node.style.opacity = ramp(t, t0, t1 - t0) * (out ? 1 - ramp(t, out, 0.04) : 1); });
    return node;
  }
  const text = (x, y, content, cls = "", anchor = "start") => {
    const node = svgEl("text", { x, y, class: cls, "text-anchor": anchor }, svg);
    node.textContent = content;
    return node;
  };
  const circle = (cx, cy, r) => `M${cx - r} ${cy}a${r} ${r} 0 1 0 ${2 * r} 0a${r} ${r} 0 1 0 ${-2 * r} 0Z`;
  function star(cx, cy, R, r, tips) {
    const pts = [];
    for (let i = 0; i < tips * 2; i += 1) {
      const a = -Math.PI / 2 + (i * Math.PI) / tips, q = i % 2 ? r : R;
      pts.push((cx + q * Math.cos(a)).toFixed(2) + " " + (cy + q * Math.sin(a)).toFixed(2));
    }
    return "M" + pts.join("L") + "Z";
  }

  const scenes = {
    // A project: a row for every Job, its pages side by side; then one more
    // page is added to the last Job.
    pagine() {
      const marks = [
        (x, y) => star(x, y, 7, 3, 5),
        (x, y) => circle(x, y, 6.5),
        (x, y) => `M${x - 9} ${y - 6}h18v12h-18Z`,
        (x, y) => `M${x - 9} ${y + 6}L${x} ${y - 8}L${x + 9} ${y + 6}Z`,
      ];
      const lines = ["l-red", "l-blue", "l-green"];
      [3, 1, 2].forEach((count, row) => {
        const y = 10 + row * 35, t0 = 0.03 + row * 0.2;
        fade(text(7, y + 15, "Job " + (row + 1)), t0, t0 + 0.05);
        for (let i = 0; i < count; i += 1) {
          const x = 32 + i * 42, t = t0 + 0.04 + i * 0.05;
          fade(group(`<rect class="node" x="${x}" y="${y}" width="36" height="26" rx="1"/>`), t, t + 0.05);
          trace(marks[(row + i) % marks.length](x + 18, y + 13), lines[row], t + 0.05, t + 0.14);
        }
      });
      fade(text(196, 55, TXT.s_job_row, "", "end"), 0.3, 0.36);
      fade(text(196, 63, TXT.s_page_col, "", "end"), 0.36, 0.42);
      fade(group('<rect class="dash" x="116" y="80" width="36" height="26" rx="1"/><path class="thin" d="M130 93h8M134 89v8"/>'), 0.74, 0.8);
      fade(text(196, 95, TXT.s_page_add, "", "end"), 0.8, 0.86);
    },

    disegnare() {
      trace("M22 16h36a6 6 0 0 1 6 6v20a6 6 0 0 1 -6 6h-36a6 6 0 0 1 -6 -6v-20a6 6 0 0 1 6 -6Z", "pencil", 0, 0.14, "cold");
      trace(star(100, 33, 20, 9, 5), "pencil", 0.14, 0.3, "cold");
      trace("M18 100C44 62 78 116 112 84", "pencil", 0.3, 0.44, "cold");
      fade(group('<path class="thin" d="M18 100L44 62M112 84L78 116"/><rect class="node" x="16.5" y="98.5" width="3" height="3"/><rect class="node" x="110.5" y="82.5" width="3" height="3"/><circle class="node" cx="44" cy="62" r="1.4"/><circle class="node" cx="78" cy="116" r="1.4"/>'), 0.44, 0.52);
      for (let i = 0; i < 8; i += 1) {
        fade(group(`<ellipse class="pencil" cx="160" cy="44" rx="5.5" ry="14" transform="rotate(${i * 45} 160 62)"/>`), 0.55 + i * 0.04, 0.6 + i * 0.04);
      }
      fade(text(22, 58, TXT.s_shapes), 0.12, 0.18);
      fade(text(18, 112, TXT.s_nodes), 0.46, 0.52);
      fade(text(142, 106, TXT.s_copies), 0.82, 0.88);
    },

    "testo-e-simboli"() {
      group('<defs><path id="arc" d="M24 52A120 120 0 0 1 176 52"/></defs>');
      trace("M24 52A120 120 0 0 1 176 52", "thin", 0, 0.15, "cold");
      const onPath = group('<text class="big"><textPath href="#arc" startOffset="50%" text-anchor="middle">SparkLine Studio</textPath></text>');
      fade(onPath, 0.12, 0.25);
      acts.push((t) => onPath.querySelector("textPath").setAttribute("startOffset", lerp(30, 50, ease(ramp(t, 0.12, 0.2))) + "%"));
      const numbers = [];
      for (let i = 0; i < 3; i += 1) {
        const g = group(`<rect class="solid-blue" x="${16 + i * 60}" y="70" width="48" height="26" rx="4"/><circle class="pencil" cx="${23 + i * 60}" cy="83" r="2"/><text class="big" x="${44 + i * 60}" y="86.5" text-anchor="middle"></text>`);
        numbers.push(g.querySelector("text"));
        fade(g, 0.35 + i * 0.1, 0.42 + i * 0.1);
      }
      acts.push((t) => numbers.forEach((node, i) => { node.textContent = "N. 00" + (i + 1 + Math.floor(ramp(t, 0.68, 0.2) * 3)); }));
      fade(text(100, 62, TXT.s_text_path, "", "middle"), 0.2, 0.28);
      fade(text(16, 108, TXT.s_series), 0.6, 0.68);
    },

    importare() {
      const files = [["SVG", "l-blue"], ["PDF", "l-red"], ["LBRN2", "l-green"]];
      const shapes = [
        "M88 30C104 6 132 12 138 34C120 44 100 42 88 30ZM88 30L138 34",
        "M92 50h60v28h-60Z" + circle(100, 58, 2.5) + circle(144, 58, 2.5) + circle(100, 70, 2.5) + circle(144, 70, 2.5),
        star(104, 100, 12, 5, 6) + circle(136, 100, 10),
      ];
      files.forEach(([label, cls], i) => {
        const y = 22 + i * 34, t0 = 0.05 + i * 0.26;
        fade(group(`<rect class="panel-dark" x="14" y="${y}" width="34" height="18" rx="2"/><text class="light" x="31" y="${y + 11.5}" text-anchor="middle">${label}</text>`), t0, t0 + 0.05);
        trace(`M52 ${y + 9}H78`, "thin", t0 + 0.04, t0 + 0.09);
        trace(shapes[i], cls, t0 + 0.08, t0 + 0.24, "cold");
      });
      fade(text(160, 34, TXT.s_colors), 0.3, 0.36);
      fade(text(160, 66, TXT.s_pages), 0.56, 0.62);
      fade(text(160, 100, TXT.s_layers), 0.82, 0.88);
    },

    scatole() {
      const w = 62, d = 40, h = 20, G = 5, x0 = 22, y0 = 8;
      const pieces = [
        [panel(w, d, [1, 1, 1, 1]), x0 + h + G, y0 + h + G],
        [panel(w, h, [0, 1, -1, 1]), x0 + h + G, y0],
        [panel(w, h, [-1, 1, 0, 1]), x0 + h + G, y0 + h + d + 2 * G],
        [panel(h, d, [-1, -1, -1, 0]), x0, y0 + h + G],
        [panel(h, d, [-1, 0, -1, -1]), x0 + h + w + 2 * G, y0 + h + G],
        [panel(h, d, [0, 1, 0, 0]), x0 + 2 * h + w + 3 * G + 4, y0 + h + G],
      ];
      pieces.forEach(([path, x, y], i) => {
        const moved = path.replace(/(-?[\d.]+) (-?[\d.]+)/g, (_, a, b) => (Number(a) + x).toFixed(2) + " " + (Number(b) + y).toFixed(2));
        svgEl("path", { d: moved, class: "thin" }, svg);
        trace(moved, "l-line", 0.05 + i * 0.14, 0.19 + i * 0.14, "hot");
      });
      fade(text(x0 + h + G + w / 2, y0 + 2 * h + d + 2 * G + 9, "62 mm", "", "middle"), 0, 0.05);
      fade(text(196, 24, TXT.s_joints, "", "end"), 0.2, 0.26);
      fade(text(196, 96, TXT.s_dividers, "", "end"), 0.78, 0.84);
    },

    // Scattered pieces pack into one block: half the sheet stays free and the
    // edges two pieces have in common are cut once.
    nesting() {
      const L = "M0 0h52v24h-26v48h-26Z", tri = "M0 44H44L0 0Z", bar = "M0 0h44v26h-44Z";
      const items = [
        [L, 52, 72, [6, 42, -10], [8, 8, 0]],
        [L, 52, 72, [140, 40, 192], [8, 32, 180]],
        [tri, 44, 44, [64, 70, 15], [60, 8, 0]],
        [tri, 44, 44, [100, 12, 165], [60, 8, 180]],
        [bar, 44, 26, [150, 8, 10], [60, 52, 0]],
        [bar, 44, 26, [48, 2, -6], [60, 78, 0]],
        ["M0 0h22v48h-22Z", 22, 48, [108, 46, 90], [104, 8, 0]],
        ["M0 0h22v20h-22Z", 22, 20, [70, 36, 20], [104, 84, 0]],
        [circle(12, 12, 12), 24, 24, [8, 6, 0], [105, 58, 0]],
      ];
      items.forEach(([d, w, h, from, to], i) => {
        const g = group(`<path class="solid-blue" d="${d}"/>`);
        acts.push((t) => {
          const k = ease(clamp(ramp(t, 0.1, 0.4) * 1.5 - i * 0.055));
          g.setAttribute("transform", `translate(${lerp(from[0], to[0], k)} ${lerp(from[1], to[1], k)}) rotate(${lerp(from[2], to[2], k)} ${w / 2} ${h / 2})`);
        });
      });
      const shared = "M34 32V80M34 32H60M8 80H34M60 8V104M60 8L104 52M60 52H104M60 78H104M104 8V56M104 84V104";
      const length = svgEl("path", { d: shared, style: "opacity:0" }, svg).getTotalLength();
      fade(group('<rect class="dash" x="134" y="8" width="58" height="104" rx="1.5"/>'), 0.5, 0.56);
      fade(text(139, 20, TXT.s_material), 0.5, 0.56);
      fade(group(`<path class="shared-line" d="${shared}"/>`), 0.58, 0.64, 0.82);
      fade(text(139, 92, TXT.s_shared), 0.6, 0.66);
      fade(text(139, 99, TXT.s_once), 0.6, 0.66);
      fade(text(139, 106, fill(TXT.s_saved, { mm: fmt(length) })), 0.66, 0.72);
      trace(shared, "l-line", 0.68, 0.82, "hot");
      trace("M8 8H126V56H104V84H126V104H8Z" + circle(117, 70, 12), "l-line", 0.82, 0.98, "hot");
    },

    lavorazione() {
      const rows = [["00", "#3a3d42", TXT.s_fill, "3000 · 18 %"], ["01", "#1f6fb5", TXT.s_line, "600 · 70 %"], ["02", "#c0392b", TXT.s_line, "350 · 90 %"]];
      rows.forEach(([id, color, mode, values], i) => {
        const y = 14 + i * 14;
        fade(group(`<rect x="124" y="${y}" width="10" height="8" rx="1.2" fill="${color}"/><text class="light" x="129" y="${y + 5.8}" text-anchor="middle" style="font-size:3.6px">${id}</text><text x="138" y="${y + 6}">${mode}</text><text x="164" y="${y + 6}">${values}</text>`), 0.02 + i * 0.04, 0.08 + i * 0.04);
      });
      let hatch = "";
      for (let y = 26; y <= 54; y += 2.4) {
        const half = Math.sqrt(Math.max(0, 15 * 15 - (y - 40) * (y - 40)));
        hatch += `M${(38 - half).toFixed(1)} ${y}H${(38 + half).toFixed(1)}`;
      }
      svgEl("path", { d: circle(38, 40, 15) + star(84, 40, 17, 8, 5) + "M20 70h82v32h-82Z", class: "thin" }, svg);
      trace(hatch, "l-line", 0.14, 0.42, "hot");
      trace(star(84, 40, 17, 8, 5), "l-blue", 0.42, 0.62, "hot");
      trace("M20 70h82v32h-82Z", "l-red", 0.62, 0.9, "hot");
      svgEl("path", { d: "M124 100H190", class: "thin" }, svg);
      trace("M124 100H190", "l-line", 0.14, 0.9);
      const time = text(124, 94, "");
      acts.push((t) => { time.textContent = TXT.s_preview + " " + fmt(ramp(t, 0.14, 0.76) * 100) + " %"; });
    },

    macchina() {
      group('<rect class="panel-dark" x="12" y="12" width="126" height="96" rx="2"/><path class="dash" style="stroke:#ff8080" d="M44 36H112V84H44Z"/>');
      const beam = svgEl("path", { class: "thin", d: "M12 0H138", style: "stroke:#8fa3b8;stroke-width:1.4" }, svg);
      const carriage = svgEl("rect", { width: 9, height: 6, rx: 1, fill: "#8fa3b8" }, svg);
      const leg = (d) => { const path = svgEl("path", { d, style: "opacity:0" }, svg); return [path, path.getTotalLength()]; };
      const legs = [[leg("M132 20L16 104"), 0.03, 0.22], [leg("M16 104L44 36"), 0.34, 0.1], [leg("M44 36H112V84H44Z"), 0.45, 0.42]];
      const xy = text(146, 30, ""), status = text(146, 44, "");
      acts.push((t) => {
        let p = { x: 132, y: 20 };
        for (const [[path, length], from, span] of legs) {
          if (t >= from) p = path.getPointAtLength(length * ease(ramp(t, from, span)));
        }
        beam.setAttribute("transform", `translate(0 ${p.y})`);
        carriage.setAttribute("x", p.x - 4.5);
        carriage.setAttribute("y", p.y - 3);
        head = { x: p.x, y: p.y, kind: "red" };
        xy.textContent = `X ${fmt(p.x - 16, 1)}  Y ${fmt(104 - p.y, 1)}`;
        status.textContent = t < 0.26 ? TXT.s_homing : t < 0.45 ? TXT.s_ready : t < 0.87 ? TXT.s_frame : TXT.s_ready;
      });
      fade(group(`<text x="146" y="90">GRBL · grblHAL</text><text x="146" y="97">FluidNC</text>`), 0, 0.06);
    },

    assistente() {
      group('<rect class="panel-dark" x="112" y="14" width="78" height="92" rx="3"/>');
      const ask = text(118, 30, "", "light"), ask2 = text(118, 37, "", "light");
      const reply = fade(group(`<rect x="116" y="52" width="70" height="20" rx="2.5" fill="#23303d"/><text class="light" x="120" y="60.5">${TXT.s_ai_done}</text><text class="light" x="120" y="67.5">${TXT.s_ai_undo}</text>`), 0.7, 0.78);
      reply.style.opacity = 0;
      const full = TXT.s_ai_ask, split = full.lastIndexOf(" ", 26);
      acts.push((t) => {
        const typed = full.slice(0, Math.round(ramp(t, 0.06, 0.28) * full.length));
        ask.textContent = typed.slice(0, split);
        ask2.textContent = typed.slice(split + 1);
      });
      trace("M58 30C66 40 66 52 58 60C50 52 50 40 58 30Z", "pencil", 0, 0.05);
      for (let i = 1; i < 6; i += 1) {
        fade(group(`<path class="pencil" d="M58 30C66 40 66 52 58 60C50 52 50 40 58 30Z" transform="rotate(${i * 60} 58 62)"/>`), 0.4 + i * 0.05, 0.46 + i * 0.05);
      }
      fade(group('<circle class="thin" cx="58" cy="62" r="34" stroke-dasharray="2 2"/>'), 0.38, 0.44, 0.74);
    },

    // Two shapes become one, gain a parallel contour, and a square gets fillets.
    modificare() {
      const union = "M20 30H60.83A22 22 0 1 1 60.83 70H20Z";
      trace("M20 30h50v40h-50Z", "pencil", 0, 0.1, "cold");
      trace(circle(70, 50, 22), "pencil", 0.1, 0.2, "cold");
      trace(union, "l-blue", 0.22, 0.42, "cold");
      fade(text(20, 88, TXT.s_union), 0.24, 0.3);
      trace("M15 25H59.8A27 27 0 1 1 59.8 75H15Z", "l-green", 0.44, 0.54, "cold");
      fade(text(20, 96, TXT.s_offset), 0.45, 0.5);
      trace("M124 28h40v40h-40Z", "pencil", 0.02, 0.14);
      fade(group('<circle class="node" cx="124" cy="28" r="1.4"/><circle class="node" cx="164" cy="28" r="1.4"/><circle class="node" cx="164" cy="68" r="1.4"/><circle class="node" cx="124" cy="68" r="1.4"/>'), 0.5, 0.56, 0.76);
      trace("M133 28h22a9 9 0 0 1 9 9v22a9 9 0 0 1 -9 9h-22a9 9 0 0 1 -9 -9v-22a9 9 0 0 1 9 -9Z", "l-blue", 0.56, 0.74, "cold");
      fade(text(124, 80, TXT.s_fillet), 0.58, 0.64);
      trace(union, "l-line", 0.78, 0.97, "hot");
    },

    // A picture is engraved as dots, or traced into paths.
    immagini() {
      fade(group('<defs><linearGradient id="tone"><stop offset="0" stop-color="#333"/><stop offset="1" stop-color="#e6e6e6"/></linearGradient></defs><rect x="16" y="20" width="50" height="50" fill="url(#tone)"/><circle cx="46" cy="42" r="14" fill="#1d1d1d"/>'), 0, 0.06);
      fade(text(16, 80, TXT.s_photo), 0.02, 0.08);
      trace("M68 45H76", "thin", 0.08, 0.12);
      let dots = "";
      for (let j = 0; j < 20; j += 1) {
        for (let i = 0; i < 20; i += 1) {
          const x = 78 + i * 2.5, y = 21.25 + j * 2.5;
          const inside = Math.hypot(x + 1 - 108, y - 42) < 14;
          if (inside || (i * 7 + j * 13) % 20 < 17 - i) dots += `M${x} ${y}h1.6`;
        }
      }
      trace(dots, "l-line", 0.14, 0.56, "hot");
      fade(text(78, 80, TXT.s_dither), 0.14, 0.2);
      trace("M130 45H138", "thin", 0.56, 0.6);
      trace("M140 20h50v50h-50Z" + circle(170, 42, 14), "l-blue", 0.6, 0.86, "cold");
      fade(group('<circle class="node" cx="156" cy="42" r="1.4"/><circle class="node" cx="184" cy="42" r="1.4"/><circle class="node" cx="170" cy="28" r="1.4"/><circle class="node" cx="170" cy="56" r="1.4"/>'), 0.86, 0.92);
      fade(text(140, 80, TXT.s_trace), 0.6, 0.66);
    },
  };

  const build = scenes[host.dataset.scene];
  if (!build) return;
  build();
  const dot = svgEl("circle", { r: 1.5, class: "head" }, svg);

  function frame(t) {
    head = null;
    for (const act of acts) act(t);
    dot.style.opacity = head ? 1 : 0;
    if (!head) return;
    dot.setAttribute("cx", head.x);
    dot.setAttribute("cy", head.y);
    dot.setAttribute("class", "head" + (head.kind === "cold" ? " cold" : head.kind === "red" ? " red" : ""));
    if (head.kind === "hot") {
      const r = dot.getBoundingClientRect();
      emit(r.left + r.width / 2, r.top + r.height / 2, 2);
    }
  }

  // ?t=0.8 freezes the scene on one frame, for screenshots and checks.
  const still = new URLSearchParams(location.search).get("t");
  if (reduce || still !== null) { frame(still === null ? 1 : clamp(Number(still))); return; }
  const DURATION = 4800;
  let started = 0, playing = false;
  const tick = (now) => {
    const t = clamp((now - started) / DURATION);
    frame(t);
    if (t < 1) requestAnimationFrame(tick);
    else playing = false;
  };
  const play = () => {
    if (playing) return;
    playing = true;
    started = performance.now();
    requestAnimationFrame(tick);
  };
  // Until it plays, the sheet shows the finished drawing, not an empty one.
  frame(1);
  const replay = document.createElement("button");
  replay.type = "button";
  replay.className = "replay";
  replay.textContent = host.dataset.replay;
  host.removeAttribute("role");
  host.append(replay);
  replay.addEventListener("click", play);
  svg.addEventListener("click", play);
})();
