(function () {
  const CIRCUMFERENCE = 553;
  const timeEl = document.getElementById('timer-time');
  const modeLabel = document.getElementById('timer-mode-label');
  const ring = document.getElementById('ring-progress');
  const startBtn = document.getElementById('timer-start');
  const pauseBtn = document.getElementById('timer-pause');
  const finishBtn = document.getElementById('timer-finish');
  const resetBtn = document.getElementById('timer-reset');
  const overlay = document.getElementById('focus-overlay');
  const overlayTime = document.getElementById('overlay-time');
  const completeModal = document.getElementById('complete-modal');
  const modeBtns = document.querySelectorAll('.mode-btn');

  if (!timeEl) return;

  let mode = 'pomodoro';
  let targetSeconds = 1500;
  let remaining = 1500;
  let elapsed = 0;
  let running = false;
  let isStopwatch = false;
  let intervalId = null;
  let startedAt = 0;

  function format(sec) {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
  }

  function updateRing() {
    if (!ring) return;
    if (isStopwatch) {
      const pct = Math.min(1, (elapsed % 3600) / 3600);
      ring.style.strokeDashoffset = CIRCUMFERENCE * (1 - pct);
      return;
    }
    const pct = targetSeconds ? remaining / targetSeconds : 0;
    ring.style.strokeDashoffset = CIRCUMFERENCE * (1 - pct);
  }

  function render() {
    const display = isStopwatch ? elapsed : remaining;
    timeEl.textContent = format(display);
    if (overlayTime) overlayTime.textContent = format(display);
    updateRing();
  }

  function tick() {
    if (isStopwatch) {
      elapsed = Math.floor((Date.now() - startedAt) / 1000);
    } else {
      remaining = Math.max(0, targetSeconds - Math.floor((Date.now() - startedAt) / 1000));
      if (remaining <= 0) {
        stop();
        onComplete();
        return;
      }
    }
    render();
  }

  function start() {
    if (running) return;
    running = true;
    startedAt = Date.now();
    if (isStopwatch) elapsed = 0;
    else remaining = targetSeconds;

    startBtn.classList.add('hidden');
    pauseBtn.classList.remove('hidden');
    finishBtn?.classList.remove('hidden');
    overlay?.classList.remove('hidden');
    document.getElementById('timer-core')?.classList.add('focus-active');

    intervalId = setInterval(tick, 200);
    tick();
  }

  function pause() {
    if (!running) return;
    clearInterval(intervalId);
    running = false;
    if (isStopwatch) {
      elapsed = Math.floor((Date.now() - startedAt) / 1000);
    } else {
      remaining = Math.max(0, targetSeconds - Math.floor((Date.now() - startedAt) / 1000));
    }
    startBtn.classList.remove('hidden');
    pauseBtn.classList.add('hidden');
    startBtn.textContent = 'Resume';
  }

  function stop() {
    clearInterval(intervalId);
    running = false;
    overlay?.classList.add('hidden');
    document.getElementById('timer-core')?.classList.remove('focus-active');
    startBtn.classList.remove('hidden');
    pauseBtn.classList.add('hidden');
    finishBtn?.classList.add('hidden');
    startBtn.textContent = 'Start';
  }

  function reset() {
    stop();
    elapsed = 0;
    remaining = targetSeconds;
    render();
  }

  async function onComplete(manual = false) {
    if (manual) {
      if (isStopwatch && running) {
        elapsed = Math.floor((Date.now() - startedAt) / 1000);
      } else if (!isStopwatch && running) {
        remaining = Math.max(0, targetSeconds - Math.floor((Date.now() - startedAt) / 1000));
      }
      stop();
    }
    const sessionElapsed = isStopwatch ? elapsed : (manual ? targetSeconds - remaining : targetSeconds);
    if (sessionElapsed < 60) return;

    try {
      const res = await fetch('/timer/complete', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          mode,
          elapsed_seconds: sessionElapsed,
          target_seconds: targetSeconds || sessionElapsed,
        }),
      });
      const data = await res.json();
      if (!res.ok) return;

      document.getElementById('complete-xp').textContent = `+${data.xp} XP`;
      document.getElementById('complete-detail').textContent =
        `${data.minutes} min focus · ${data.focus_minutes_total} total min`;
      completeModal?.classList.remove('hidden');

      if (window.IYAnimations) {
        IYAnimations.showXpPopup(data.xp, 'Focus Complete');
        if (data.leveled_up) IYAnimations.showLevelUp(data.new_level);
      }

      prependHistory(mode, data.minutes, data.xp);
    } catch (e) {
      console.error(e);
    }
    reset();
  }

  function prependHistory(m, min, xp) {
    const ul = document.getElementById('session-history');
    if (!ul) return;
    const li = document.createElement('li');
    li.innerHTML = `<span>${m.replace('_', ' ')}</span><span>${min}m · +${xp} XP</span>`;
    const muted = ul.querySelector('.muted');
    if (muted) muted.remove();
    ul.prepend(li);
  }

  modeBtns.forEach((btn) => {
    btn.addEventListener('click', () => {
      if (running) return;
      modeBtns.forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      mode = btn.dataset.mode;
      isStopwatch = mode === 'stopwatch';
      targetSeconds = parseInt(btn.dataset.seconds, 10) || 0;
      remaining = isStopwatch ? 0 : targetSeconds;
      modeLabel.textContent = btn.textContent.split('\n')[0] || mode;
      render();
    });
  });

  document.getElementById('apply-custom')?.addEventListener('click', () => {
    if (running || isStopwatch) return;
    const min = parseInt(document.getElementById('custom-minutes').value, 10) || 25;
    targetSeconds = min * 60;
    remaining = targetSeconds;
    mode = 'countdown';
    render();
  });

  startBtn?.addEventListener('click', start);
  pauseBtn?.addEventListener('click', pause);
  resetBtn?.addEventListener('click', reset);
  finishBtn?.addEventListener('click', () => onComplete(true));
  document.getElementById('complete-close')?.addEventListener('click', () => {
    completeModal?.classList.add('hidden');
  });

  render();
})();
