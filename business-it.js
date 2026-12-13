(() => {
  'use strict';

  // TODO: Google Ads > Goals > Conversions. Use separate website actions for
  // an accepted request and a phone click. The latter doesn't prove a call.
  const adsId = 'AW-XXXXXXXXXX';
  const formLabel = 'TODO_FORM_LABEL';
  const callLabel = 'TODO_CALL_LABEL';
  const receiptKey = '8westit.audit-received';
  const form = document.querySelector('#audit');
  const confirmation = document.querySelector('[data-audit-received]');

  if (form) {
    const params = new URLSearchParams(location.search);
    const attribution = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'gclid'];
    for (const key of attribution) {
      // Keep campaign values single-line, bounded and inside the inquiry only.
      const value = (params.get(key) || '').replace(/[\u0000-\u001f\u007f-\u009f\u2028\u2029]/g, ' ').trim();
      form.elements.namedItem(key).value = Array.from(value).slice(0, 250).join('');
    }

    // westy.js owns validation, token, retries and the existing consultation POST.
    // Its JSON contract delivers the message to info@8westit.com.
    form.addEventListener('formdata', ({formData}) => {
      const lines = [
        'Free 15-minute business IT & AI audit',
        'Phone: ' + formData.get('phone'),
        'Primary goal: ' + formData.get('goal')
      ];
      for (const key of attribution) {
        if (formData.get(key)) lines.push(key + ': ' + formData.get(key));
      }
      formData.set('message', lines.join('\n'));
    });

    document.addEventListener('westy:inquiry-accepted', ({detail}) => {
      if (detail.kind !== 'consultation') return;
      form.elements.namedItem('goal').disabled = true;
      try {
        sessionStorage.setItem(receiptKey, String(Date.now()));
      } catch (_) {
        // Storage restrictions must never block confirmation.
      }
      location.replace('/thank-you.html');
    });
  }

  // Consume a short-lived same-tab receipt once. Reloads and direct visits
  // can't generate a form conversion. No contact details go in storage or URLs.
  let received = false;
  if (confirmation) {
    try {
      const age = Date.now() - Number(sessionStorage.getItem(receiptKey));
      sessionStorage.removeItem(receiptKey);
      received = age >= 0 && age < 120000;
    } catch (_) {
      // No receipt, no conversion.
    }
  }

  // analytics.js signals only after consent on a production host. Reuse its
  // tag and privacy settings. Never forward form fields or the raw URL.
  document.addEventListener('8west:analytics-ready', ({detail}) => {
    if (!/^AW-\d+$/.test(adsId)) return;
    window.gtag('config', adsId, {
      send_page_view: false,
      allow_ad_personalization_signals: false,
      page_location: detail.location,
      page_referrer: detail.referrer
    });
    const convert = label => {
      if (!label || label.startsWith('TODO_')) return;
      window.gtag('event', 'conversion', {send_to: adsId + '/' + label});
    };
    if (received) convert(formLabel);
    document.querySelectorAll('a[href^="tel:"]').forEach(link => {
      link.addEventListener('click', () => convert(callLabel));
    });
  }, {once: true});
})();
