// Home page. One pinned 3D stage; the scroll position drives a single timeline
// (tau) along which the same objects are drawn, nested on the sheet, previewed,
// engraved, cut and assembled. Geometry is in millimetres. Joints, nesting and
// shared cuts are a simplified illustration, not the application's own engines.
(() => {
  "use strict";

  const { T, reduce, clamp, ease, lerp, ramp, fmt, fill, svgEl, div, panelEdges, line, emit } = SL;
  const SHEET = { w: 300, h: 220 };
  const $ = (id) => document.getElementById(id);
  const TXT = JSON.parse($("strings").textContent);

  const state = { w: 100, d: 70, h: 40, n: 2 };
  const scene = $("scene"), stage = $("stage");
  const sections = [...document.querySelectorAll("section[data-layer]")];
  const user = { spin: 0, tilt: 0 };
  let list = [], design, nest, K = 2, heroSeq, cutSeq, parts = {};
  let heroP = reduce ? 1 : 0, lastBurn = -1, pending = 0;

  // ---- geometry ---------------------------------------------------------

  // Every piece gets three poses, all in sheet coordinates: `ex` unfolded for
  // the drawing, `ne` nested on the sheet, `box` around the bottom, ready to
  // fold about its hinge.
  function layouts() {
    const s = state, G = 8 + 2 * T;
    const piece = (id, w, h, g, hinge) => {
      const edges = panelEdges(w, h, g);
      return { id, w, h, hinge, edges, d: line(edges.flat()) + "Z", skip: new Set() };
    };
    const fondo = piece("fondo", s.w, s.d, [1, 1, 1, 1], null);
    const dietro = piece("dietro", s.w, s.h, [0, 1, -1, 1], { axis: "X", at: s.h, angle: -90, shade: 0.9 });
    const davanti = piece("davanti", s.w, s.h, [-1, 1, 0, 1], { axis: "X", at: 0, angle: 90, shade: 1.04 });
    const sx = piece("sx", s.h, s.d, [-1, -1, -1, 0], { axis: "Y", at: s.h, angle: 90, shade: 0.8 });
    const dx = piece("dx", s.h, s.d, [-1, 0, -1, -1], { axis: "Y", at: 0, angle: -90, shade: 0.74 });
    // The second divider is the same piece turned over: its tabs face left.
    const dividers = [];
    if (s.n > 1) dividers.push(piece("div1", s.h, s.d, [0, 1, 0, 0], { axis: "Y", at: s.h, angle: 90, shade: 0.86, divider: 1 }));
    if (s.n > 2) dividers.push(piece("div2", s.h, s.d, [0, 0, 0, 1], { axis: "Y", at: 0, angle: -90, shade: 0.86, divider: 2 }));
    // Not only boxes: a tag with engraved text and a coaster with a circular pattern.
    const tag = { id: "targhetta", w: 64, h: 26, hinge: null, art: "text", skip: new Set(),
      d: "M6 0H58A6 6 0 0 1 64 6V20A6 6 0 0 1 58 26H6A6 6 0 0 1 0 20V6A6 6 0 0 1 6 0ZM6 13a3 3 0 1 0 6 0a3 3 0 1 0 -6 0Z" };
    const coaster = { id: "sottobicchiere", w: 44, h: 44, hinge: null, art: "rose", skip: new Set(),
      d: "M0 22a22 22 0 1 0 44 0a22 22 0 1 0 -44 0Z" };
    list = [fondo, dietro, davanti, sx, dx, ...dividers, tag, coaster];

    // Drawing pose: the box unfolded with gaps, the other objects beside it.
    const fw = T + s.h + G + s.w + G + s.h + dividers.length * (s.h + G) + G + 64 + T;
    const fh = T + s.h + G + s.d + G + s.h + T;
    const fx = (SHEET.w - fw) / 2, fy = (SHEET.h - fh) / 2;
    const xL = fx + T, xB = xL + s.h + G, xR = xB + s.w + G;
    const yK = fy + T, yB = yK + s.h + G, yF = yB + s.d + G;
    const bx = (SHEET.w - s.w) / 2, by = (SHEET.h - s.d) / 2;
    fondo.ex = [xB, yB]; fondo.box = [bx, by];
    dietro.ex = [xB, yK]; dietro.box = [bx, by - s.h];
    davanti.ex = [xB, yF]; davanti.box = [bx, by + s.d];
    sx.ex = [xL, yB]; sx.box = [bx - s.h, by];
    dx.ex = [xR, yB]; dx.box = [bx + s.w, by];
    let x = xR + s.h + G;
    for (const p of dividers) {
      p.ex = [x, yB];
      x += s.h + G;
      p.box = [bx + (p.hinge.divider * s.w) / s.n - (p.hinge.at ? s.h : 0), by];
    }
    const ty = fy + fh / 2 - 42;
    tag.ex = [x, ty];
    tag.box = [SHEET.w / 2 - 32, by + s.d + s.h + 12];
    coaster.ex = [x + 10, ty + 38];
    coaster.box = [bx + s.w + s.h + 12, SHEET.h / 2 - 22];
    design = {
      x: fx - 14, y: fy - 12, w: fw + 28, h: fh + 32,
      dims: [
        [xB, fy + fh + 5, xB + s.w, fy + fh + 5, `${s.w} mm`],
        [fx - 5, yB, fx - 5, yB + s.d, `${s.d} mm`],
        [xL, yB + s.d + T + 5, xL + s.h, yB + s.d + T + 5, `${s.h} mm`],
      ],
      labels: [
        [TXT.label_box, xB + s.w / 2, fy - 3],
        [TXT.label_text, x + 32, ty - 4],
        [TXT.label_array, x + 32, ty + 38 + 44 + 8],
      ],
    };

    // Nested pose: the walls touch the bottom so that tabs sit in notches and
    // the shared lines are cut once; dividers share a straight edge.
    const M = 6, S = 4;
    const cx = M + T + (dividers.length > 1 ? s.h : 0), cy = M + T;
    sx.ne = [cx, cy + s.h];
    fondo.ne = [cx + s.h, cy + s.h];
    dietro.ne = [cx + s.h, cy];
    davanti.ne = [cx + s.h, cy + s.h + s.d];
    dx.ne = [cx + s.h + s.w, cy + s.h];
    if (dividers[0]) dividers[0].ne = [cx + 2 * s.h + s.w, cy + s.h];
    if (dividers[1]) dividers[1].ne = [cx - s.h, cy + s.h];
    const fits = (p) => p.ne[0] - T >= M - 0.01 && p.ne[1] - T >= M - 0.01 &&
      p.ne[0] + p.w + T <= SHEET.w - M + 0.01 && p.ne[1] + p.h + T <= SHEET.h - M + 0.01;
    const cluster = [fondo, dietro, davanti, sx, dx, ...dividers];
    for (const p of cluster) p.placed = fits(p);
    const right = Math.max(...cluster.filter((p) => p.placed).map((p) => p.ne[0] + p.w + T), M);
    const bottom = Math.max(...cluster.filter((p) => p.placed).map((p) => p.ne[1] + p.h + T), M);
    let colY = M + T, rowX = M + T;
    for (const p of [coaster, tag]) {
      p.ne = [right + S, colY];
      p.placed = fits(p);
      if (p.placed) { colY += p.h + S; continue; }
      p.ne = [rowX, bottom + S];
      p.placed = fits(p);
      if (p.placed) rowX += p.w + S;
    }
    const unplaced = list.filter((p) => !p.placed), placed = list.filter((p) => p.placed);
    let uy = T, extra = 0;
    for (const p of unplaced) {
      p.ne = [SHEET.w + 12 + T, uy];
      uy += p.h + 2 * T + 4;
      extra = Math.max(extra, p.w + 2 * T + 14);
    }

    // Shared lines: the second piece of each pair does not cut that edge again.
    const shared = [];
    const pairs = [[fondo, dietro, 2], [fondo, davanti, 0], [fondo, sx, 1], [fondo, dx, 3]];
    if (dividers[0]) pairs.push([dx, dividers[0], 3]);
    if (dividers[1]) pairs.push([sx, dividers[1], 1]);
    for (const [keeper, other, index] of pairs) {
      if (!keeper.placed || !other.placed) continue;
      other.skip.add(index);
      shared.push({ d: line(other.edges[index]), at: other.ne });
    }
    for (const p of list) {
      p.cut = p.edges ? p.edges.filter((_, i) => !p.skip.has(i)).map(line).join("") : p.d;
    }
    const box = { x1: SHEET.w, y1: SHEET.h, x2: 0, y2: 0 };
    for (const p of placed) {
      box.x1 = Math.min(box.x1, p.ne[0] - T); box.y1 = Math.min(box.y1, p.ne[1] - T);
      box.x2 = Math.max(box.x2, p.ne[0] + p.w + T); box.y2 = Math.max(box.y2, p.ne[1] + p.h + T);
    }
    nest = { placed, unplaced, extra, box, shared };
  }

  // ---- building the scene ----------------------------------------------

  const px = (mm) => mm * K + "px";
  const place = (node, x, y, w, h) => {
    node.style.transform = `translate(${(x - SHEET.w / 2) * K}px, ${(y - SHEET.h / 2) * K}px)`;
    if (w !== undefined) { node.style.width = px(w); node.style.height = px(h); }
  };

  function sequence(items, pose, path, length) {
    const start = new Map();
    let total = 0;
    for (const p of items) { start.set(p, total); total += p[length]; }
    return { items, start, total, pose, path, length };
  }

  function build() {
    const fitW = Math.max(design.w, SHEET.w + 2 * nest.extra) + 14;
    const fitH = Math.max(design.h, SHEET.h) + 14;
    K = Math.min(stage.clientWidth / fitW, stage.clientHeight / fitH);
    scene.replaceChildren();

    parts.wood = div("wood", scene);
    parts.holes = svgEl("svg", { viewBox: `0 0 ${SHEET.w} ${SHEET.h}`, preserveAspectRatio: "none" }, parts.wood);
    for (const p of nest.placed) svgEl("path", { d: p.d, transform: `translate(${p.ne[0]} ${p.ne[1]})` }, parts.holes);

    parts.dims = svgEl("svg", { viewBox: `${design.x} ${design.y} ${design.w} ${design.h}` }, scene);
    place(parts.dims, design.x, design.y, design.w, design.h);
    for (const [x1, y1, x2, y2, label] of design.dims) {
      const vertical = x1 === x2;
      svgEl("line", { class: "dimline", x1, y1, x2, y2 }, parts.dims);
      for (const [x, y] of [[x1, y1], [x2, y2]]) {
        svgEl("line", vertical ? { class: "dimline", x1: x - 2, y1: y, x2: x + 2, y2: y } : { class: "dimline", x1: x, y1: y - 2, x2: x, y2: y + 2 }, parts.dims);
      }
      const mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
      const text = svgEl("text", vertical ? { class: "dimtext", x: mx - 3, y: my, transform: `rotate(-90 ${mx - 3} ${my})` } : { class: "dimtext", x: mx, y: my + 7 }, parts.dims);
      text.textContent = label;
    }
    for (const [label, x, y] of design.labels) {
      svgEl("text", { class: "calltext", x, y }, parts.dims).textContent = label;
    }

    const overlay = (className) => {
      const svg = svgEl("svg", { class: className, viewBox: `0 0 ${SHEET.w} ${SHEET.h}` }, scene);
      place(svg, 0, 0, SHEET.w, SHEET.h);
      return svg;
    };
    parts.travel = overlay("travel");
    nest.placed.forEach((p, i) => {
      if (!i) return;
      const q = nest.placed[i - 1];
      svgEl("line", { x1: q.ne[0], y1: q.ne[1], x2: p.ne[0], y2: p.ne[1] }, parts.travel);
    });

    parts.frame = div("frame", scene);
    place(parts.frame, nest.box.x1, nest.box.y1, nest.box.x2 - nest.box.x1, nest.box.y2 - nest.box.y1);

    for (const p of list) {
      p.el = div("piece", scene);
      p.el.style.width = px(p.w + 2 * T);
      p.el.style.height = px(p.h + 2 * T);
      const svg = svgEl("svg", { viewBox: `${-T} ${-T} ${p.w + 2 * T} ${p.h + 2 * T}` }, p.el);
      p.fill = svgEl("path", { d: p.d, class: "fill" }, svg);
      p.arts = [];
      if (p.art) {
        for (const cls of ["art-pencil", "art-burn"]) {
          const g = svgEl("g", { class: cls }, svg);
          if (p.art === "text") {
            svgEl("text", { x: 37, y: 16.2 }, g).textContent = "SparkLine";
          } else {
            for (let i = 0; i < 8; i += 1) svgEl("ellipse", { cx: 22, cy: 11.5, rx: 4.4, ry: 8.5, transform: `rotate(${i * 45} 22 22)` }, g);
            svgEl("circle", { cx: 22, cy: 22, r: 2.6 }, g);
          }
          p.arts.push(g);
        }
      }
      p.pencil = svgEl("path", { d: p.d, class: "pencil" }, svg);
      p.sim = svgEl("path", { d: p.cut, class: "sim" }, svg);
      p.burn = svgEl("path", { d: p.cut, class: "burn" }, svg);
      p.hburn = svgEl("path", { d: p.d, class: "burn" }, svg);
      p.ember = svgEl("path", { d: p.d, class: "ember" }, svg);
      p.len = p.burn.getTotalLength();
      p.hlen = p.hburn.getTotalLength();
      p.sim.style.strokeDasharray = p.burn.style.strokeDasharray = p.len;
      p.hburn.style.strokeDasharray = p.hlen;
    }

    // Shared lines, highlighted above the pieces while nesting is explained.
    parts.shared = overlay("shared");
    for (const edge of nest.shared) svgEl("path", { d: edge.d, transform: `translate(${edge.at[0]} ${edge.at[1]})` }, parts.shared);
    nest.sharedLength = [...parts.shared.children].reduce((sum, path) => sum + path.getTotalLength(), 0);

    parts.dot = div("dot", scene);
    heroSeq = sequence(list, "ex", "hburn", "hlen");
    cutSeq = sequence(nest.placed, "ne", "burn", "len");
    lastBurn = -1;
  }

  // Draws the `key` strokes up to P along the sequence; returns where the head is.
  function progress(seq, P, key, glowing) {
    const at = clamp(P) * seq.total;
    let head = null;
    seq.items.forEach((p, index) => {
      if (at >= seq.start.get(p)) head = { p, index };
    });
    for (const p of list) {
      const start = seq.start.get(p), length = p[seq.length];
      const l = start === undefined ? 0 : clamp(at - start, 0, length);
      p[key].style.strokeDashoffset = length - l;
      if (key !== "sim") {
        const active = glowing && head && head.p === p && l > 0 && l < length;
        if (active) {
          if (p.emberFor !== seq.path) { p.ember.setAttribute("d", p[seq.path].getAttribute("d")); p.emberFor = seq.path; }
          const tail = Math.min(l, 14);
          p.ember.style.strokeDasharray = `${tail} ${length + 20}`;
          p.ember.style.strokeDashoffset = -(l - tail);
        }
        p.ember.style.opacity = active ? 1 : 0;
      }
    }
    if (!head) return null;
    const local = clamp(at - seq.start.get(head.p), 0, head.p[seq.length]);
    const point = head.p[seq.path].getPointAtLength(local);
    const origin = head.p[seq.pose];
    return { x: origin[0] + point.x, y: origin[1] + point.y, at, total: seq.total, index: head.index + 1, count: seq.items.length };
  }

  // ---- the timeline -----------------------------------------------------

  function tau() {
    const mid = innerHeight * (innerWidth <= 860 ? 0.72 : 0.5);
    let t = 0;
    sections.forEach((section, i) => {
      const r = section.getBoundingClientRect();
      if (r.top > mid) return;
      const last = i === sections.length - 1;
      t = i + clamp((mid - r.top) / (last ? innerHeight : r.height), 0, last ? 1.3 : 1);
    });
    return t;
  }

  const said = {};
  const stepLinks = [...document.querySelectorAll("#stepper a")];
  let shownStep = -1;
  function say(id, text, bad) {
    if (said[id] === text) return;
    said[id] = text;
    $(id).textContent = text;
    if (bad !== undefined) $(id).classList.toggle("bad", bad);
  }

  function render() {
    pending = 0;
    const t = tau();
    const N = list.length;

    // Camera: tilted for the hero, flat for the work, tilted again to assemble.
    const flatten = ease(ramp(t, 0.6, 0.4));
    const rise = ease(ramp(t, 4.9, 0.5));
    const tilt = 36 * (1 - flatten) + (56 + user.tilt) * rise;
    const spin = -12 * (1 - flatten) + (-28 - 60 * ramp(t, 5.2, 1.1) + user.spin) * rise;
    scene.style.transform = `scale(${1 + 0.75 * rise}) rotateX(${tilt}deg) rotateZ(${spin}deg)`;
    stage.classList.toggle("grab", t > 5.3);

    // The sheet grows from the drawing page into the 300 × 220 material sheet.
    const pack = ease(ramp(t, 1.8, 0.45));
    const sink = ease(ramp(t, 5.0, 0.45));
    parts.wood.style.width = px(lerp(design.w, SHEET.w, pack));
    parts.wood.style.height = px(lerp(design.h, SHEET.h, pack));
    parts.wood.style.transform =
      `translate3d(${(lerp(design.x, 0, pack) - SHEET.w / 2) * K}px, ${(lerp(design.y, 0, pack) - SHEET.h / 2) * K}px, ${-sink * 60}px)`;
    parts.wood.style.opacity = 1 - sink;
    parts.holes.style.opacity = ramp(t, 4.9, 0.12);
    parts.dims.style.opacity = ramp(t, 0.95, 0.2) * (1 - ramp(t, 1.7, 0.12));
    parts.shared.style.opacity = ramp(t, 2.3, 0.12) * (1 - ramp(t, 2.8, 0.12));

    // Pieces: drawing pose, nested pose, then gathered and folded.
    let wall = 0;
    list.forEach((p, i) => {
      const stagger = (0.4 * i) / N;
      const m = ease(clamp(ramp(t, 1.8, 0.45) * 1.4 - stagger));
      const g = ease(clamp(ramp(t, 4.9, 0.35) * 1.4 - stagger));
      const x = lerp(lerp(p.ex[0], p.ne[0], m), p.box[0], g);
      const y = lerp(lerp(p.ex[1], p.ne[1], m), p.box[1], g);
      let fold = 0, hinge = "";
      if (p.hinge) {
        fold = p.hinge.divider ? ease(ramp(t, 5.55, 0.3)) : ease(clamp(ramp(t, 5.2, 0.4) * 1.5 - wall++ * 0.17));
        const at = (T + p.hinge.at) * K;
        hinge = p.hinge.axis === "X"
          ? ` translateY(${at}px) rotateX(${p.hinge.angle * fold}deg) translateY(${-at}px)`
          : ` translateX(${at}px) rotateY(${p.hinge.angle * fold}deg) translateX(${-at}px)`;
      }
      const z = 0.5 + (p.hinge && p.hinge.divider ? 1.5 * g : 0) + Math.sin(Math.PI * g) * 26;
      p.el.style.transform =
        `translate3d(${(x - T - SHEET.w / 2) * K}px, ${(y - T - SHEET.h / 2) * K}px, ${z}px)` + hinge;
      p.el.classList.toggle("unplaced", !p.placed && m > 0.5 && g < 0.2);
      p.fill.style.opacity = ramp(t, 4.86, 0.08);
      p.el.style.filter = fold > 0 ? `brightness(${lerp(1, p.hinge.shade, fold)})` : "";
    });

    // Strokes and the laser head.
    const simP = ramp(t, 2.9, 0.85), frameP = ramp(t, 4.0, 0.25), cutP = ramp(t, 4.42, 0.45);
    const engraveP = ramp(t, 4.26, 0.15);
    const simOn = t > 2.85 ? 1 - ramp(t, 3.85, 0.15) : 0;
    const sim = progress(cutSeq, simP, "sim", false);
    parts.travel.style.opacity = simOn * 0.9;
    parts.frame.style.opacity = ramp(t, 3.95, 0.05) * (1 - ramp(t, 4.3, 0.1));

    const hero = t < 1.3;
    const heroFade = 1 - ramp(t, 0.6, 0.35);
    const burn = hero ? progress(heroSeq, heroP, "hburn", heroFade > 0) : progress(cutSeq, cutP, "burn", true);
    const engraved = hero ? heroFade * clamp(heroP * 6) : engraveP;
    for (const p of list) {
      p.sim.style.opacity = simOn;
      p.hburn.style.opacity = hero ? heroFade : 0;
      p.burn.style.opacity = hero ? 0 : 1;
      if (p.art) { p.arts[0].style.opacity = 1 - engraved; p.arts[1].style.opacity = engraved; }
    }

    let head = null, mode = "";
    if (hero && heroFade > 0 && heroP > 0 && heroP < 1) { head = burn; mode = "burn"; }
    else if (simOn > 0 && simP > 0 && simP < 1) { head = sim; mode = "sim"; }
    else if (frameP > 0 && frameP < 1) {
      const b = nest.box, w = b.x2 - b.x1, h = b.y2 - b.y1;
      let d = ease(frameP) * 2 * (w + h);
      head = d < w ? { x: b.x1 + d, y: b.y1 }
        : (d -= w) < h ? { x: b.x2, y: b.y1 + d }
        : (d -= h) < w ? { x: b.x2 - d, y: b.y2 }
        : { x: b.x1, y: b.y2 - (d - w) };
      mode = "off";
    } else if (!hero && engraveP > 0 && engraveP < 1) {
      // Raster pass over the engraved pieces, one after the other.
      const arts = nest.placed.filter((p) => p.art);
      if (arts.length) {
        const slot = Math.min(arts.length - 1, Math.floor(engraveP * arts.length));
        const f = engraveP * arts.length - slot, p = arts[slot];
        head = { x: p.ne[0] + p.w * (0.5 + 0.42 * Math.sin(f * 40)), y: p.ne[1] + p.h * (0.2 + 0.6 * f), at: engraveP * 400 };
        mode = "burn";
      }
    } else if (!hero && cutP > 0 && cutP < 1) { head = burn; mode = "burn"; }

    const dot = parts.dot;
    dot.style.opacity = head ? 1 : 0;
    if (head) {
      dot.className = "dot" + (mode === "sim" ? " sim-dot" : mode === "off" ? " off" : "");
      dot.style.transform = `translate3d(${(head.x - SHEET.w / 2) * K}px, ${(head.y - SHEET.h / 2) * K}px, 2px)`;
      if (mode === "burn" && Math.abs(head.at - lastBurn) > 0.4) {
        const r = dot.getBoundingClientRect();
        emit(r.left + r.width / 2, r.top + r.height / 2, hero ? 3 : clamp(Math.abs(head.at - lastBurn) / 6, 2, 9));
        lastBurn = head.at;
      }
    }

    // Words.
    const step = Math.min(5, Math.floor(t));
    say("caption", TXT.captions[step]);
    if (step !== shownStep) {
      shownStep = step;
      stepLinks.forEach((link, i) => {
        if (i + 1 === step) link.setAttribute("aria-current", "step");
        else link.removeAttribute("aria-current");
      });
    }
    if (sim) say("sim-out", fill(TXT.sim, { done: fmt(sim.at), total: fmt(sim.total), index: sim.index, count: sim.count }));
    const b = nest.box;
    say("cut-out", cutP >= 1 ? fill(TXT.cut_done, { total: fmt(cutSeq.total) })
      : cutP > 0 && burn ? fill(TXT.cut_run, { done: fmt(burn.at), total: fmt(burn.total) })
      : engraveP > 0 ? TXT.cut_engrave
      : frameP > 0 ? fill(TXT.cut_frame, { w: fmt(b.x2 - b.x1), h: fmt(b.y2 - b.y1) })
      : TXT.cut_wait);
  }

  function schedule() {
    if (!pending) pending = requestAnimationFrame(render);
  }

  function rebuild() {
    layouts();
    build();
    for (const key of ["w", "d", "h", "n"]) $("o-" + key).textContent = key === "n" ? state[key] : state[key] + " mm";
    $("summary").textContent = fill(TXT.summary, { w: state.w, d: state.d, h: state.h, count: list.length });
    const missing = nest.unplaced.length;
    const full = cutSeq.total + nest.sharedLength;
    const saved = { placed: nest.placed.length, count: list.length, missing,
      shared: fmt(nest.sharedLength), full: fmt(full), cut: fmt(cutSeq.total),
      percent: fmt((100 * nest.sharedLength) / full) };
    say("nest-out", fill(missing ? (missing === 1 ? TXT.nest_missing_one : TXT.nest_missing_many) : TXT.nest_ok, saved), missing > 0);
    say("shared-out", fill(TXT.nest_shared, saved));
    render();
  }

  function animate(duration, frame, done) {
    if (reduce) { frame(1); if (done) done(); return; }
    const t0 = performance.now();
    const tick = (now) => {
      const t = clamp((now - t0) / duration);
      frame(t);
      if (t < 1) requestAnimationFrame(tick);
      else if (done) done();
    };
    requestAnimationFrame(tick);
  }

  // The title is engraved by one pass of the beam as the page opens.
  function engraveTitle() {
    const box = $("engrave");
    if (!box || reduce) return;
    box.style.setProperty("--scan", "0%");
    animate(1500, (t) => {
      const k = t;
      box.style.setProperty("--scan", k * 100 + "%");
      box.style.setProperty("--heat", t < 1 ? 1 : 0.6);
      const r = box.getBoundingClientRect();
      if (t < 1) emit(r.left + r.width * k, r.top + Math.random() * r.height, 2);
    }, () => animate(900, (t) => box.style.setProperty("--heat", 0.6 * (1 - t))));
  }

  // The drawing of the opening is traced once, when the stage comes into view.
  function intro() {
    const startCut = () => animate(6000, (t) => { heroP = t; schedule(); });
    if (reduce || !("IntersectionObserver" in window)) { startCut(); return; }
    const seen = new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) return;
      seen.disconnect();
      startCut();
    }, { threshold: 0.4 });
    seen.observe(stage);
  }

  rebuild();
  engraveTitle();
  intro();

  for (const key of ["w", "d", "h", "n"]) {
    $("i-" + key).addEventListener("input", (event) => {
      state[key] = Number(event.target.value);
      rebuild();
    });
  }
  addEventListener("scroll", schedule, { passive: true });
  addEventListener("resize", rebuild);

  let drag = null;
  stage.addEventListener("pointerdown", (event) => {
    if (!stage.classList.contains("grab")) return;
    drag = { x: event.clientX, y: event.clientY };
    stage.setPointerCapture(event.pointerId);
  });
  stage.addEventListener("pointermove", (event) => {
    if (!drag) return;
    user.spin += (event.clientX - drag.x) * 0.5;
    user.tilt = clamp(user.tilt - (event.clientY - drag.y) * 0.3, -40, 28);
    drag = { x: event.clientX, y: event.clientY };
    schedule();
  });
  const release = () => { drag = null; };
  stage.addEventListener("pointerup", release);
  stage.addEventListener("pointercancel", release);
})();
