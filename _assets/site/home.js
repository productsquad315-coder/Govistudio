// Product demos: fetch only when near the viewport, play only while visible.
(() => {
  const videos = document.querySelectorAll('video[data-src]');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches || navigator.connection?.saveData;
  if (still || !('IntersectionObserver' in window)) {
    videos.forEach((v) => { v.src = v.dataset.src; v.preload = 'none'; v.controls = true; });
    return;
  }
  const io = new IntersectionObserver((entries) => entries.forEach(({ target: v, isIntersecting }) => {
    if (!isIntersecting) return v.pause();
    if (!v.src) v.src = v.dataset.src;
    v.play().catch(() => { v.controls = true; });
  }), { threshold: 0.25 });
  videos.forEach((v) => io.observe(v));
})();
