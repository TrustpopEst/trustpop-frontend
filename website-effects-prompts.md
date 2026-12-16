# Website Effects Prompt Library

How to use: paste the **Base rules** once at the start of a build, then paste any effect prompt(s) you want.
Replace [BRACKETS] with your own content (brand, colours, images, headline).

---

## Base rules (paste first, applies to every effect)

```
When adding any effect below, follow these rules:
- Pure HTML/CSS/JS, or React if the project already uses it. Only add a library
  (three.js, GSAP, OGL) when the effect truly needs it, and say which one.
- Respect `prefers-reduced-motion`: show a calm static fallback instead of the effect.
- Must work on touch: if the effect uses the mouse, map it to touch/drag or scroll on mobile.
- 60fps: use requestAnimationFrame, transform/opacity only, canvas/WebGL for heavy effects,
  pause when the tab or section is off-screen (IntersectionObserver), cap devicePixelRatio at 2.
- Never block content: headings, text and buttons stay readable and clickable on top of the effect.
- Keep it a self-contained component (one file/section) with variables at the top for colours, speed, intensity.
- Don't make the page look generic: use a distinctive palette and typography for [BRAND/TOPIC].
```

---

## Set A: the "10 effects AI won't add unless you ask"

### 1. Glass shatter
```
Add a glass shatter effect to [hero image / section]. On click (or when scrolled into view),
the image breaks into 30-60 Voronoi/triangular shards that crack outward from the click point,
then fall with gravity, rotate in 3D, and fade out to reveal [next section/content]. Each shard
shows its slice of the original image and has a thin bright edge highlight. Use canvas or
CSS clip-path shards. Include a "reset" so it can replay.
```

### 2. Silk page
```
Make the page background a flowing silk/satin fabric. Use a WebGL fragment shader (or canvas)
with layered sine/noise waves that create soft folds and specular highlights. Colours:
[COLOR 1], [COLOR 2], [COLOR 3]. The fabric ripples gently on its own and bends toward the
cursor/scroll. Content sits above it with enough contrast.
```

### 3. Flashlight mode
```
Make the page dark. A soft circular spotlight (radius ~180px, feathered edge) follows the cursor
(smoothly lerped) and reveals the content underneath, including hidden text/images only visible
inside the light. On touch devices, the light follows the finger. Use a CSS radial-gradient mask
driven by CSS variables --x and --y. Add a toggle button "Lights on/off".
```

### 4. Pour scroll
```
As the user scrolls, [COLOR/LIQUID e.g. honey, ink, paint] pours down the page from the top like
a thick liquid. Scroll progress controls how much of the page is filled. Use an SVG path or
canvas with wavy, dripping leading edge (metaball-style drips). The liquid colour transitions
between sections: [COLOR A] -> [COLOR B]. Text inside flipped sections changes colour for contrast.
```

### 5. Pond ripple
```
Add a water ripple effect to [hero image]. Clicking or moving the cursor creates expanding
concentric ripples that distort the image underneath (refraction), then fade out. Implement a
WebGL 2D wave-equation (height-map) shader, or a lighter displacement-map canvas version.
Add subtle ambient droplets every few seconds so it feels alive.
```

### 6. Photo trail
```
As the cursor moves over [section], leave a trail of photos from [IMAGE LIST]. Spawn a new image
each time the cursor moves ~80px, position it at the cursor with slight random rotation, scale it
in, keep it a moment, then fade/shrink it away in order. Keep max ~12 images in the DOM, reuse
elements (pooling). On mobile, spawn on touchmove.
```

### 7. Sunset scroll
```
Make the page background a sky that moves through a day-to-night cycle as the user scrolls:
dawn -> midday -> golden hour -> sunset -> dusk -> stars. Use a fixed-position gradient driven
by scroll progress (interpolate between colour stops), a sun/moon that travels along an arc, and
fade in stars at the end. Text colours shift to stay readable.
```

### 8. Follow text
```
Add text that follows the cursor with a trailing delay: each letter of "[YOUR TEXT]" is its own
element and follows the pointer with increasing lag (spring/lerp), forming a flowing snake.
Letters scale slightly on speed. Hide the default cursor in the section. On touch, follow the
finger or idle-wave on its own.
```

### 9. Book flip
```
Build a 3D book/page-flip component for [content/pages]. Pages turn realistically with CSS 3D
transforms (perspective, rotateY, backface-visibility), a soft shadow gradient on the turning
page, and paper-curl feel. Click or drag the page corner to flip; arrow keys also work.
Responsive: single-page on mobile.
```

### 10. Liquid glass
```
Create "liquid glass" cards/buttons: translucent panels with backdrop-filter blur + saturation,
bright specular edge highlights, an inner shadow, and subtle refraction. The highlight moves with
the cursor, and the panel gently wobbles/stretches on hover like a water droplet. Use an SVG
feDisplacementMap filter for real refraction where supported with a graceful blur-only fallback.
```

---

## Set B: the "300 components that don't look like AI slop" picks

### 11. Tunnel 3D
```
Build a 3D tunnel hero: a infinite tunnel of frames/rings/images rushing toward the camera.
Use three.js (or CSS 3D). Mouse moves the camera look-direction; scrolling controls speed.
Fog fades the far end. Headline "[TEXT]" sits centered over it.
```

### 12. Fluid cursor
```
Add a full-screen WebGL fluid simulation (Navier-Stokes smoke/ink) that reacts to the cursor
or touch: moving the pointer injects coloured dye and velocity that swirls and dissipates.
Colours: [PALETTE]. Render it behind the content with pointer-events handled on the window.
Lower the simulation resolution on mobile.
```

### 13. Text pressure
```
Make a headline whose letters react to cursor proximity using a variable font: nearer letters get
heavier (wght), wider (wdth) and taller. Smoothly interpolate per-letter and ease back when the
cursor leaves. Use a variable font like [Roboto Flex / Inter / any]. Falls back to normal text
on touch with a gentle auto-wave.
```

### 14. Carousel ring
```
Build a 3D ring carousel: [N] cards arranged around a circle in 3D space (CSS 3D or three.js).
Drag/swipe/scroll rotates the ring with inertia; the front card scales up and is in focus, the
others tilt away and dim. Clicking a card brings it to front. Keyboard accessible.
```

### 15. Image trail
```
Similar to the photo trail, but images are smoothly interpolated along the cursor path and follow
it with velocity-based scale and skew. Images stack with z-index in order and exit in a wipe/clip
reveal. Use GSAP-style easing (cubic-bezier) and object pooling.
```

### 16. Cloth flag
```
Render a flag/cloth that waves in the wind: a subdivided plane in WebGL (three.js/OGL) with
vertex-shader waves, lighting that shows the folds, and wind that reacts to the cursor and
scroll. Texture is [IMAGE/LOGO]. Pinned on the left edge.
```

### 17. Metaball lava
```
Add a "metaball lava" background: glowing blobs of [COLOR 1 -> COLOR 2 gradient] that drift,
merge and split like a lava lamp using a metaball fragment shader (sum of radial falloffs with a
threshold) or canvas + SVG goo filter. One blob follows the cursor and merges with the rest.
Text and buttons are layered above with strong contrast.
```

---

## Prompt for generating even more effects
```
Think of 10 more signature website effects (scroll, cursor, WebGL, typography) that a standard
AI-generated site would never include. For each: name, one-sentence description, and a ready
to paste prompt written in the same format as the Effects Library above.
```
