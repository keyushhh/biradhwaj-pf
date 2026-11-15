(() => {
  const statuses = new WeakMap();
  document.addEventListener('submit', async event => {
    const form = event.target;
    if (!(form instanceof HTMLFormElement) || !form.matches('[data-framer-form]')) return;
    event.preventDefault();
    event.stopImmediatePropagation();
    if (!form.reportValidity() || form.dataset.sending === 'true') return;
    let status = statuses.get(form);
    if (!status) {
      status = document.createElement('p');
      status.dataset.contactStatus = '';
      status.setAttribute('role', 'status');
      status.style.cssText = 'font:500 14px/1.5 sans-serif;color:#111212;padding:12px;background:#f5dda1;width:100%;box-sizing:border-box;margin:24px 0 0;flex:none';
      (form.closest('.framer-1d2cjsc') || form.parentElement).append(status);
      statuses.set(form, status);
    }
    const endpoint = window.NUDGE_CONFIG?.contactEndpoint;
    if (!endpoint) {
      status.textContent = 'Message delivery is not connected yet. Your note has not been sent.';
      return;
    }
    const email = String(new FormData(form).get('Email') || '').trim();
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      status.textContent = 'Please enter a valid email address.';
      return;
    }
    form.dataset.sending = 'true';
    status.textContent = 'Sending your note…';
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
      const data = new FormData(form);
      const response = await fetch(endpoint, {
        method: 'POST',
        signal: controller.signal,
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({
          Email: email,
          Message: data.get('Message'),
          _replyto: email,
          _subject: 'New portfolio contact message',
        }),
      });
      if (!response.ok) throw new Error('Message delivery failed');
      const result = await response.json();
      if (/activat|confirm.*email|verify.*email/i.test(result.message || '')) {
        status.textContent = 'Email delivery is awaiting inbox confirmation. Please try again after activation.';
        return;
      }
      if (result.success !== true && result.success !== 'true') throw new Error('Message delivery rejected');
      status.textContent = 'Thanks! Your note has been sent.';
      form.reset();
    } catch {
      status.textContent = 'Your note could not be sent. Please try again.';
    } finally { clearTimeout(timeout); delete form.dataset.sending; }
  }, true);
})();
