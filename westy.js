/* The examples are local illustrations. No customer data or app actions. */
(() => {
  'use strict';
  const $ = (selector) => document.querySelector(selector);
  const announce = (name, detail) => document.dispatchEvent(new CustomEvent(name, {detail}));
  const motion = $('[data-motion-toggle]');
  if (motion) {
    motion.addEventListener('click', () => {
      const paused = document.body.classList.toggle('wy-motion-off');
      motion.setAttribute('aria-pressed', String(paused));
      motion.setAttribute('aria-label', paused ? 'Play animation' : 'Pause animation');
      motion.querySelector('span').textContent = paused ? 'Play animation' : 'Pause animation';
      motion.querySelector('path').setAttribute('d', paused ? 'm8 4 12 8-12 8Z' : 'M8 5v14M16 5v14');
    });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([entry]) => $('.wy-hero').classList.toggle('wy-hero-offscreen', !entry.isIntersecting)).observe($('.wy-hero'));
    }
  }
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && $('[data-nav].is-open')) {
      $('[data-nav]').classList.remove('is-open');
      $('[data-nav-toggle]').setAttribute('aria-expanded', 'false');
      $('[data-nav-toggle]').focus();
    }
  });

  function tabs(selector, activate) {
    const controls = [...document.querySelectorAll(selector)];
    const choose = (control, focus = false) => {
      controls.forEach((item) => {
        item.setAttribute('aria-selected', String(item === control));
        item.tabIndex = item === control ? 0 : -1;
      });
      activate(control);
      if (focus) control.focus();
    };
    controls.forEach((control, index) => {
      control.addEventListener('click', () => choose(control));
      control.addEventListener('keydown', (event) => {
        let next;
        if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (index + 1) % controls.length;
        if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (index - 1 + controls.length) % controls.length;
        if (event.key === 'Home') next = 0;
        if (event.key === 'End') next = controls.length - 1;
        if (next !== undefined) { event.preventDefault(); choose(controls[next], true); }
      });
    });
    return {controls, choose};
  }
  const examples = {
    reply: {
      problem: 'A client needs an update on their support ticket.',
      label: 'Westy’s draft',
      output: 'Thanks for checking in. Your technician is reviewing the issue and will update you with the next step.',
      action: 'Review draft',
      instructions: 'Read the draft, make it yours, then decide what happens next.'
    },
    device: {
      problem: 'A workstation reports low free disk space. What should the technician check?',
      label: 'Westy’s explanation',
      output: 'Low disk space can interrupt updates and everyday work. Check which files are using space, confirm the backup, and review cleanup options with the client before deleting anything.',
      action: 'Review next steps',
      instructions: 'Review the suggested checks. In the real workflow, a technician decides which action is appropriate.',
      checks: ['Check the device details and disk usage.', 'Confirm the backup and client requirements.', 'Choose the next step with the technician.']
    },
    onboarding: {
      problem: 'A new technician wants to find their way through the suite.',
      label: 'Westy’s guide',
      output: 'Start with your assigned workspace in 8 West ID. Find the client’s documentation in Logbook, then open their support history in Safeharbor. Ask your administrator if an app or customer is missing.',
      action: 'Review the guide',
      instructions: 'Explore this example checklist. Your real access comes from the workspace and permissions assigned by your administrator.',
      checks: ['Confirm the correct workspace in 8 West ID.', 'Find the client’s documentation in Logbook.', 'Review the support history in Safeharbor.']
    }
  };
  let currentExample = 'reply';
  const demo = tabs('[data-demo]', (control) => {
    currentExample = control.dataset.demo;
    const example = examples[currentExample];
    $('#demo-panel').setAttribute('aria-labelledby', control.id);
    $('[data-demo-problem]').textContent = example.problem;
    $('[data-demo-label]').textContent = example.label;
    $('[data-demo-output]').textContent = example.output;
    $('[data-demo-review]').textContent = example.action;
    $('[data-review]').hidden = true;
    $('[data-review-status]').textContent = '';
    $('[data-review-editor]').value = '';
    $('[data-review-checks]').replaceChildren();
  });
  if (demo.controls.length) {
    $('[data-demo-next]').addEventListener('click', () => demo.choose(demo.controls[(demo.controls.findIndex(c => c.dataset.demo === currentExample) + 1) % demo.controls.length]));
    $('[data-demo-review]').addEventListener('click', () => {
      const example = examples[currentExample];
      const checks = $('[data-review-checks]');
      $('[data-review]').hidden = false;
      $('[data-review-instructions]').textContent = example.instructions;
      $('[data-review-status]').textContent = '';
      $('[data-review-editor]').hidden = !!example.checks;
      $('[data-review-label]').hidden = !!example.checks;
      checks.hidden = !example.checks;
      checks.replaceChildren();
      if (example.checks) {
        example.checks.forEach(text => {
          const label = document.createElement('label');
          const input = document.createElement('input');
          input.type = 'checkbox';
          label.append(input, document.createTextNode(text));
          checks.append(label);
        });
        checks.querySelector('input').focus({preventScroll:true});
      } else {
        $('[data-review-editor]').value = example.output;
        $('[data-review-editor]').focus({preventScroll:true});
      }
      $('[data-review]').scrollIntoView({block:'center', behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
    });
    $('[data-review-done]').addEventListener('click', () => {
      const incomplete = examples[currentExample].checks && [...$('[data-review-checks]').querySelectorAll('input')].some(input => !input.checked);
      if (incomplete) {
        $('[data-review-status]').textContent = 'Review each step above to finish this example.';
        $('[data-review-checks]').querySelector('input:not(:checked)').focus();
        return;
      }
      if (!examples[currentExample].checks && !$('[data-review-editor]').value.trim()) {
        $('[data-review-status]').textContent = 'Add a draft to review before finishing the example.';
        $('[data-review-editor]').focus();
        return;
      }
      $('[data-review-status]').textContent = 'Example complete. You reviewed the work and stayed in control. Nothing was sent or changed.';
      announce('westy:example-completed', {example:currentExample});
    });
  }
  tabs('[data-app]', (control) => {
    document.querySelectorAll('.wy-app-panel').forEach(panel => { panel.hidden = panel.id !== control.getAttribute('aria-controls'); });
  });

  document.querySelectorAll('[data-inquiry-form]').forEach(form => {
    let token = null;
    let tokenRequest = null;
    let requestId = null;
    let submitted = false;
    const status = form.querySelector('[data-form-status]');
    const submit = form.querySelector('[type="submit"]');
    const originalLabel = submit.textContent;
    submit.disabled = false;
    const fetchToken = () => {
      if (!tokenRequest) tokenRequest = fetch('/api/inquiries.php', {headers:{'Accept':'application/json'},cache:'no-store',credentials:'same-origin',signal:AbortSignal.timeout(8000)})
        .then(async response => {const data = await response.json(); if (!response.ok || !data.token) throw new Error('unavailable'); token = data.token;})
        .finally(() => {tokenRequest = null;});
      return tokenRequest;
    };
    form.addEventListener('focusin', () => {if (!token) fetchToken().catch(() => {});}, {once:true});
    form.addEventListener('submit', async event => {
      event.preventDefault();
      if (submitted || submit.disabled || !form.reportValidity()) return;
      submit.disabled = true;
      submit.textContent = 'Sending your request…';
      status.textContent = '';
      status.dataset.state = 'pending';
      try {
        if (!token) await fetchToken();
        if (!requestId) requestId = crypto.randomUUID();
        const fields = new FormData(form);
        const response = await fetch('/api/inquiries.php', {
          method:'POST', credentials:'same-origin',
          headers:{'Content-Type':'application/json','Accept':'application/json'},
          body:JSON.stringify({kind:form.dataset.inquiryKind,name:fields.get('name'),email:fields.get('email'),message:fields.get('message'),website:fields.get('website'),token,request_id:requestId}),
          signal:AbortSignal.timeout(20000)
        });
        const data = await response.json();
        if (!response.ok || !data.accepted) {
          if (response.status === 403) token = null;
          if (response.status === 409) { requestId = null; throw new Error('Please try again to send your updated request.'); }
          if (response.status === 429) throw new Error('Please wait a few minutes before trying again, or email us using the address below.');
          if (response.status === 422) throw new Error('Please check your name, email and message, then try again.');
          throw new Error('We could not accept your request right now. Your message is still here. Please try again or email us below.');
        }
        submitted = true;
        status.dataset.state = 'success';
        status.textContent = 'Your request has been received. We’ll reply by email. Thank you!';
        submit.textContent = 'Request received';
        form.querySelectorAll('input,textarea').forEach(field => {field.disabled = true;});
        announce('westy:inquiry-accepted', {kind:form.dataset.inquiryKind});
      } catch (error) {
        status.dataset.state = 'error';
        status.textContent = error.message.startsWith('Please ') || error.message.startsWith('We could ') ? error.message : 'We could not confirm your request. Your message is still here. Please try again or email us below.';
        submit.disabled = false;
        submit.textContent = originalLabel;
      }
      status.focus({preventScroll:true});
    });
  });
})();
