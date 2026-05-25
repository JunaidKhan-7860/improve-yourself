(function () {
  const steps = document.querySelectorAll('.onboard-step');
  const dots = document.querySelectorAll('.step-dots .dot');
  let current = 0;

  function showStep(i) {
    steps.forEach((s, idx) => s.classList.toggle('active', idx === i));
    dots.forEach((d, idx) => d.classList.toggle('active', idx === Math.min(i, dots.length - 1)));
    current = i;
    if (typeof gsap !== 'undefined') {
      gsap.from(steps[i], { opacity: 0, y: 20, duration: 0.45, ease: 'power2.out' });
    }
  }

  document.querySelectorAll('.btn-next').forEach((btn) => {
    btn.addEventListener('click', () => {
      const step = steps[current];
      const radios = step.querySelectorAll('input[type="radio"][required], input[type="radio"]:checked');
      const named = step.querySelector('input[type="radio"][name]');
      if (named) {
        const group = step.querySelector(`input[name="${named.name}"]:checked`);
        if (!group) {
          alert('Pehle ek option choose kar.');
          return;
        }
      }
      if (current < steps.length - 1) showStep(current + 1);
    });
  });

  document.querySelectorAll('.btn-prev').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (current > 0) showStep(current - 1);
    });
  });

  document.querySelectorAll('.path-card input').forEach((input) => {
    input.addEventListener('change', () => {
      const theme = input.closest('.path-card')?.dataset.themePreview || 'cyan';
      document.documentElement.setAttribute('data-theme', theme);
    });
  });
})();
