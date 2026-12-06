/* Reel runtime: a seekable, deterministic animation timeline.
   Every frame is a pure function of time t, so the renderer can screenshot any frame in any order.
   window.loadReel(data)   -> builds the DOM
   window.seek(t)          -> draws time t (returns a Promise; waits for <video> frames)
   window.reelDuration     -> total seconds
   window.getCues()        -> sound-effect cues [{t, name, gain}]
*/
(function () {
  const E = {
    linear: t => t,
    out: t => 1 - Math.pow(1 - t, 3),
    in: t => t * t * t,
    inOut: t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    back: t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
    expo: t => (t === 1 ? 1 : 1 - Math.pow(2, -10 * t)),
    elastic: t => (t === 0 || t === 1 ? t : Math.pow(2, -10 * t) * Math.sin((t * 10 - .75) * (2 * Math.PI) / 3) + 1),
  };
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, p) => a + (b - a) * p;
  const prog = (t, at, dur = .5, ease = 'out') => (dur <= 0 ? (t >= at ? 1 : 0) : (E[ease] || E.out)(clamp((t - at) / dur)));
  const norm = s => String(s).toLowerCase().replace(/[^a-z0-9%°]/g, '');
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  /* "*yellow box*" and "_serif italic_" markup -> word list */
  function parseMarkup(text) {
    const out = []; let hl = false, it = false;
    for (let tok of String(text).trim().split(/\s+/)) {
      if (!tok) continue;
      let h = hl, i = it;
      if (tok.startsWith('*')) { h = true; hl = true; tok = tok.slice(1); }
      if (tok.startsWith('_')) { i = true; it = true; tok = tok.slice(1); }
      // closing markers may sit before trailing punctuation: *weeks*,
      const mClose = tok.match(/^(.*?)([*_]+)([^\w]*)$/);
      if (mClose) {
        tok = mClose[1] + mClose[3];
        if (mClose[2].includes('*')) hl = false;
        if (mClose[2].includes('_')) it = false;
      }
      out.push({ text: tok, hl: h, it: i, key: norm(tok) });
    }
    return out;
  }
  function markupHTML(text, cls = '') {
    return parseMarkup(text).map(w => `<span class="w ${cls} ${w.hl ? 'hl' : ''} ${w.it ? 'it' : ''}">${esc(w.text)}</span>`).join(' ');
  }

  const R = { E, clamp, lerp, prog, norm, esc, parseMarkup, markupHTML, templates: {} };
  window.REEL = R;

  let D, scenes = [], chunks = [], labelLayer, capLayer, grid, total = 0;

  /* ---------- timings ---------- */
  function estimateTimings(lines) {
    // used only when no timings.json exists yet (before the voice is recorded)
    let t = .4; const res = [];
    for (const l of lines) {
      const words = parseMarkup(l.text); const ws = [];
      for (const w of words) { const d = .12 + .055 * w.text.length; ws.push({ start: t, end: t + d }); t += d + .03; if (/[,;:]$/.test(w.text)) t += .12; }
      res.push({ start: ws[0].start, end: ws[ws.length - 1].end, words: ws }); t += .3;
    }
    return { duration: t + .3, lines: res, estimated: true };
  }

  /* ---------- cue resolution: number | "w:word#2+0.3" | "end-0.5" ---------- */
  function resolver(sc) {
    return function at(c) {
      if (c === undefined || c === null) return 0;
      if (typeof c === 'number') return c;
      let m = String(c).match(/^w:([^#+\-]+)(?:#(\d+))?([+-][\d.]+)?$/);
      if (m) {
        const key = norm(m[1]), n = +(m[2] || 1), off = +(m[3] || 0); let k = 0;
        for (const w of sc.words) if (w.key.startsWith(key) && ++k === n) return w.start - sc.start + off;
        console.warn('cue not found', c); return 0;
      }
      m = String(c).match(/^end([+-][\d.]+)?$/);
      if (m) return sc.end - sc.start + +(m[1] || 0);
      return parseFloat(c) || 0;
    };
  }

  /* ---------- generic property animation ---------- */
  const TF = ['x', 'y', 'scale', 'scaleX', 'scaleY', 'rotate'];
  function parseVal(v) { if (typeof v === 'number') return [v, '']; const m = String(v).match(/^(-?[\d.]+)(.*)$/); return m ? [+m[1], m[2]] : [0, '']; }
  function compileAnims(root, anims, at) {
    // group by element+prop, keep in time order so a later tween starts where the earlier one ended
    const tracks = new Map(), counts = [];
    for (const a of anims || []) {
      const els = a.sel === ':scope' ? [root] : [...root.querySelectorAll(a.sel)];
      if (!els.length) console.warn('anim selector matched nothing:', a.sel);
      els.forEach((el, idx) => {
        const start = at(a.at) + (a.stagger || 0) * idx, dur = a.dur ?? .5, ease = a.ease || 'out';
        if (a.count) { counts.push({ el, start, dur, ease, ...a }); return; }
        const keys = new Set([...Object.keys(a.to || {}), ...Object.keys(a.from || {})]);
        for (const k of keys) {
          const id = el; if (!tracks.has(id)) tracks.set(id, {});
          const tr = tracks.get(id); (tr[k] = tr[k] || []).push({ start, dur, ease, from: a.from?.[k], to: a.to?.[k] });
        }
      });
    }
    for (const tr of tracks.values()) for (const k in tr) {
      const list = tr[k].sort((p, q) => p.start - q.start);
      list.forEach((s, i) => { if (s.from === undefined) s.from = i ? list[i - 1].to : s.to; if (s.to === undefined) s.to = s.from; });
    }
    return { tracks, counts };
  }
  function applyAnims(c, t) {
    for (const [el, tr] of c.tracks) {
      const tf = {};
      for (const k in tr) {
        const list = tr[k]; let seg = null;
        for (const s of list) if (t >= s.start) seg = s;
        let val, unit;
        if (!seg) { [val, unit] = parseVal(list[0].from); }
        else { const [a, u] = parseVal(seg.from), [b, u2] = parseVal(seg.to); val = lerp(a, b, prog(t, seg.start, seg.dur, seg.ease)); unit = u2 || u; }
        if (TF.includes(k)) tf[k] = val;
        else if (k[0] === '@') el.setAttribute(k.slice(1), val + unit);
        else el.style[k] = val + unit;
      }
      if (Object.keys(tf).length) {
        el.style.transform = `translate(${tf.x || 0}px,${tf.y || 0}px) rotate(${tf.rotate || 0}deg) scale(${tf.scale ?? 1}) scaleX(${tf.scaleX ?? 1}) scaleY(${tf.scaleY ?? 1})`;
      }
    }
    for (const n of c.counts) {
      const [a, b] = n.count, v = lerp(a, b, prog(t, n.start, n.dur, n.ease));
      const d = n.decimals || 0; let s = v.toFixed(d);
      if (n.comma !== false && Math.abs(b) >= 10000) s = Number(s).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
      n.el.textContent = (n.prefix || '') + s + (n.suffix || '');
    }
  }

  /* ---------- build ---------- */
  window.loadReel = function (data) {
    D = data; scenes = []; chunks = [];
    const T = D.timings && D.timings.lines && D.timings.lines.length === D.lines.length ? D.timings : estimateTimings(D.lines);
    D.timings = T;
    const stage = document.getElementById('stage');
    if (D.theme) for (const k in D.theme) stage.style.setProperty('--' + k, D.theme[k]);
    stage.classList.toggle('look-space', D.look === 'space');
    const sf = document.getElementById('stars');
    if (sf) {
      sf.innerHTML = '';
      if (D.look === 'space') { // deterministic twinkling starfield
        let seed = 7, h = '';
        const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
        for (let i = 0; i < 260; i++) {
          const r = rnd() < .9 ? .8 + rnd() * 1.6 : 2.2 + rnd() * 1.8;
          h += `<circle cx="${(rnd() * 1180 - 50).toFixed(0)}" cy="${(rnd() * 2020 - 50).toFixed(0)}" r="${r.toFixed(1)}" fill="${rnd() < .15 ? '#bcd7ff' : '#fff'}" data-p="${(rnd() * 6.28).toFixed(2)}" data-s="${(.6 + rnd() * 2).toFixed(2)}" data-d="${r > 2 ? 1 : .4}"/>`;
        }
        sf.innerHTML = `<svg width="1080" height="1920">${h}</svg>`;
        D._stars = [...sf.querySelectorAll('circle')].map(c => [c, +c.dataset.p, +c.dataset.s, +c.dataset.d]);
      } else D._stars = null;
    }
    grid = document.getElementById('grid');
    labelLayer = document.getElementById('labels');
    capLayer = document.getElementById('captions');
    const layer = document.getElementById('scenes');
    layer.innerHTML = labelLayer.innerHTML = '';

    // words with timings
    const allWords = [];
    D.lines.forEach((l, li) => {
      const ws = parseMarkup(l.text), tl = T.lines[li];
      ws.forEach((w, i) => { const tw = tl.words[i] || tl.words[tl.words.length - 1]; Object.assign(w, { start: tw.start, end: tw.end, line: li }); allWords.push(w); });
      l._words = ws; l._start = tl.start; l._end = tl.end;
    });
    total = T.duration + (D.tail ?? .5);

    // scenes span from their first line to the next scene
    D.lines.forEach((l, li) => {
      if (l.scene || !scenes.length) scenes.push({ spec: l.scene || { type: 'blank' }, lines: [l], start: li ? Math.max(0, l._start - .12) : 0 });
      else scenes[scenes.length - 1].lines.push(l);
    });
    scenes.forEach((sc, i) => {
      sc.end = i < scenes.length - 1 ? scenes[i + 1].start : total;
      sc.words = sc.lines.flatMap(l => l._words);
      const at = resolver(sc);
      const tpl = R.templates[sc.spec.type];
      if (!tpl) throw new Error('unknown scene type: ' + sc.spec.type);
      const ctx = { at, dur: sc.end - sc.start, asset: u => (/^(https?:|data:|file:)/.test(u) ? u : (D.base || '') + u), spec: sc.spec, words: sc.words };
      const out = tpl(sc.spec, ctx);
      // "art": illustration layer any scene can carry: {src, box:[x,y,w,h], at, anim:"pop|float|drop|spin", z}
      const arts = [].concat(sc.spec.art || []);
      const artHTML = arts.map((a, k) => { const [x, y, w, h] = a.box || [190, 800, 700, 420];
        return `<img class="art art${k}" src="${ctx.asset(a.src)}" style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;object-fit:${a.frame ? 'cover' : 'contain'};${a.frame ? 'border-radius:26px;border:6px solid #fff;' : ''}object-position:${a.pos || 'center'};z-index:${a.z ?? 0};filter:drop-shadow(0 24px 40px rgba(0,0,40,.35))">`; }).join('');
      const artAnims = arts.flatMap((a, k) => {
        const sel = `.art${k}`, at0 = a.at ?? .15, list = [];
        if (a.anim === 'drop') list.push({ sel, at: at0, dur: .6, ease: 'back', from: { y: -300, opacity: 0 }, to: { y: 0, opacity: 1 } });
        else list.push({ sel, at: at0, dur: .5, ease: 'back', from: { scale: .4, opacity: 0 }, to: { scale: 1, opacity: 1 } });
        if (a.anim === 'float') list.push({ sel, at: at0 + .5, dur: Math.max(1, ctx.dur - at0), ease: 'inOut', from: { y: 0 }, to: { y: -26 } });
        if (a.anim === 'spin') list.push({ sel, at: at0, dur: ctx.dur, ease: 'linear', from: { rotate: 0 }, to: { rotate: 8 * ctx.dur } });
        return list;
      });
      const fx = R.buildFx ? R.buildFx([].concat(sc.spec.fx || []), ctx) : { html: '', anims: [] };
      const el = document.createElement('div'); el.className = 'scene'; el.innerHTML = artHTML + out.html + fx.html; el.style.display = 'none';
      layer.appendChild(el);
      sc.el = el; sc.update = out.update; sc.ctx = ctx;
      sc.anim = compileAnims(el, [...artAnims, ...(out.anims || []), ...fx.anims, ...(sc.spec.anims || [])], at);
      sc.videos = [...el.querySelectorAll('video')];
      sc.shakeKeys = new Set([].concat(sc.spec.shake || []).map(norm));
      sc.transition = sc.spec.transition || 'pop';
      // label layer: one element per scene, only re-animates when the label changes
      const lab = sc.spec.label === undefined ? (i ? scenes[i - 1].labelSpec : null) : sc.spec.label;
      sc.labelSpec = lab;
      const prev = i ? scenes[i - 1] : null;
      if (lab && prev && prev.labelSpec && JSON.stringify(prev.labelSpec) === JSON.stringify(lab)) sc.labelEl = prev.labelEl, sc.labelFresh = false;
      else if (lab) {
        const le = document.createElement('div'); le.className = 'label';
        le.innerHTML = (lab.icon ? `<span class="ic">${lab.icon}</span>` : '') + `<span>${esc(lab.text || lab)}</span>`;
        labelLayer.appendChild(le); sc.labelEl = le; sc.labelFresh = true; sc.labelStart = sc.start;
      }
      if (!sc.labelFresh && sc.labelEl) sc.labelStart = prev.labelStart;
    });

    // caption chunks: <=3 words, break on punctuation, line change or pauses
    let cur = null;
    allWords.forEach((w, i) => {
      const prev = allWords[i - 1];
      const brk = !cur || cur.words.length >= (D.captionWords || 3) || prev.line !== w.line || /[.,!?;:]$/.test(prev.text) || w.start - prev.end > .35;
      if (brk) { cur = { words: [] }; chunks.push(cur); }
      cur.words.push(w);
    });
    chunks.forEach(c => { c.start = c.words[0].start - .05; });
    chunks.forEach((c, i) => {
      const last = c.words[c.words.length - 1];
      c.end = Math.min(i < chunks.length - 1 ? chunks[i + 1].start : total, last.end + .9);
      c.el = document.createElement('div'); c.el.style.display = 'none';
      c.el.innerHTML = c.words.map(w => `<span class="w ${w.hl ? 'hl' : ''} ${w.it ? 'it' : ''}">${esc(w.text)}</span>`).join(' ');
      c.spans = [...c.el.children];
      capLayer.appendChild(c.el);
    });
    if (D.captions === false) capLayer.style.display = 'none';
    // channel watermark (helps when reels get reposted)
    let wm = document.getElementById('wm'); if (wm) wm.remove();
    if (D.handle) { wm = document.createElement('div'); wm.id = 'wm'; wm.textContent = D.handle;
      wm.style.cssText = 'position:absolute;left:0;right:0;top:150px;text-align:center;font-size:30px;font-weight:500;opacity:.55;letter-spacing:.5px';
      document.getElementById('stage').appendChild(wm); }
    window.reelDuration = total;
    seek(0);
    return { duration: total, scenes: scenes.length, estimated: !!T.estimated };
  };

  /* ---------- draw a frame ---------- */
  function seek(t) {
    const waits = [];
    const fl = document.getElementById('flash'), pb = document.getElementById('progress');
    if (fl) { let f = 0; for (const sc of scenes) { const x = t - sc.start; if (sc.start > 0 && x >= 0 && x < .18 && sc.transition !== 'fade' && sc.spec.flash !== false) f = Math.max(f, .45 * (1 - x / .18)); } fl.style.opacity = f; }
    if (pb) pb.style.width = (D.progress === false ? 0 : 100 * clamp(t / total)) + '%';
    grid.style.transform = `translate(${(t * 14) % 120}px, ${(t * 22) % 120}px)`;
    if (D._stars) {
      for (const [c, p, sp] of D._stars) c.setAttribute('opacity', (.35 + .65 * Math.abs(Math.sin(t * sp + p))).toFixed(2));
      document.getElementById('stars').style.transform = `translate(${-t * 6}px, ${-t * 3}px)`;
    }
    const labelsOn = new Set();
    scenes.forEach((sc, i) => {
      const out = .15, on = t >= sc.start && t < sc.end + (i < scenes.length - 1 ? out : 0);
      sc.el.style.display = on ? '' : 'none';
      if (!on) return;
      const lt = t - sc.start;
      let op = 1, y = 0, s = 1;
      if (i === 0) { /* hook is fully on screen from frame 0 */ }
      else if (sc.transition === 'pop') { const p = prog(lt, 0, .38, 'back'); op = clamp((lt - .06) / .16); y = lerp(90, 0, p); s = lerp(.9, 1, p); }
      else if (sc.transition === 'slide') { const p = prog(lt, 0, .4, 'expo'); y = lerp(1920, 0, p); }
      else if (sc.transition === 'fade') { op = clamp(lt / .3); }
      if (t >= sc.end) { const q = clamp((t - sc.end) / out); op *= 1 - q; s *= 1 + .06 * q; y -= 40 * q; }
      s *= 1 + .025 * clamp(lt / Math.max(1, sc.end - sc.start)); // slow push-in
      if (D.punch !== false) { // quick zoom pulse on every highlighted word, a shake on words listed in spec.shake
        let pz = 0, sh = 0;
        for (const w of sc.words) {
          const x = t - w.start; if (x < 0 || x > 1) continue;
          const pulse = x < .07 ? x / .07 : Math.exp(-(x - .07) * 7);
          if (w.hl) pz = Math.max(pz, pulse);
          if (sc.shakeKeys && sc.shakeKeys.has(w.key)) sh = Math.max(sh, x < .35 ? 1 - x / .35 : 0);
        }
        s *= 1 + .05 * pz;
        if (sh) y += Math.sin(t * 90) * 14 * sh, sc.el.style.left = `${Math.cos(t * 77) * 12 * sh}px`; else sc.el.style.left = '0px';
      }
      sc.el.style.opacity = op;
      sc.el.style.transform = `translateY(${y}px) scale(${s})`;
      applyAnims(sc.anim, lt);
      if (sc.update) sc.update(lt, sc.ctx);
      for (const v of sc.videos) {
        const vt = (lt * (+v.dataset.rate || 1) + (+v.dataset.offset || 0)) % (v.duration || 1e9);
        if (Math.abs(v.currentTime - vt) > .001) waits.push(new Promise(r => { v.addEventListener('seeked', r, { once: true }); setTimeout(r, 1500); v.currentTime = vt; }));
      }
      if (sc.labelEl && t < sc.end) labelsOn.add(sc.labelEl), sc.labelEl._start = sc.labelStart;
    });
    for (const le of labelLayer.children) {
      const on = labelsOn.has(le); le.style.display = on ? '' : 'none';
      if (on) { const p = prog(t - le._start, 0, .4, 'back'); le.style.opacity = clamp((t - le._start) / .15); le.style.transform = `translateY(${lerp(-30, 0, p)}px) scale(${lerp(.8, 1, p)})`; }
    }
    for (const c of chunks) {
      const on = t >= c.start && t < c.end; c.el.style.display = on ? '' : 'none';
      if (!on) continue;
      c.words.forEach((w, j) => {
        const sp = c.spans[j], p = prog(t, w.start - .04, .18, 'back');
        sp.style.opacity = t >= w.start - .04 ? 1 : 0;
        sp.style.transform = `scale(${lerp(.55, 1, p)})`;
      });
    }
    return Promise.all(waits);
  }
  window.seek = seek;

  /* ---------- sound effect cues ---------- */
  window.getCues = function () {
    const cues = [];
    scenes.forEach((sc, i) => {
      if (i && sc.transition !== 'cut' && sc.spec.whoosh !== false) cues.push({ t: sc.start, name: 'whoosh', gain: .55 });
      for (const n of sc.anim.counts) if (n.dur >= .4) cues.push({ t: sc.start + n.start, name: 'tick', gain: .35, dur: n.dur });
      for (const s of sc.spec.sfx || []) cues.push({ t: sc.start + sc.ctx.at(s.at), name: s.name, gain: s.gain ?? .6 });
    });
    let lastBoom = -9;
    for (const c of chunks) for (const w of c.words) {
      if (!w.hl || (c.words.indexOf(w) && c.words[c.words.indexOf(w) - 1].hl)) continue;
      if (/\d/.test(w.text) && w.start - lastBoom > 2.5) { cues.push({ t: Math.max(0, w.start - 1.15), name: 'riser', gain: .2 }); cues.push({ t: w.start, name: 'boom', gain: .4 }); lastBoom = w.start; }
      else cues.push({ t: w.start, name: 'pop', gain: .35 });
    }
    return cues.sort((a, b) => a.t - b.t);
  };
})();
