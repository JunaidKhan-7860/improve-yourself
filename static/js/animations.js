window.IYAnimations = {
  showXpPopup(amount, label) {
    const el = document.getElementById('xp-popup');
    if (!el || typeof gsap === 'undefined') return;
    el.textContent = `+${amount} XP${label ? ' · ' + label : ''}`;
    el.classList.remove('hidden');
    gsap.fromTo(el, { scale: 0.5, opacity: 0 }, {
      scale: 1,
      opacity: 1,
      duration: 0.4,
      ease: 'back.out(2)',
      onComplete: () => {
        gsap.to(el, {
          opacity: 0,
          y: -40,
          delay: 1.2,
          duration: 0.5,
          onComplete: () => el.classList.add('hidden'),
        });
      },
    });
  },

  showLevelUp(level) {
    const overlay = document.getElementById('level-up');
    const num = document.getElementById('level-up-num');
    if (!overlay || !num) return;
    num.textContent = level;
    overlay.classList.remove('hidden');
    overlay.classList.add('show');
    if (typeof gsap !== 'undefined') {
      gsap.from('.level-up-card', { scale: 0.6, opacity: 0, duration: 0.5, ease: 'back.out(1.7)' });
    }
    setTimeout(() => {
      overlay.classList.add('hidden');
      overlay.classList.remove('show');
    }, 3200);
  },

  initPage() {
    if (typeof gsap === 'undefined') return;

    gsap.from('[data-animate="hero"]', {
      y: 30,
      opacity: 0,
      duration: 0.7,
      ease: 'power3.out',
    });

    gsap.from('[data-animate="card"]', {
      y: 24,
      opacity: 0,
      duration: 0.5,
      stagger: 0.08,
      delay: 0.15,
      ease: 'power2.out',
    });

    gsap.from('[data-animate="row"]', {
      x: -12,
      opacity: 0,
      duration: 0.35,
      stagger: 0.04,
      delay: 0.2,
    });

    document.querySelectorAll('.premium-xp').forEach((bar) => {
      const pct = bar.dataset.progress || 0;
      const fill = bar.querySelector('.xp-fill');
      const glow = bar.querySelector('.xp-glow');
      if (fill) gsap.to(fill, { width: `${pct}%`, duration: 1.2, ease: 'power2.out', delay: 0.3 });
      if (glow) gsap.to(glow, { width: `${pct}%`, duration: 1.2, ease: 'power2.out', delay: 0.3 });
    });
  },

  animateCounter(el, target, duration = 1.2) {
    if (typeof gsap === 'undefined') {
      el.textContent = target;
      return;
    }
    const obj = { val: 0 };
    gsap.to(obj, {
      val: target,
      duration,
      ease: 'power2.out',
      onUpdate: () => { el.textContent = Math.round(obj.val); },
    });
  },
};

document.addEventListener('DOMContentLoaded', () => {
  IYAnimations.initPage();
});
