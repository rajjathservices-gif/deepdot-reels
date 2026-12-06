/* Scene templates. Each returns { html, anims, update? }.
   anims: [{ sel, at, dur, ease, from:{...}, to:{...}, stagger }]
     props: x y scale scaleX scaleY rotate (transform) | any CSS prop ("width":"40%") | "@attr" for SVG attributes
     count anims: { sel, at, dur, count:[from,to], decimals, prefix, suffix, comma }
   at: seconds from scene start, "w:word" (when that word is spoken), "w:word#2+0.2", "end-0.5"
*/
(function () {
  const R = window.REEL, T = R.templates, esc = R.esc, md = R.markupHTML;
  const fmt = (v, d = 0) => (Math.abs(v) >= 10000 ? Number(v.toFixed(d)).toLocaleString('en-US') : v.toFixed(d));
  const handles = '<div class="sel" style="inset:-14px"><b style="left:-10px;top:-10px"></b><b style="right:-10px;top:-10px"></b><b style="left:-10px;bottom:-10px"></b><b style="right:-10px;bottom:-10px"></b></div>';
  const card = (inner, o = {}) => `<div class="card ${o.cls || ''}" style="top:${o.top ?? 420}px;${o.style || ''}">
     <div class="chrome"><i></i><i></i><i></i><div class="url">${esc(o.url || '')}</div></div><div class="body">${inner}</div></div>`;

  T.blank = () => ({ html: '' });

  /* Custom scene: raw HTML/SVG + anims. The escape hatch for diagrams. */
  T.html = (s, ctx) => ({ html: (s.html || '').split('{{base}}').join(ctx.asset('')), anims: [] });

  /* Big headline. {title, sub, at} — title supports *highlight* and _serif_ */
  T.title = s => ({
    html: `<div class="center" style="top:${s.top ?? 640}px;padding:0 70px">
      <div class="ttl" style="font-size:${s.size || 120}px;font-weight:700;line-height:1.08;letter-spacing:-3px;text-align:center;text-shadow:0 10px 40px rgba(0,0,40,.3)">${md(s.title, 'tw')}</div>
      ${s.sub ? `<div class="sub" style="margin-top:36px">${md(s.sub)}</div>` : ''}</div>`,
    anims: [
      { sel: '.ttl .w', at: s.at ?? 0, dur: .45, ease: 'back', stagger: .07, from: { opacity: 0, y: 60, scale: .8 }, to: { opacity: 1, y: 0, scale: 1 } },
      { sel: '.sub', at: s.subAt ?? .5, dur: .4, from: { opacity: 0, y: 20 }, to: { opacity: 1, y: 0 } },
    ],
  });

  /* Count-up number. {value, from, decimals, prefix, suffix, sub, at, dur} */
  T.bignumber = s => ({
    html: `<div class="center" style="top:${s.top ?? 520}px"><div class="big num" style="font-size:${s.size || 230}px">0</div>
      ${s.sub ? `<div class="sub" style="margin-top:10px">${md(s.sub)}</div>` : ''}
      ${s.note ? `<div class="pill note" style="margin-top:40px;font-size:40px">${esc(s.note)}</div>` : ''}</div>`,
    anims: [
      { sel: '.num', at: s.at ?? .1, dur: s.dur ?? 1.4, ease: s.ease || 'expo', count: [s.from ?? 0, s.value], decimals: s.decimals, prefix: s.prefix, suffix: s.suffix, comma: s.comma },
      { sel: '.num', at: s.showAt ?? s.at ?? .1, dur: .5, ease: 'back', from: { scale: .6, opacity: 0 }, to: { scale: 1, opacity: 1 } },
      { sel: '.sub', at: s.subAt ?? s.showAt ?? s.at ?? .1, dur: .4, from: { opacity: 0, y: 20 }, to: { opacity: 1, y: 0 } },
      { sel: '.note', at: s.noteAt ?? 'end-1.2', dur: .4, ease: 'back', from: { opacity: 0, scale: .5 }, to: { opacity: 1, scale: 1 } },
    ],
  });

  /* Size comparison of circles. {items:[{label, sub, value, color, ring, img, at}]} */
  T.circles = (s, ctx) => {
    const max = Math.max(...s.items.map(i => i.value)), D = s.maxSize || 620;
    return {
      html: `<div class="center" style="top:${s.top ?? 420}px;height:${D + 160}px;flex-direction:row;justify-content:center;align-items:flex-end;gap:50px">
        ${s.items.map((it, k) => { const dd = s.byArea ? D * Math.sqrt(it.value / max) : D * it.value / max;
          return `<div class="ci ci${k}" style="display:flex;flex-direction:column;align-items:center;gap:26px">
            ${it.img ? `<img src="${ctx.asset(it.img)}" style="width:${dd}px;height:${dd}px;object-fit:contain;filter:drop-shadow(0 20px 40px rgba(0,0,40,.4))">` : `<div style="width:${dd}px;height:${dd}px;border-radius:50%;background:${it.color || (k ? '#fff' : 'var(--accent)')};box-shadow:0 20px 50px rgba(0,0,40,.35);${it.ring ? 'background:transparent;border:12px dashed #fff' : ''}"></div>`}
            <div style="font-size:44px;text-align:center;line-height:1.15">${md(it.label)}${it.sub ? `<div style="font-size:38px;opacity:.8;font-weight:500">${esc(it.sub)}</div>` : ''}</div></div>`; }).join('')}</div>`,
      anims: s.items.map((it, k) => ({ sel: `.ci${k}`, at: it.at ?? k * .5, dur: .5, ease: 'back', from: { opacity: 0, scale: .3 }, to: { opacity: 1, scale: 1 } })),
    };
  };

  /* Bars. {items:[{label, value, display, color, at}], direction:"up"|"down"|"right", max} */
  T.bars = s => {
    const max = s.max || Math.max(...s.items.map(i => i.value)), dir = s.direction || 'right';
    if (dir === 'right') return {
      html: `<div style="position:absolute;left:90px;right:90px;top:${s.top ?? 470}px">${s.items.map((it, k) => `
        <div class="br br${k}" style="margin-bottom:46px"><div style="display:flex;justify-content:space-between;font-size:44px;margin-bottom:14px"><span>${md(it.label)}</span><span class="v">${esc(it.display ?? fmt(it.value))}</span></div>
        <div style="height:56px;border-radius:16px;background:rgba(255,255,255,.15);overflow:hidden"><div class="fill" style="height:100%;width:0;border-radius:16px;background:${it.color || (k ? '#fff' : 'var(--accent)')}"></div></div></div>`).join('')}</div>`,
      anims: s.items.flatMap((it, k) => [
        { sel: `.br${k}`, at: it.at ?? k * .4, dur: .35, from: { opacity: 0, y: 30 }, to: { opacity: 1, y: 0 } },
        { sel: `.br${k} .fill`, at: it.at ?? k * .4, dur: .9, ease: 'inOut', from: { width: '0%' }, to: { width: Math.max(.6, 100 * it.value / max) + '%' } },
      ]),
    };
    const H = s.height || 760, up = dir === 'up';
    return {
      html: `<div style="position:absolute;left:90px;right:90px;top:${s.top ?? 400}px;height:${H + 120}px;display:flex;justify-content:center;gap:60px;align-items:${up ? 'flex-end' : 'flex-start'}">
        ${s.items.map((it, k) => `<div class="br br${k}" style="width:${s.barWidth || 200}px;display:flex;flex-direction:${up ? 'column' : 'column-reverse'};align-items:center;gap:16px;height:100%;justify-content:${up ? 'flex-end' : 'flex-end'}">
          <div style="font-size:40px;text-align:center"><div class="v" style="font-size:52px">${esc(it.display ?? fmt(it.value))}</div>${md(it.label)}</div>
          <div class="fill" style="width:100%;height:0;border-radius:${up ? '18px 18px 0 0' : '0 0 18px 18px'};background:${it.color || (k ? '#fff' : 'var(--accent)')}"></div></div>`).join('')}</div>`,
      anims: s.items.flatMap((it, k) => [
        { sel: `.br${k}`, at: it.at ?? k * .5, dur: .3, from: { opacity: 0 }, to: { opacity: 1 } },
        { sel: `.br${k} .fill`, at: it.at ?? k * .5, dur: 1, ease: 'inOut', from: { height: '0px' }, to: { height: H * it.value / max + 'px' } },
      ]),
    };
  };

  /* Meter: value vs reference. {value, max, unit, text, ref:{value,label,at}, decimals, at} */
  T.meter = s => {
    const pct = v => Math.max(.4, 100 * v / s.max);
    return {
      html: `<div style="position:absolute;left:110px;right:110px;top:${s.top ?? 520}px">
        <div class="big num" style="font-size:${s.size || 200}px;text-align:left">0</div>
        <div class="sub" style="text-align:left;margin:6px 0 50px">${md(s.text || '')}</div>
        <div style="position:relative;height:90px;border-radius:45px;background:rgba(255,255,255,.15)">
          <div class="fill" style="position:absolute;left:0;top:0;bottom:0;width:0;border-radius:45px;background:${s.color || 'linear-gradient(90deg,#ffd92e,#ff6b3d)'}"></div>
          ${s.ref ? `<div class="ref" style="position:absolute;left:${pct(s.ref.value)}%;top:-30px;bottom:-30px;width:6px;background:#fff;border-radius:3px">
            <div style="position:absolute;top:150px;${s.ref.value / s.max > .7 ? 'right:0' : 'left:50%;transform:translateX(-50%)'};white-space:nowrap;font-size:36px;font-weight:500">${md(s.ref.label)}</div></div>` : ''}
        </div></div>`,
      anims: [
        { sel: '.num', at: s.at ?? .1, dur: s.dur ?? 1.3, ease: 'inOut', count: [s.from ?? 0, s.value], decimals: s.decimals, suffix: s.unit || '' },
        { sel: '.fill', at: s.at ?? .1, dur: s.dur ?? 1.3, ease: 'inOut', from: { width: '0%' }, to: { width: pct(s.value) + '%' } },
        { sel: '.ref', at: s.ref?.at ?? .3, dur: .4, ease: 'back', from: { opacity: 0, scaleY: 0 }, to: { opacity: 1, scaleY: 1 } },
      ],
    };
  };

  /* Checklist in a window card. {url, title, items:[{text, at}]} */
  T.checklist = s => ({
    html: card(`${s.title ? `<div class="mono" style="color:#e07a5f;font-size:30px;margin-bottom:20px">${esc(s.title)}</div>` : ''}
      ${s.items.map((it, k) => `<div class="check ck${k}"><span class="tick">✓</span><span>${md(it.text || it)}</span></div>`).join('')}`, { url: s.url }),
    anims: s.items.flatMap((it, k) => [
      { sel: `.ck${k}`, at: it.at ?? .3 + k * .6, dur: .35, from: { opacity: 0, x: -30 }, to: { opacity: 1, x: 0 } },
      { sel: `.ck${k} .tick`, at: it.at ?? .3 + k * .6, dur: .4, ease: 'back', from: { scale: 0 }, to: { scale: 1 } },
    ]),
  });

  /* Code that types itself. {url, code, at, dur, strike:{at}} */
  T.code = s => {
    const lines = s.code.split('\n');
    return {
      html: card(`<pre class="mono" style="font-size:${s.size || 26}px;line-height:1.6;color:#9ecbff;white-space:pre-wrap">${lines.map((l, k) =>
        `<div class="ln ln${k}" style="position:relative">${esc(l) || ' '}<i class="strike" style="position:absolute;left:0;top:52%;height:5px;width:0;background:var(--bad);border-radius:3px"></i></div>`).join('')}</pre>`, { url: s.url }),
      anims: [
        { sel: '.ln', at: s.at ?? .1, dur: .15, stagger: (s.dur ?? 1.6) / lines.length, from: { opacity: 0 }, to: { opacity: 1 } },
        ...(s.strike ? [{ sel: '.strike', at: s.strike.at, dur: .25, stagger: .12, from: { width: '0%' }, to: { width: '100%' } }] : []),
      ],
    };
  };

  /* Text card (terminal / prompt / note). {url, text, mono, at} */
  T.card = s => ({
    html: card(`<div class="txt ${s.mono ? 'mono' : ''}" style="font-size:${s.size || 44}px;line-height:1.35;font-weight:500">${md(s.text)}</div>`, { url: s.url }),
    anims: [{ sel: '.txt .w', at: s.at ?? .1, dur: .2, stagger: s.stagger ?? .05, from: { opacity: 0 }, to: { opacity: 1 } }],
  });

  /* Tiles that light up (WEEK 1 2 3). {header, tiles:[{text, at}]} */
  T.tiles = s => ({
    html: card(`<div style="display:flex;gap:24px">${s.tiles.map((it, k) => `<div class="tl tl${k}" style="flex:1;border:3px solid var(--card-line);border-radius:22px;padding:24px;height:330px;position:relative">
        <div class="mono" style="color:var(--muted);font-size:26px">${esc(s.header || '')}</div>
        <div class="tv" style="font-size:150px;font-weight:700;opacity:.2">${esc(it.text ?? it)}</div>
        <div class="bar" style="position:absolute;left:24px;right:24px;bottom:30px;height:10px;border-radius:5px;background:var(--accent);transform-origin:left"></div></div>`).join('')}</div>`, { url: s.url }),
    anims: s.tiles.flatMap((it, k) => [
      { sel: `.tl${k} .tv`, at: it.at ?? .3 + k * .4, dur: .3, from: { opacity: .2, scale: .9 }, to: { opacity: 1, scale: 1 } },
      { sel: `.tl${k} .bar`, at: it.at ?? .3 + k * .4, dur: .5, from: { scaleX: 0 }, to: { scaleX: 1 } },
    ]),
  });

  /* Image or video (Blender renders, stock, screen recordings). {src, kind, box:[x,y,w,h], kenburns, badge} */
  T.media = (s, ctx) => {
    const [x, y, w, h] = s.box || [190, 400, 700, 880], src = ctx.asset(s.src);
    const isVid = s.kind === 'video' || /\.(mp4|webm|mov)$/i.test(s.src);
    return {
      html: `<div class="media" style="left:${x}px;top:${y}px;width:${w}px;height:${h}px">
        ${isVid ? `<video src="${src}" muted playsinline preload="auto" data-rate="${s.rate || 1}" data-offset="${s.offset || 0}"></video>` : `<img class="kb" src="${src}">`}
        ${s.badge ? `<div class="badge pill" style="position:absolute;left:50%;bottom:28px;transform:translateX(-50%);font-size:32px;white-space:nowrap">${esc(s.badge)}</div>` : ''}</div>${handles.replace('inset:-14px', `left:${x - 14}px;top:${y - 14}px;width:${w + 28}px;height:${h + 28}px`)}`,
      anims: [
        ...(s.kenburns !== false && !isVid ? [{ sel: '.kb', at: 0, dur: ctx.dur, ease: 'linear', from: { scale: 1.12, x: -20 }, to: { scale: 1, x: 20 } }] : []),
        { sel: '.badge', at: s.badgeAt ?? .6, dur: .35, ease: 'back', from: { opacity: 0, y: 30 }, to: { opacity: 1, y: 0 } },
      ],
    };
  };

  /* End card. {pre, word, sub} e.g. comment DEEP */
  T.cta = s => ({
    html: `<div class="center" style="top:${s.top ?? 700}px">
      <div style="font-family:ReelSerif;font-style:italic;font-size:90px;color:var(--serif)" class="pre">${esc(s.pre || 'comment')}</div>
      <div class="pill word" style="font-size:${s.size || 150}px;white-space:nowrap;padding:6px 50px;border-radius:24px;letter-spacing:-3px">${esc(s.word)}</div>
      ${s.sub ? `<div class="sub" style="margin-top:50px">${md(s.sub)}</div>` : ''}</div>`,
    anims: [
      { sel: '.pre', at: s.at ?? 0, dur: .4, from: { opacity: 0, y: 30 }, to: { opacity: 1, y: 0 } },
      { sel: '.word', at: (s.at ?? 0), dur: .6, ease: 'elastic', from: { scale: 0, rotate: -8 }, to: { scale: 1, rotate: -3 } },
      { sel: '.sub', at: s.subAt ?? .6, dur: .4, from: { opacity: 0 }, to: { opacity: 1 } },
    ],
  });
  /* Full-screen real footage or photo (Pexels/Wikimedia via tools/fetch_media.py).
     {src: "assets/x.webm" | "assets/x.jpg", text, textTop, textAt, zoom:[from,to], pan:[fromX,toX], dim, credit, rate, offset} */
  T.footage = (s, ctx) => {
    const src = ctx.asset(s.src), isVid = /\.(webm|mp4|mov)$/i.test(s.src);
    const z = s.zoom || [1.06, 1.18], pan = s.pan || [0, 0];
    return {
      html: `<div class="footage"><div class="mv" style="position:absolute;inset:0">${isVid
          ? `<video src="${src}" muted playsinline preload="auto" data-rate="${s.rate || 1}" data-offset="${s.offset || 0}"></video>`
          : `<img src="${src}">`}</div>
        <div class="shade" style="opacity:${s.dim ?? 1}"></div>
        ${s.text ? `<div class="ftxt" style="top:${s.textTop ?? 560}px">${md(s.text)}</div>` : ''}
        ${s.credit ? `<div class="credit">${esc(s.credit)}</div>` : ''}</div>`,
      anims: [
        { sel: '.mv', at: 0, dur: ctx.dur + .3, ease: 'linear', from: { scale: z[0], x: pan[0] }, to: { scale: z[1], x: pan[1] } },
        { sel: '.ftxt .w', at: s.textAt ?? .05, dur: .35, ease: 'back', stagger: .06, from: { opacity: 0, y: 40, scale: .7 }, to: { opacity: 1, y: 0, scale: 1 } },
      ],
    };
  };
  /* Ready-made effects any scene can carry: "fx": [{"type": "heat", "at": "w:heat", "until": "w:stopped"}, ...]
     types: heat (orange glow + heat waves + sparks), sparks, cold (blue frost), red (red alert tint),
            dark (fade to dark), flip (turns the scene's main picture upside down and drops it), dust (floating particles)
     at / until: cues like any anim ("w:word", seconds, "end-0.5"). */
  R.buildFx = (list, ctx) => {
    let html = '', anims = [], seed = 11;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    list.forEach((f, k) => {
      const c = `fx${k}`, at = f.at ?? 0, until = f.until;
      const on = (sel, to = 1, d = .8) => anims.push({ sel, at, dur: d, ease: 'inOut', from: { opacity: 0 }, to: { opacity: to } });
      const off = (sel, d = .5) => until !== undefined && anims.push({ sel, at: until, dur: d, to: { opacity: 0 } });
      const sparks = (cls, n, cols) => {
        let h = '';
        for (let i = 0; i < n; i++) h += `<circle class="${cls}" cx="${(200 + rnd() * 680) | 0}" cy="${(950 + rnd() * 400) | 0}" r="${[7, 9, 11, 13][(rnd() * 4) | 0]}" fill="${cols[(rnd() * cols.length) | 0]}" style="filter:drop-shadow(0 0 10px ${cols[0]})"/>`;
        anims.push({ sel: `.${cls}`, at: 0, dur: .01, from: { opacity: 0 }, to: { opacity: 0 } });
        anims.push({ sel: `.${cls}`, at, dur: 2.2, ease: 'out', stagger: .05, from: { opacity: 1, y: 0, x: 0 }, to: { opacity: 0, y: -700, x: 60 } });
        return h;
      };
      if (f.type === 'heat') {
        let waves = '';
        for (let i = 0; i < 6; i++) waves += `<path class="${c}w" d="M${330 + i * 80} 1150 q 18 -40 0 -80 q -18 -40 0 -80 q 18 -40 0 -80" stroke="#ffd0a0" stroke-width="6" fill="none" stroke-linecap="round"/>`;
        html += `<div class="${c}g" style="position:absolute;inset:0;pointer-events:none;background:radial-gradient(60% 40% at 50% 58%,rgba(255,120,30,.95),rgba(255,60,20,.55) 45%,rgba(120,0,0,0) 80%);mix-blend-mode:screen;opacity:0"></div>
          <svg width="1080" height="1920" style="position:absolute;inset:0;pointer-events:none">${waves}${sparks(c + 's', 30, ['#ffb02e', '#ffd92e', '#ff7a3d', '#fff1a8'])}</svg>`;
        on(`.${c}g`, .95, 1.2); off(`.${c}g`);
        anims.push({ sel: `.${c}w`, at: 0, dur: .01, from: { opacity: 0 }, to: { opacity: 0 } });
        anims.push({ sel: `.${c}w`, at, dur: .4, stagger: .12, to: { opacity: .7 } });
        anims.push({ sel: `.${c}w`, at, dur: 3, ease: 'linear', stagger: .12, from: { y: 0 }, to: { y: -260 } });
        off(`.${c}w`, .4);
      } else if (f.type === 'sparks') {
        html += `<svg width="1080" height="1920" style="position:absolute;inset:0;pointer-events:none">${sparks(c + 's', 30, f.colors || ['#ffd92e', '#fff1a8', '#ffb02e'])}</svg>`;
      } else if (f.type === 'cold' || f.type === 'red' || f.type === 'dark') {
        const bg = { cold: 'radial-gradient(80% 60% at 50% 50%,rgba(160,220,255,.15),rgba(40,120,220,.55))', red: '#8a0d00', dark: '#000' }[f.type];
        const blend = { cold: 'screen', red: 'multiply', dark: 'normal' }[f.type];
        html += `<div class="${c}" style="position:absolute;inset:0;pointer-events:none;background:${bg};mix-blend-mode:${blend};opacity:0"></div>`;
        on(`.${c}`, f.amount ?? (f.type === 'dark' ? .7 : .6)); off(`.${c}`);
      } else if (f.type === 'dust') {
        let h = '';
        for (let i = 0; i < 40; i++) h += `<circle class="${c}d" cx="${(rnd() * 1080) | 0}" cy="${(rnd() * 1920) | 0}" r="${(2 + rnd() * 4).toFixed(1)}" fill="#fff" opacity=".5"/>`;
        html += `<svg width="1080" height="1920" style="position:absolute;inset:0;pointer-events:none">${h}</svg>`;
        anims.push({ sel: `.${c}d`, at, dur: ctx.dur, ease: 'linear', stagger: .02, from: { y: 0, x: 0 }, to: { y: -160, x: 40 } });
      } else if (f.type === 'flip') {
        anims.push({ sel: f.sel || '.mv, .kb, .art0', at, dur: .9, ease: 'inOut', from: { rotate: 0, scale: 1, y: 0 }, to: { rotate: 180, scale: .45, y: 420 } });
      }
    });
    return { html, anims };
  };
})();
