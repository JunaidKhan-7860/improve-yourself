(function () {
  const form = document.getElementById('chat-form');
  const input = document.getElementById('chat-message');
  const log = document.getElementById('chat-log');
  const typing = document.getElementById('typing-indicator');

  if (!form || !input || !log) return;

  const prompts = {
    pacing: 'My pacing feels weak in the middle of my edit. What should I fix?',
    sync: 'How do I make my sync cuts hit harder on the beat?',
    thumbnail: 'My thumbnails lack hierarchy. Give me honest feedback.',
    color: 'My color grading looks flat. What am I missing?',
    freelance: 'How do I land my first 3 freelance editing clients?',
    burnout: 'I feel burned out and unmotivated. What should I do?',
    resolve: 'DaVinci Resolve workflow tips for faster cinematic grades?',
    'after effects': 'After Effects tips for cleaner motion graphics?',
    youtube: 'How do I improve YouTube retention on my edits?',
    montage: 'Structure advice for a gaming montage that pops?',
  };

  document.querySelectorAll('.topic-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      input.value = prompts[btn.dataset.prompt] || btn.textContent;
      input.focus();
    });
  });

  function formatTime(iso) {
    if (!iso) return '';
    const d = new Date(iso);
    return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  }

  function appendBubble(role, content, createdAt) {
    const wrap = document.createElement('div');
    wrap.className = `chat-row ${role}`;
    const div = document.createElement('div');
    div.className = `chat-bubble ${role}`;
    div.textContent = content;
    const time = document.createElement('time');
    time.textContent = formatTime(createdAt);
    wrap.appendChild(div);
    wrap.appendChild(time);
    log.insertBefore(wrap, typing);
    if (typeof gsap !== 'undefined') {
      gsap.from(div, { y: 10, opacity: 0, duration: 0.35 });
    }
    log.scrollTop = log.scrollHeight;
    return div;
  }

  async function typewriter(el, text) {
    el.textContent = '';
    const words = text.split(' ');
    for (let i = 0; i < words.length; i++) {
      el.textContent += (i ? ' ' : '') + words[i];
      log.scrollTop = log.scrollHeight;
      await new Promise((r) => setTimeout(r, 28));
    }
  }

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const message = input.value.trim();
    if (!message) return;

    appendBubble('user', message, new Date().toISOString());
    input.value = '';
    input.disabled = true;
    typing?.classList.remove('hidden');

    const useStream = true;

    try {
      if (useStream) {
        const res = await fetch('/ai/mentor/stream', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message }),
        });

        typing?.classList.add('hidden');
        const assistantEl = appendBubble('assistant', '', null);
        const bubble = assistantEl;

        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let full = '';

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          const chunk = decoder.decode(value);
          for (const line of chunk.split('\n')) {
            if (!line.startsWith('data: ')) continue;
            try {
              const data = JSON.parse(line.slice(6));
              if (data.chunk) {
                full += data.chunk;
                bubble.textContent = full;
                log.scrollTop = log.scrollHeight;
              }
              if (data.done) {
                const row = bubble.parentElement;
                const time = document.createElement('time');
                time.textContent = formatTime(data.created_at);
                row.appendChild(time);
              }
            } catch (_) { /* skip */ }
          }
        }
      } else {
        const res = await fetch('/ai/mentor/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message }),
        });
        const data = await res.json();
        typing?.classList.add('hidden');
        if (!res.ok) {
          appendBubble('assistant', data.error || 'Transmission failed.', null);
          return;
        }
        const bubble = appendBubble('assistant', '', data.assistant.created_at);
        await typewriter(bubble, data.assistant.content);
      }
    } catch {
      typing?.classList.add('hidden');
      appendBubble('assistant', 'Connection lost. Retry when systems are back online.', null);
    } finally {
      input.disabled = false;
      input.focus();
    }
  });
})();
