/* Interactive illustrations only. No network, storage, telemetry, or production actions. */
(() => {
  'use strict';
  const data = window.EightWestDemoData;
  const $ = (selector, root = document) => root.querySelector(selector);
  const all = (selector, root = document) => [...root.querySelectorAll(selector)];
  const text = (selector, value, root) => { const node = $(selector, root); if (node) node.textContent = value; };

  function tabGroup(root, selector, activate) {
    const buttons = all(selector, root);
    const choose = (button, focus = false) => {
      buttons.forEach(item => {
        item.setAttribute('aria-selected', String(item === button));
        item.tabIndex = item === button ? 0 : -1;
      });
      activate(button);
      if (focus) button.focus();
    };
    buttons.forEach((button, index) => {
      button.addEventListener('click', () => choose(button));
      button.addEventListener('keydown', event => {
        let next = null;
        if (['ArrowRight', 'ArrowDown'].includes(event.key)) next = (index + 1) % buttons.length;
        if (['ArrowLeft', 'ArrowUp'].includes(event.key)) next = (index + buttons.length - 1) % buttons.length;
        if (event.key === 'Home') next = 0;
        if (event.key === 'End') next = buttons.length - 1;
        if (next !== null) { event.preventDefault(); choose(buttons[next], true); }
      });
    });
    if (buttons.length) choose(buttons.find(b => b.getAttribute('aria-selected') === 'true') || buttons[0]);
  }

  const fit = $('[data-service-fit]');
  if (fit) {
    tabGroup(fit, '[data-fit]', button => {
      all('[data-fit-panel]', fit).forEach(panel => { panel.hidden = panel.id !== button.getAttribute('aria-controls'); });
      text('[data-fit-selection]', button.textContent.trim(), fit);
    });
    fit.classList.add('is-ready');
  }

  const suite = $('[data-suite]');
  if (suite) {
    tabGroup(suite, '[data-suite-tab]', button => {
      all('[data-suite-panel]', suite).forEach(panel => { panel.hidden = panel.id !== button.getAttribute('aria-controls'); });
    });
    suite.classList.add('is-ready');
  }

  const calculator = $('[data-calculator]');
  if (calculator) {
    const inputs = all('input', calculator);
    const update = () => {
      const values = inputs.map(input => Number(input.value));
      const valid = inputs.every((input, index) => input.value.trim() !== '' && input.checkValidity() && Number.isFinite(values[index]));
      text('[data-time-result]', valid ? new Intl.NumberFormat('en-US', {maximumFractionDigits: 1}).format(values[0] * values[1] * values[2] / 100) + ' hours / week' : 'Check your inputs', calculator);
      text('[data-time-formula]', valid ? `${values[0]} × ${values[1]} × ${values[2]}%` : 'Use 0–500 people, 0–40 hours, and 0–100%.', calculator);
      inputs.forEach(input => input.setAttribute('aria-invalid', String(!input.value.trim() || !input.checkValidity())));
    };
    inputs.forEach(input => input.addEventListener('input', update));
    $('[data-calculator-reset]', calculator).addEventListener('click', () => { inputs.forEach(input => { input.value = input.defaultValue; }); update(); });
    update();
    calculator.classList.add('is-ready');
  }

  const demo = $('[data-workflow]');
  if (!demo || !data) return;
  let scenario = 'device';
  let stage = 0;
  let handoff = false;
  let handoffReason = '';
  let outcome = '';
  const titles = ['Detect', 'Investigate', 'Review action', 'Verify', 'Record outcome'];
  const next = $('[data-workflow-next]', demo);
  const back = $('[data-workflow-back]', demo);
  const review = $('[data-example-approval]', demo);
  const draft = $('[data-example-draft]', demo);
  const allowed = $('[data-example-window]', demo);
  const billing = $('[data-example-billing]', demo);
  const panel = $('[data-workflow-panel]', demo);

  function reset(key = scenario) {
    scenario = key; stage = 0; handoff = false; handoffReason = ''; outcome = '';
    review.checked = false;
    allowed.value = 'allowed'; billing.value = 'covered';
    draft.value = 'Thanks for letting us know. Your technician is reviewing the available information and will confirm the next step with you.';
    render();
  }

  function evidence(items) {
    const list = $('[data-workflow-evidence]', demo);
    list.replaceChildren(...items.map(item => {
      const row = document.createElement('div');
      const label = document.createElement('dt');label.textContent = item.label;
      const value = document.createElement('dd');value.textContent = item.value;
      row.append(label, value);return row;
    }));
  }

  function billingStep(step) {
    if (scenario !== 'billing' || stage < 2) return {description: step.text, status: step.status, evidence: step.evidence};
    if (billing.value === 'additional') {
      if (stage === 2) return {
        description: 'Additional work stays pending until an owner or admin approves the recorded time and scope. Nothing moves to billing from this review step.',
        status: 'Approval needed',
        evidence: [
          {label:'Recorded time',value:'Pending approval'},
          {label:'Scope and charge',value:'Human review required'},
          {label:'Invoice draft',value:'Not prepared yet'}
        ]
      };
      if (stage === 3) return {
        description: 'Coastmark rechecks the current customer, agreement, approved time, permissions, and exact financial mapping. A mismatch stays held for review.',
        status: 'Financial review',
        evidence: [
          {label:'Time approval',value:'Required'},
          {label:'Agreement and rate',value:'Current match required'},
          {label:'Mismatch',value:'Held for review'}
        ]
      };
      return {
        description: 'Additional work can produce a reviewable draft only after its time, scope, and charge are approved. A person reviews that draft before any invoice is posted or sent. This example creates no invoice or payment.',
        status: 'Draft review only',
        evidence: [
          {label:'Recorded time',value:'Approved before drafting'},
          {label:'Result',value:'Reviewable draft only'},
          {label:'Post or send',value:'Not performed'}
        ]
      };
    }
    if (stage === 2) return {
      description: 'Covered routine work can be recorded only after the current service policy and agreement are confirmed. No technician time or charge is invented.',
      status: 'Coverage checked',
      evidence: [
        {label:'Classification',value:'Included service'},
        {label:'Additional labor',value:'None recorded'},
        {label:'Invoice',value:'Not created'}
      ]
    };
    if (stage === 3) return {
      description: 'Coastmark rechecks the current customer, covering agreement, source evidence, permissions, and exact policy before accepting the completion.',
      status: 'Coverage verification',
      evidence: [
        {label:'Agreement',value:'Current match required'},
        {label:'Evidence',value:'Immutable source receipt'},
        {label:'Additional charge',value:'$0'}
      ]
    };
    return {
      description: 'The covered path stores a service completion with zero additional charge and no invoice. This example does not post or send anything.',
      status: 'Covered service recorded',
      evidence: [
        {label:'Outcome',value:'Service completion receipt'},
        {label:'Additional charge',value:'$0'},
        {label:'Invoice',value:'Not created'}
      ]
    };
  }

  function render(announce = false) {
    const current = data.scenarios[scenario];
    const step = current.steps[stage];
    text('[data-workflow-intro]', current.intro, demo);
    panel.setAttribute('aria-labelledby', 'workflow-tab-' + scenario);
    all('[data-workflow-stage]', demo).forEach((item, index) => {
      item.classList.toggle('is-complete', index < stage && !handoff);
      item.classList.toggle('is-current', index === stage);
      if (index === stage) item.setAttribute('aria-current', 'step'); else item.removeAttribute('aria-current');
    });
    text('[data-workflow-title]', handoff ? 'A person takes it from here.' : step.title, demo);
    const billingState = billingStep(step);
    const description = handoff ? handoffReason : billingState.description;
    text('[data-workflow-text]', description, demo);
    text('[data-workflow-app]', handoff ? 'Safeharbor · human ownership' : step.app, demo);
    text('[data-workflow-status]', handoff ? 'Human review required' : billingState.status, demo);
    evidence(handoff ? [{label:'Ownership',value:'Assigned to a technician in this example'},{label:'Preserved context',value:'Alert, checks, and review state'},{label:'Automatic action',value:'Stopped'}] : billingState.evidence);
    const reviewing = !handoff && stage === 2;
    $('[data-review-controls]', demo).hidden = !reviewing;
    $('[data-draft-controls]', demo).hidden = !reviewing || scenario !== 'support';
    $('[data-window-controls]', demo).hidden = !reviewing || scenario !== 'repair';
    $('[data-billing-controls]', demo).hidden = !reviewing || scenario !== 'billing';
    $('[data-recovery-controls]', demo).hidden = handoff || stage !== 3 || !['device','repair'].includes(scenario);
    next.hidden = handoff || stage === 4 || (stage === 3 && ['device','repair'].includes(scenario));
    next.disabled = stage === 2 && (!review.checked || (scenario === 'support' && !draft.value.trim()));
    next.textContent = stage === 2 ? 'Continue reviewed example' : 'Continue the example';
    back.hidden = handoff || stage === 0;
    $('[data-workflow-handoff]', demo).hidden = handoff || stage === 4;
    text('[data-workflow-position]', handoff ? 'Example paused for a person' : `Step ${stage + 1} of 5 · ${titles[stage]}`, demo);
    const result = handoff ? 'The example stopped safely. No real system was changed.' : stage === 4 ? 'Example complete. No real device, ticket, invoice, or message was changed.' : '';
    text('[data-workflow-result]', result, demo);
    if (announce) text('[data-workflow-announcement]', handoff ? 'Human handoff. ' + handoffReason : `Step ${stage + 1}: ${step.title}`, demo);
  }

  function takeOver(reason) {
    handoff = true;handoffReason = reason;render(true);
    $('[data-workflow-heading]', demo).focus({preventScroll:true});
  }
  tabGroup(demo, '[data-workflow-scenario]', button => reset(button.dataset.workflowScenario));
  next.addEventListener('click', () => {
    if (handoff || stage >= 4 || next.disabled) return;
    if (stage === 2 && scenario === 'repair' && allowed.value !== 'allowed') {
      takeOver(allowed.value === 'revoked' ? 'Approval was withdrawn in this sample. The action is not queued. A technician must review the new authority before work can proceed.' : 'The sample is outside its allowed restart window. The action is held, and a person decides when to resume. No restart runs.');
      return;
    }
    stage++;render(true);
  });
  back.addEventListener('click', () => { if (stage > 0 && !handoff) { stage--;render(true); } });
  review.addEventListener('change', () => render());
  const invalidateReview = () => { review.checked = false; render(); };
  draft.addEventListener('input', invalidateReview);
  billing.addEventListener('change', invalidateReview);
  allowed.addEventListener('change', invalidateReview);
  all('[data-example-recovery]', demo).forEach(button => button.addEventListener('click', () => {
    if (stage !== 3 || handoff) return;
    outcome = button.dataset.exampleRecovery;
    if (outcome === 'failed') { takeOver('Fresh sample observations still show a problem. The example does not claim recovery or close the case. A technician receives the evidence and decides what happens next.');return; }
    stage = 4;render(true);
  }));
  $('[data-workflow-handoff]', demo).addEventListener('click', () => takeOver('You chose a human handoff. The sample context stays together so the technician can continue without starting the investigation again.'));
  $('[data-workflow-reset]', demo).addEventListener('click', () => {reset();text('[data-workflow-announcement]','Example restarted.',demo);});
  demo.classList.add('is-ready');
  reset();
})();
