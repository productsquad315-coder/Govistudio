(function () {
  var html = document.documentElement;

  function boot() {
    if (html.classList.contains('has-motion')) return;
    if (!('IntersectionObserver' in window)) return;
    var els = document.querySelectorAll('.hero, .journey, .stance, .deck.deck--products');
    if (!els.length) return;
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('rm-in');
            io.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: '0px 0px -8% 0px' }
    );
    els.forEach(function (el) {
      el.classList.add('rm-fade');
      io.observe(el);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
