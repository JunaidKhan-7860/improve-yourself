document.addEventListener('DOMContentLoaded', () => {
  const toggle = document.getElementById('nav-toggle');
  const links = document.getElementById('nav-links');
  toggle?.addEventListener('click', () => links?.classList.toggle('open'));

  document.querySelectorAll('[data-animate="flash"]').forEach((el, i) => {
    if (typeof gsap !== 'undefined') {
      gsap.from(el, { x: 20, opacity: 0, delay: i * 0.1, duration: 0.4 });
    }
  });

  function formatCountdown(ms) {
    if (ms <= 0) return 'Refreshing soon';
    const total = Math.floor(ms / 1000);
    const hours = Math.floor(total / 3600);
    const minutes = Math.floor((total % 3600) / 60);
    const seconds = total % 60;
    if (hours > 0) {
      return `Refreshes in ${hours}h ${minutes}m`;
    }
    if (minutes > 0) {
      return `Refreshes in ${minutes}m ${seconds}s`;
    }
    return `Refreshes in ${seconds}s`;
  }

  function updateCountdowns() {
    document.querySelectorAll('.countdown').forEach((el) => {
      const expiresAt = el.dataset.expiresAt;
      if (!expiresAt) return;
      const then = new Date(expiresAt);
      if (Number.isNaN(then.getTime())) return;
      const remaining = then.getTime() - Date.now();
      el.textContent = formatCountdown(remaining);
    });
  }

  updateCountdowns();
  setInterval(updateCountdowns, 1000 * 30);
});
