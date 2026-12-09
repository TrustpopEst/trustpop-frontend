gsap.registerPlugin(ScrollTrigger);
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.body.classList.add('loading');

// Smooth scroll
const lenis = new Lenis({ lerp: 0.085, smoothWheel: !reduce });
lenis.on('scroll', ScrollTrigger.update);
gsap.ticker.add(t => lenis.raf(t * 1000));
gsap.ticker.lagSmoothing(0);
document.querySelectorAll('a[href^="#"]').forEach(a => a.addEventListener('click', e => {
  e.preventDefault(); lenis.scrollTo(a.getAttribute('href'), { duration: 1.8 });
}));

// Cursor + magnetic
const cur = document.querySelector('.cursor');
const cx = gsap.quickTo(cur, 'x', { duration: .35, ease: 'power3' });
const cy = gsap.quickTo(cur, 'y', { duration: .35, ease: 'power3' });
addEventListener('mousemove', e => { cx(e.clientX); cy(e.clientY); });
document.querySelectorAll('[data-magnet], .card, .craft li').forEach(el => {
  el.addEventListener('mouseenter', () => cur.classList.add('big'));
  el.addEventListener('mouseleave', () => { cur.classList.remove('big'); gsap.to(el, { x: 0, y: 0, duration: .7, ease: 'elastic.out(1,.4)' }); });
  if (el.hasAttribute('data-magnet')) el.addEventListener('mousemove', e => {
    const r = el.getBoundingClientRect();
    gsap.to(el, { x: (e.clientX - r.left - r.width / 2) * .3, y: (e.clientY - r.top - r.height / 2) * .3, duration: .4 });
  });
});

// Intro timeline
const count = { v: 0 }, counter = document.querySelector('.loader-count b');
const intro = gsap.timeline({ defaults: { ease: 'expo.out' } });
intro
  .from('.loader-word span', { yPercent: 110, duration: 1.2 })
  .to(count, { v: 100, duration: 1.8, ease: 'power2.inOut', onUpdate: () => counter.textContent = Math.round(count.v) }, 0.2)
  .to('.loader-line', { scaleX: 1, duration: 1.8, ease: 'power2.inOut' }, 0.2)
  .to('.loader-inner', { opacity: 0, y: -30, duration: .6 }, '+=.1')
  .to('.loader', { yPercent: -100, duration: 1.3, ease: 'expo.inOut' }, '-=.2')
  .add(() => document.body.classList.remove('loading'), '-=.8')
  .from('.hero h1 .line > span', { yPercent: 115, rotate: 4, transformOrigin: 'left bottom', duration: 1.6, stagger: .14 }, '-=.7')
  .from('.eyebrow, .hero-foot, .nav', { opacity: 0, y: 24, duration: 1.2, stagger: .1 }, '-=1.1')
  .from('.ring', { scale: .6, opacity: 0, duration: 2.4, stagger: .15 }, '-=1.8');

// Ambient hero motion
gsap.to('.r1', { rotate: 360, duration: 60, repeat: -1, ease: 'none' });
gsap.to('.o1', { x: -60, y: 40, duration: 9, yoyo: true, repeat: -1, ease: 'sine.inOut' });
gsap.to('.o2', { x: 70, y: -40, duration: 11, yoyo: true, repeat: -1, ease: 'sine.inOut' });
gsap.to('.hero-bg', { yPercent: 25, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
gsap.to('.hero h1', { yPercent: -18, opacity: .2, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });

// Marquee reacts to scroll velocity
const track = document.querySelector('.track');
const loop = gsap.to(track, { xPercent: -50, duration: 28, ease: 'none', repeat: -1 });
ScrollTrigger.create({ onUpdate: s => gsap.to(loop, { timeScale: 1 + Math.abs(s.getVelocity()) / 350 * Math.sign(s.direction || 1), duration: .3, overwrite: true, onComplete: () => gsap.to(loop, { timeScale: 1, duration: 1 }) }) });

// Manifesto word-by-word scrub
const m = document.querySelector('.reveal-words');
m.innerHTML = m.textContent.trim().split(/\s+/).map(w => `<span class="w">${w}</span>`).join(' ');
gsap.to('.reveal-words .w', { opacity: 1, stagger: .1, ease: 'none', scrollTrigger: { trigger: m, start: 'top 80%', end: 'bottom 45%', scrub: true } });

// Horizontal pinned showcase
const wt = document.querySelector('.work-track');
const dist = () => wt.scrollWidth - innerWidth;
gsap.to(wt, { x: () => -dist(), ease: 'none', scrollTrigger: { trigger: '.work', start: 'top top', end: () => '+=' + dist() * 1.2, pin: '.work-pin', scrub: 1, invalidateOnRefresh: true, anticipatePin: 1 } });
gsap.to('.progress i', { scaleX: 1, ease: 'none', scrollTrigger: { trigger: '.work', start: 'top top', end: () => '+=' + dist() * 1.2, scrub: true } });
gsap.utils.toArray('.card .art').forEach(a => gsap.fromTo(a, { clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0% 0)', duration: 1.4, ease: 'expo.out', scrollTrigger: { trigger: '.work', start: 'top 70%' } }));

// Craft rows
gsap.utils.toArray('.craft li').forEach(li => gsap.from(li.children, { y: 50, opacity: 0, duration: 1.2, stagger: .12, ease: 'expo.out', scrollTrigger: { trigger: li, start: 'top 88%' } }));

// Counters
document.querySelectorAll('.stats b').forEach(b => {
  const o = { v: 0 };
  gsap.to(o, { v: +b.dataset.to, duration: 2.4, ease: 'power3.out', onUpdate: () => b.textContent = Math.round(o.v), scrollTrigger: { trigger: b, start: 'top 90%' } });
});

// Contact
gsap.from('.big span > *', { yPercent: 110, duration: 1.5, stagger: .15, ease: 'expo.out', scrollTrigger: { trigger: '.big', start: 'top 80%' } });
gsap.from('.cta', { opacity: 0, y: 40, duration: 1.2, ease: 'expo.out', scrollTrigger: { trigger: '.cta', start: 'top 95%' } });
