/* Business enrollment only; this route never starts an MSP subscription. */
(() => {
  'use strict';
  const form = document.querySelector('[data-support-enrollment]');
  if (!form) return;
  const button = form.querySelector('button[type="submit"]');
  const status = form.querySelector('[data-signup-status]');
  let pending = null;
  const endpoint = '/api/support-enrollment.php';
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!form.reportValidity() || button.disabled) return;
    const fields = Object.fromEntries(new FormData(form));
    const signature = JSON.stringify(fields);
    // Keep the same request after an ambiguous network response. No PII goes to storage or analytics.
    if (!pending || pending.signature !== signature) pending = {signature, id:crypto.randomUUID()};
    button.disabled = true;
    status.className = 'signup-status';
    status.textContent = 'Submitting your request…';
    try {
      const tokenResponse = await fetch(endpoint, {credentials:'same-origin', cache:'no-store', signal:AbortSignal.timeout(15000)});
      if (!tokenResponse.ok) throw new Error('unavailable');
      const {token} = await tokenResponse.json();
      const response = await fetch(endpoint, {method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({...fields,token,request_id:pending.id}),signal:AbortSignal.timeout(20000)});
      const result = await response.json();
      if (!response.ok || result.accepted !== true || !/^[a-f0-9]{16}$/.test(result.reference)) throw new Error(result.error || 'unavailable');
      for (const field of form.querySelectorAll('input,textarea,button')) field.disabled = true;
      status.className = 'signup-status signup-confirmation';
      status.replaceChildren();
      const heading = document.createElement('h2'); heading.textContent = 'Request received. Review comes next.';
      const body = document.createElement('p'); body.textContent = 'Our team will review your business and contact you about support and next steps. After approval and customer setup, we’ll send your customer portal invitation. No subscription or active support service was created by this request.';
      const reference = document.createElement('p'); reference.textContent = `Your reference: ${result.reference}`;
      status.append(heading,body,reference);
      status.tabIndex = -1; status.focus();
    } catch (error) {
      status.className = 'signup-status is-error';
      status.textContent = error.message === 'rate_limit' ? 'Too many attempts. Please wait a while before trying again.'
        : error.message === 'fields' ? 'Please check the business name, contact details, message and confirmation.'
        : 'We couldn’t confirm your request. Your details are still here. Try again with the same details; we’ll recognize a request already received. You can also contact info@8westit.com.';
      button.disabled = false;
    }
  });
})();
