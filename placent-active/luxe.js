(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- gold dust (one canvas per .lx-dust, paused off-screen) ---- */
  document.querySelectorAll('.lx-dust').forEach(c => {
    const g = c.getContext('2d'); let w, h, dpr, vis = true, mx = .5, my = .5;
    const N = innerWidth < 700 ? 40 : 90, P = [];
    const size = () => { dpr = Math.min(devicePixelRatio || 1, 1.5); w = c.width = c.clientWidth * dpr; h = c.height = c.clientHeight * dpr; };
    size(); addEventListener('resize', size);
    for (let i = 0; i < N; i++) P.push({ x: Math.random(), y: Math.random(), r: Math.random() * 1.8 + .4, s: Math.random() * .00035 + .00008, a: Math.random() * Math.PI * 2, tw: Math.random() * 3 });
    new IntersectionObserver(e => vis = e[0].isIntersecting).observe(c);
    addEventListener('pointermove', e => { mx = e.clientX / innerWidth; my = e.clientY / innerHeight; }, { passive: true });
    let t = 0;
    (function loop() {
      requestAnimationFrame(loop); if (!vis) return;
      t += .016; g.clearRect(0, 0, w, h);
      for (const p of P) {
        if (!reduce) { p.y -= p.s * 16; p.x += Math.sin(t * .5 + p.a) * .0002 + (mx - .5) * .00012; if (p.y < -.02) { p.y = 1.02; p.x = Math.random(); } }
        const tw = .45 + .55 * Math.abs(Math.sin(t * .9 + p.tw));
        const x = p.x * w, y = p.y * h, r = p.r * dpr * 2.4;
        const gr = g.createRadialGradient(x, y, 0, x, y, r * 3);
        gr.addColorStop(0, `rgba(255,236,180,${.85 * tw})`); gr.addColorStop(.35, `rgba(214,170,90,${.35 * tw})`); gr.addColorStop(1, 'rgba(201,163,90,0)');
        g.fillStyle = gr; g.beginPath(); g.arc(x, y, r * 3, 0, 7); g.fill();
      }
    })();
  });

  /* ---- manifesto: words light up with scroll ---- */
  const words = [...document.querySelectorAll('#words .w')];
  if (words.length) {
    const upd = () => {
      const r = document.getElementById('words').getBoundingClientRect();
      const p = Math.min(1, Math.max(0, (innerHeight * .85 - r.top) / (r.height + innerHeight * .35)));
      const n = Math.round(p * words.length);
      words.forEach((w, i) => w.classList.toggle('on', reduce || i < n));
    };
    addEventListener('scroll', upd, { passive: true }); upd();
  }

  /* ---- ritual: highlight active panel + progress ---- */
  const panels = [...document.querySelectorAll('.lx-panel')], prog = [...document.querySelectorAll('.lx-prog li')];
  if (panels.length) {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { panels.forEach(p => p.classList.toggle('on', p === e.target)); const i = panels.indexOf(e.target); prog.forEach((l, k) => l.classList.toggle('on', k <= i)); }
    }), { rootMargin: '-35% 0px -35% 0px' });
    panels.forEach(p => io.observe(p));
  }

  /* ---- counters ---- */
  const nio = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return; nio.unobserve(e.target);
    const el = e.target, to = parseFloat(el.dataset.n), dec = +(el.dataset.dec || 0), suf = el.dataset.suffix || '';
    const fmt = v => (dec ? v.toFixed(dec).replace('.', ',') : Math.round(v).toLocaleString('et-EE').replace(/\u00a0/g, ' ')) + suf;
    if (reduce || to === 2008) { el.textContent = fmt(to); return; }
    const t0 = performance.now(), d = 1800;
    (function tick(t) { const k = Math.min(1, (t - t0) / d), ease = 1 - Math.pow(1 - k, 3); el.textContent = fmt(to * ease); if (k < 1) requestAnimationFrame(tick); })(t0);
  }), { threshold: .6 });
  document.querySelectorAll('[data-n]').forEach(el => nio.observe(el));

  /* ---- quotes ---- */
  const qs = [...document.querySelectorAll('.lx-q')];
  if (qs.length > 1 && !reduce) { let i = 0; setInterval(() => { qs[i].classList.remove('on'); i = (i + 1) % qs.length; qs[i].classList.add('on'); }, 5500); }
})();
