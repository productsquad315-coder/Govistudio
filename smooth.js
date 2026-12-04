/* Native scrolling keeps pinned animations in sync. The desktop card response remains frame-throttled. */
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(pointer: fine)').matches;
  if (reduce || !fine) return;

  const css = document.createElement('style');
  css.textContent = `
    .fcase__media{transform:perspective(1100px) rotateX(var(--tx,0deg)) rotateY(var(--ty,0deg)) scale(var(--ts,1));transition:transform .6s cubic-bezier(.2,.7,.2,1);will-change:transform;transform-style:preserve-3d}
    .fcase__media.is-tilt{transition:transform .12s linear}
    .fcase__media::after{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;z-index:5;opacity:var(--to,0);transition:opacity .5s;background:radial-gradient(circle at var(--mx,50%) var(--my,50%),rgba(255,255,255,.16),rgba(189,108,247,.08) 28%,transparent 55%);mix-blend-mode:screen}`;
  document.head.append(css);

  let active = null;
  let pending = null;
  let frame = 0;
  const reset = (media) => {
    if (!media) return;
    media.classList.remove('is-tilt');
    ['--tx', '--ty', '--ts', '--to'].forEach((property) => media.style.removeProperty(property));
    if (active === media) active = null;
  };
  const render = () => {
    frame = 0;
    if (!pending) return;
    const { media, x, y } = pending;
    pending = null;
    const rect = media.getBoundingClientRect();
    const relativeX = (x - rect.left) / rect.width;
    const relativeY = (y - rect.top) / rect.height;
    if (relativeX < -0.2 || relativeX > 1.2 || relativeY < -0.2 || relativeY > 1.2) return reset(media);
    if (getComputedStyle(media).position === 'static') media.style.position = 'relative';
    media.classList.add('is-tilt');
    media.style.setProperty('--ty', ((relativeX - 0.5) * 7).toFixed(2) + 'deg');
    media.style.setProperty('--tx', ((0.5 - relativeY) * 5).toFixed(2) + 'deg');
    media.style.setProperty('--ts', '1.012');
    media.style.setProperty('--mx', (relativeX * 100).toFixed(1) + '%');
    media.style.setProperty('--my', (relativeY * 100).toFixed(1) + '%');
    media.style.setProperty('--to', '1');
  };
  addEventListener('pointermove', (event) => {
    const card = event.target.closest?.('.fcase__media, .fcase');
    const media = card ? (card.classList.contains('fcase') ? card.querySelector('.fcase__media') : card) : null;
    if (active && active !== media) reset(active);
    if (!media) return;
    active = media;
    pending = { media, x: event.clientX, y: event.clientY };
    if (!frame) frame = requestAnimationFrame(render);
  }, { passive: true });
})();
