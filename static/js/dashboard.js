document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.counter[data-count]').forEach((el) => {
    const target = parseInt(el.dataset.count, 10) || 0;
    if (window.IYAnimations) {
      IYAnimations.animateCounter(el, target);
    } else {
      el.textContent = target;
    }
  });

  const ring = document.querySelector('.ring-fill');
  if (ring && typeof gsap !== 'undefined') {
    const offset = ring.style.strokeDashoffset;
    gsap.from(ring, {
      strokeDashoffset: 276,
      duration: 1.2,
      ease: 'power2.out',
    });
  }
});
