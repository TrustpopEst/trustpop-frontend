(() => {
  const doc = document.documentElement;
  doc.classList.add('js');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Sticky nav */
  const nav = document.getElementById('nav');
  const onScroll = () => nav.classList.toggle('solid', scrollY > 60);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* Scroll reveal */
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: .12, rootMargin: '0px 0px -6% 0px' });
  document.querySelectorAll('.reveal').forEach((el, i) => {
    el.style.transitionDelay = (i % 4) * 90 + 'ms'; io.observe(el);
  });

  /* Visibility helper: pause loops off-screen */
  const visible = new WeakMap();
  const vio = new IntersectionObserver(es => es.forEach(e => visible.set(e.target, e.isIntersecting)));
  const watch = el => { visible.set(el, true); vio.observe(el); };

  /* ================= SILK ================= */
  (function silk() {
    const c = document.getElementById('silk'); if (!c) return; const g = c.getContext('2d');
    let w, h, dpr, t = 0;
    const m = { x: .5, y: .5, tx: .5, ty: .5 };
    const bands = 9;
    const size = () => {
      dpr = Math.min(devicePixelRatio || 1, 1.5);
      w = c.width = c.clientWidth * dpr * .6; h = c.height = c.clientHeight * dpr * .6; // render at 60% for speed
    };
    size(); addEventListener('resize', size);
    const move = e => {
      const r = c.getBoundingClientRect(), p = e.touches ? e.touches[0] : e;
      m.tx = (p.clientX - r.left) / r.width; m.ty = (p.clientY - r.top) / r.height;
    };
    addEventListener('pointermove', move, { passive: true });
    addEventListener('touchmove', move, { passive: true });
    watch(c);
    const draw = () => {
      requestAnimationFrame(draw);
      if (!visible.get(c)) return;
      m.x += (m.tx - m.x) * .04; m.y += (m.ty - m.y) * .04;
      t += reduce ? 0 : .006;
      g.globalCompositeOperation = 'source-over';
      const bg = g.createLinearGradient(0, 0, w, h);
      bg.addColorStop(0, '#3a0f13'); bg.addColorStop(.5, '#52171c'); bg.addColorStop(1, '#2b0a0d');
      g.fillStyle = bg; g.fillRect(0, 0, w, h);
      g.globalCompositeOperation = 'lighter';
      for (let i = 0; i < bands; i++) {
        const k = i / bands, base = h * (.15 + k * .8);
        const amp = h * (.08 + .05 * Math.sin(t + i));
        const hue = [350, 8, 18][i % 3];
        const grad = g.createLinearGradient(0, base - amp, 0, base + amp * 2.2);
        grad.addColorStop(0, `hsla(${hue},55%,45%,0)`);
        grad.addColorStop(.45, `hsla(${hue},60%,${38 + k * 22}%,.20)`);
        grad.addColorStop(.55, `hsla(${hue + 6},70%,${70 + k * 10}%,.12)`);
        grad.addColorStop(1, `hsla(${hue},55%,30%,0)`);
        g.fillStyle = grad;
        g.beginPath(); g.moveTo(0, h);
        for (let x = 0; x <= w; x += 12) {
          const nx = x / w;
          const dx = nx - m.x, dy = (base / h) - m.y;
          const pull = Math.exp(-(dx * dx * 9 + dy * dy * 5)) * h * .12 * (m.y - .5 + .2);
          const y = base
            + Math.sin(nx * 3.2 + t * 1.4 + i * .7) * amp
            + Math.sin(nx * 7.1 - t * 1.9 + i) * amp * .35
            + pull;
          g.lineTo(x, y);
        }
        g.lineTo(w, h); g.closePath(); g.fill();
      }
    };
    draw();
  })();

  /* ================= POND RIPPLE (WebGL) ================= */
  (function pond() {
    const wrap = document.querySelector('.ripple-wrap'), c = document.getElementById('pond'), img = document.getElementById('pond-src');
    if (!wrap || !c) return;
    const gl = c.getContext('webgl', { antialias: false, premultipliedAlpha: false });
    if (!gl) return;
    const N = 8; // max simultaneous drops
    const vs = 'attribute vec2 p;varying vec2 uv;void main(){uv=p*.5+.5;uv.y=1.-uv.y;gl_Position=vec4(p,0,1);}';
    const fs = `precision mediump float;varying vec2 uv;uniform sampler2D tex;uniform float t;uniform vec4 d[${N}];
      void main(){
        vec2 off=vec2(0.);
        for(int i=0;i<${N};i++){
          float age=t-d[i].z; if(d[i].w<.5||age<0.||age>3.5) continue;
          vec2 v=uv-d[i].xy; float r=length(v);
          float front=age*.28;
          float wave=sin((r-front)*60.)*exp(-pow((r-front)*7.,2.))*exp(-age*1.1);
          off+=normalize(v+1e-4)*wave*.018;
        }
        vec3 col=texture2D(tex,uv+off).rgb;
        col+=vec3(length(off)*2.2);
        gl_FragColor=vec4(col,1.);
      }`;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null; };
    const v = sh(gl.VERTEX_SHADER, vs), f = sh(gl.FRAGMENT_SHADER, fs);
    if (!v || !f) return;
    const pr = gl.createProgram(); gl.attachShader(pr, v); gl.attachShader(pr, f); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
    gl.useProgram(pr);
    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const U = { t: gl.getUniformLocation(pr, 't'), d: gl.getUniformLocation(pr, 'd') };
    const drops = new Float32Array(N * 4); let di = 0, t0 = performance.now(), last = 0;
    const tex = gl.createTexture();
    const load = () => {
      try {
        gl.bindTexture(gl.TEXTURE_2D, tex);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
        [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(p => gl.texParameteri(gl.TEXTURE_2D, p, gl.CLAMP_TO_EDGE));
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        wrap.classList.add('gl'); size(); watch(c); loop();
        drop(.5, .35); // first drop invites interaction
      } catch (e) { /* keep static image fallback */ }
    };
    const size = () => {
      const dpr = Math.min(devicePixelRatio || 1, 1.5);
      c.width = wrap.clientWidth * dpr; c.height = wrap.clientHeight * dpr; gl.viewport(0, 0, c.width, c.height);
    };
    addEventListener('resize', () => wrap.classList.contains('gl') && size());
    const now = () => (performance.now() - t0) / 1000;
    const drop = (x, y) => { drops.set([x, y, now(), 1], (di++ % N) * 4); };
    const pos = e => { const r = c.getBoundingClientRect(); return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; };
    c.addEventListener('pointerdown', e => { wrap.classList.add('touched'); drop(...pos(e)); });
    c.addEventListener('pointermove', e => {
      if (performance.now() - last > 140) { last = performance.now(); wrap.classList.add('touched'); drop(...pos(e)); }
    });
    function loop() {
      requestAnimationFrame(loop);
      if (!visible.get(c)) return;
      gl.uniform1f(U.t, now()); gl.uniform4fv(U.d, drops);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }
    if (img.complete && img.naturalWidth) load(); else img.addEventListener('load', load);
  })();

  /* ================= QUOTES ================= */
  (function quotes() {
    const qs = [...document.querySelectorAll('.quote')], dots = document.getElementById('dots');
    if (!qs.length) return;
    let i = 0, timer;
    const btns = qs.map((_, n) => {
      const b = document.createElement('button'); b.setAttribute('aria-label', 'Arvustus ' + (n + 1));
      b.onclick = () => { go(n); restart(); }; dots.appendChild(b); return b;
    });
    const go = n => { i = n; qs.forEach((q, k) => q.classList.toggle('active', k === n)); btns.forEach((b, k) => b.classList.toggle('on', k === n)); };
    const restart = () => { clearInterval(timer); if (!reduce) timer = setInterval(() => go((i + 1) % qs.length), 6500); };
    go(0); restart();
  })();

  /* ================= MOBILE NAV ================= */
  const burger = document.getElementById('burger'), mnav = document.getElementById('mnav');
  if (burger) {
    burger.onclick = () => {
      const o = mnav.classList.toggle('open'); burger.setAttribute('aria-expanded', o);
      document.body.style.overflow = o ? 'hidden' : '';
    };
    mnav.querySelectorAll('a').forEach(a => a.onclick = () => { mnav.classList.remove('open'); burger.setAttribute('aria-expanded', false); document.body.style.overflow = ''; });
  }

  /* ================= LAZY VIDEO: load & play only when visible ================= */
  const vio2 = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target;
    if (e.isIntersecting) {
      if (!v.src && v.dataset.src) v.src = v.dataset.src;
      if (!reduce) v.play().catch(() => {});
    } else v.pause();
  }), { threshold: .35 });
  document.querySelectorAll('video[data-src]').forEach(v => { v.controls = reduce; vio2.observe(v); });

  /* ================= PRODUCT GALLERY ================= */
  const gm = document.getElementById('gmain');
  document.querySelectorAll('.th').forEach(b => b.onclick = () => {
    document.querySelectorAll('.th').forEach(x => x.classList.toggle('on', x === b));
    gm.style.opacity = 0; const src = b.querySelector('img').src;
    setTimeout(() => { gm.src = src; gm.style.opacity = 1; }, 180);
  });

  /* ================= HERO PRODUCT PARALLAX ================= */
  const hp = document.querySelector('.hero-product');
  if (hp && !reduce && matchMedia('(pointer:fine)').matches) {
    addEventListener('pointermove', e => {
      hp.style.setProperty('--px', (e.clientX / innerWidth - .5).toFixed(3));
      hp.style.setProperty('--py', (e.clientY / innerHeight - .5).toFixed(3));
    }, { passive: true });
  }
})();
