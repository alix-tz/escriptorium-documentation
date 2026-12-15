/* Play / pause and 1x / 2x / 4x speed for the GIFs of the documentation.
   A small self-contained GIF decoder draws each GIF on a canvas; if anything fails the plain <img> stays. */
(function () {
  "use strict";

  // ---------- GIF decoding ----------
  function parse(buf) {
    const d = new Uint8Array(buf);
    let p = 6;
    const W = d[p] | (d[p + 1] << 8), H = d[p + 2] | (d[p + 3] << 8), flags = d[p + 4];
    p += 7;
    let gct = null;
    if (flags & 0x80) { const n = 3 << ((flags & 7) + 1); gct = d.subarray(p, p + n); p += n; }
    const frames = [];
    let gce = { delay: 10, trans: -1, disposal: 0 };
    while (p < d.length) {
      const b = d[p++];
      if (b === 0x3b) break;
      if (b === 0x21) {
        const label = d[p++];
        if (label === 0xf9) {
          const f = d[p + 1];
          gce = { disposal: (f >> 2) & 7, trans: (f & 1) ? d[p + 4] : -1, delay: (d[p + 2] | (d[p + 3] << 8)) || 1 };
        }
        while (d[p] !== 0) p += d[p] + 1;   // skip sub-blocks
        p++;
      } else if (b === 0x2c) {
        const x = d[p] | (d[p + 1] << 8), y = d[p + 2] | (d[p + 3] << 8);
        const w = d[p + 4] | (d[p + 5] << 8), h = d[p + 6] | (d[p + 7] << 8), lf = d[p + 8];
        p += 9;
        let ct = gct;
        if (lf & 0x80) { const n = 3 << ((lf & 7) + 1); ct = d.subarray(p, p + n); p += n; }
        const minCode = d[p++];
        const chunks = [];
        let total = 0;
        while (d[p] !== 0) { chunks.push(d.subarray(p + 1, p + 1 + d[p])); total += d[p]; p += d[p] + 1; }
        p++;
        const data = new Uint8Array(total);
        let o = 0;
        for (const c of chunks) { data.set(c, o); o += c.length; }
        let idx = lzw(minCode, data, w * h);
        if (lf & 0x40) idx = deinterlace(idx, w, h);
        const rgba = new Uint8ClampedArray(w * h * 4);
        for (let i = 0; i < w * h; i++) {
          const c = idx[i];
          if (c === gce.trans) continue;
          rgba[i * 4] = ct[c * 3]; rgba[i * 4 + 1] = ct[c * 3 + 1]; rgba[i * 4 + 2] = ct[c * 3 + 2]; rgba[i * 4 + 3] = 255;
        }
        frames.push({ x, y, w, h, rgba, delay: gce.delay * 10, disposal: gce.disposal });
        gce = { delay: 10, trans: -1, disposal: 0 };
      } else break;
    }
    return { W, H, frames };
  }

  function lzw(minCode, data, size) {
    const out = new Uint8Array(size);
    const clear = 1 << minCode, eoi = clear + 1;
    let codeSize = minCode + 1, next = eoi + 1, prev = -1;
    const prefix = new Int16Array(4096), suffix = new Uint8Array(4096), stack = new Uint8Array(4097);
    for (let i = 0; i < clear; i++) suffix[i] = i;
    let bits = 0, nb = 0, pos = 0, o = 0;
    while (o < size) {
      while (nb < codeSize && pos < data.length) { bits |= data[pos++] << nb; nb += 8; }
      if (nb < codeSize) break;
      let code = bits & ((1 << codeSize) - 1);
      bits >>= codeSize; nb -= codeSize;
      if (code === clear) { codeSize = minCode + 1; next = eoi + 1; prev = -1; continue; }
      if (code === eoi) break;
      let sp = 0, c = code;
      if (prev === -1) { out[o++] = suffix[code]; prev = code; continue; }
      if (code >= next) { stack[sp++] = first(prev); c = prev; }
      function first(k) { while (k >= clear) k = prefix[k]; return suffix[k]; }
      while (c >= clear) { stack[sp++] = suffix[c]; c = prefix[c]; }
      stack[sp++] = suffix[c];
      const f = stack[sp - 1];
      while (sp > 0 && o < size) out[o++] = stack[--sp];
      if (next < 4096) {
        prefix[next] = prev; suffix[next] = f; next++;
        if (next === (1 << codeSize) && codeSize < 12) codeSize++;
      }
      prev = code;
    }
    return out;
  }

  function deinterlace(idx, w, h) {
    const out = new Uint8Array(idx.length);
    let src = 0;
    for (const [start, step] of [[0, 8], [4, 8], [2, 4], [1, 2]])
      for (let y = start; y < h; y += step) { out.set(idx.subarray(src * w, src * w + w), y * w); src++; }
    return out;
  }

  // ---------- player ----------
  function enhance(img) {
    if (img.dataset.gifControls) return;
    img.dataset.gifControls = "1";
    fetch(img.src).then(r => r.arrayBuffer()).then(buf => {
      const gif = parse(buf);
      if (!gif.frames.length) return;
      build(img, gif);
    }).catch(() => { /* keep the plain image */ });
  }

  function build(img, gif) {
    const wrap = document.createElement("div");
    wrap.className = "gif-player";
    const canvas = document.createElement("canvas");
    canvas.width = gif.W; canvas.height = gif.H;
    canvas.className = img.className;
    canvas.setAttribute("role", "img");
    canvas.setAttribute("aria-label", img.alt || "");
    canvas.title = img.title || "";
    const bar = document.createElement("div");
    bar.className = "gif-controls";
    const play = document.createElement("button");
    play.type = "button"; play.className = "gif-btn"; play.textContent = "⏸"; play.title = "Pause / play";
    bar.appendChild(play);
    const speeds = [1, 2, 4], sbtn = {};
    speeds.forEach(s => {
      const b = document.createElement("button");
      b.type = "button"; b.className = "gif-btn"; b.textContent = "×" + s; b.title = "Speed ×" + s;
      b.onclick = () => { speed = s; refresh(); };
      sbtn[s] = b; bar.appendChild(b);
    });
    img.parentNode.insertBefore(wrap, img);
    wrap.appendChild(canvas); wrap.appendChild(bar);
    img.style.display = "none";

    const ctx = canvas.getContext("2d");
    let i = 0, playing = true, speed = 1, timer = null, prevFrame = null, saved = null;

    function refresh() {
      play.textContent = playing ? "⏸" : "▶";
      speeds.forEach(s => sbtn[s].classList.toggle("active", s === speed));
    }

    function draw(n) {
      if (n === 0) ctx.clearRect(0, 0, gif.W, gif.H);
      if (prevFrame) {                                  // apply the previous frame's disposal
        if (prevFrame.disposal === 2) ctx.clearRect(prevFrame.x, prevFrame.y, prevFrame.w, prevFrame.h);
        else if (prevFrame.disposal === 3 && saved) ctx.putImageData(saved, 0, 0);
      }
      const f = gif.frames[n];
      if (f.disposal === 3) saved = ctx.getImageData(0, 0, gif.W, gif.H);
      const tmp = new ImageData(f.rgba, f.w, f.h);
      const c2 = draw.c2 || (draw.c2 = document.createElement("canvas"));
      c2.width = f.w; c2.height = f.h;
      c2.getContext("2d").putImageData(tmp, 0, 0);
      ctx.drawImage(c2, f.x, f.y);
      prevFrame = f;
    }

    function tick() {
      draw(i);
      const delay = Math.max(20, gif.frames[i].delay) / speed;
      i = (i + 1) % gif.frames.length;
      timer = playing ? setTimeout(tick, delay) : null;
    }

    function setPlaying(v) {
      playing = v; refresh();
      if (playing && !timer) tick();
    }

    play.onclick = () => setPlaying(!playing);
    canvas.onclick = () => setPlaying(!playing);
    refresh();
    // only animate while visible
    new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { if (playing && !timer) tick(); }
      else if (timer) { clearTimeout(timer); timer = null; }
    })).observe(wrap);
    tick();
  }

  function run() {
    document.querySelectorAll("img[src$='.gif']").forEach(enhance);
  }
  if (window.document$) window.document$.subscribe(run);   // mkdocs-material instant navigation
  else document.addEventListener("DOMContentLoaded", run);
})();
