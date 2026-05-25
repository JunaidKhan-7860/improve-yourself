(function () {
  const zone = document.getElementById('upload-zone');
  const input = document.getElementById('proof-file');
  const preview = document.getElementById('upload-preview');
  const submitBtn = document.getElementById('submit-proof');
  const statusEl = document.getElementById('submit-status');
  const modal = document.getElementById('review-modal');

  if (!zone || !input) return;

  let selectedFile = null;

  function showPreview(file) {
    selectedFile = file;
    submitBtn.disabled = false;
    preview.classList.remove('hidden');
    preview.innerHTML = `<strong>${file.name}</strong> · ${(file.size / 1024 / 1024).toFixed(2)} MB`;
    if (file.type.startsWith('image/')) {
      const img = document.createElement('img');
      img.src = URL.createObjectURL(file);
      preview.appendChild(img);
    }
  }

  zone.addEventListener('click', () => input.click());
  zone.addEventListener('dragover', (e) => {
    e.preventDefault();
    zone.classList.add('dragover');
  });
  zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
  zone.addEventListener('drop', (e) => {
    e.preventDefault();
    zone.classList.remove('dragover');
    if (e.dataTransfer.files[0]) showPreview(e.dataTransfer.files[0]);
  });
  input.addEventListener('change', () => {
    if (input.files[0]) showPreview(input.files[0]);
  });

  submitBtn?.addEventListener('click', async () => {
    if (!selectedFile || !window.MISSION_SUBMIT_URL) return;
    submitBtn.disabled = true;
    statusEl.textContent = 'Uploading & running AI verification…';
    modal?.classList.remove('hidden');
    document.getElementById('review-verdict').textContent = 'Analyzing…';

    const fd = new FormData();
    fd.append('proof', selectedFile);

    try {
      const res = await fetch(window.MISSION_SUBMIT_URL, {
        method: 'POST',
        body: fd,
        headers: { 'X-Requested-With': 'XMLHttpRequest' },
      });
      const data = await res.json();
      if (!res.ok) {
        statusEl.textContent = data.error || 'Upload failed';
        modal?.classList.add('hidden');
        submitBtn.disabled = false;
        return;
      }

      const verdictEl = document.getElementById('review-verdict');
      const feedbackEl = document.getElementById('review-feedback');
      const scoreEl = document.getElementById('review-score');

      verdictEl.textContent =
        data.verdict === 'approved'
          ? '✓ Approved'
          : data.verdict === 'revision_requested'
            ? '↻ Revision Requested'
            : '✗ Rejected';

      feedbackEl.textContent = data.feedback;
      scoreEl.textContent = `AI confidence score: ${data.score}/100`;

      if (data.verdict === 'approved' && window.IYAnimations) {
        IYAnimations.showXpPopup(data.xp, 'Mission Verified');
        if (data.leveled_up) setTimeout(() => location.reload(), 2000);
      }

      statusEl.textContent = '';
      if (data.verdict === 'approved') {
        setTimeout(() => { window.location.href = '/missions/'; }, 2500);
      } else {
        submitBtn.disabled = false;
      }
    } catch {
      statusEl.textContent = 'Network error — try again.';
      modal?.classList.add('hidden');
      submitBtn.disabled = false;
    }
  });
})();
