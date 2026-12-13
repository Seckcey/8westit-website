// Run the campaign script offline with the same signals as westy.js and analytics.js.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '..', 'business-it.js'), 'utf8');
const configured = source.replace(/const adsId = '.*?'/, "const adsId = 'AW-123456'")
  .replace(/const formLabel = '.*?'/, "const formLabel = 'lead'")
  .replace(/const callLabel = '.*?'/, "const callLabel = 'call'");

function visit({thanks = false, store = new Map(), code = configured} = {}) {
  const fields = {};
  const form = new EventTarget();
  form.elements = {namedItem: key => fields[key] ||= {}};
  const phone = new EventTarget();
  const document = new EventTarget();
  document.querySelector = selector => selector === '#audit' ? !thanks && form : thanks;
  document.querySelectorAll = () => [phone];
  const tags = [];
  const location = {
    search: '?utm_source=google&utm_medium=cpc&utm_campaign=local&utm_term=it+support%0Ateam&gclid=sample&extra=omit',
    replace(url) { this.destination = url; }
  };
  const sessionStorage = {
    getItem: key => store.get(key) ?? null,
    setItem: (key, value) => store.set(key, value),
    removeItem: key => store.delete(key)
  };
  vm.runInNewContext(code, {document, location, window: {gtag: (...args) => tags.push(args)}, sessionStorage, URLSearchParams});
  const signal = (name, detail) => document.dispatchEvent(Object.assign(new Event(name), {detail}));
  return {
    fields, form, tags, location,
    accept: () => signal('westy:inquiry-accepted', {kind: 'consultation'}),
    allow: () => signal('8west:analytics-ready', {location: 'https://8westit.com/business-it', referrer: ''}),
    click: () => phone.dispatchEvent(new Event('click')),
    conversions: () => tags.filter(t => t[1] === 'conversion').map(t => t[2].send_to)
  };
}

test('consultation message carries only the five campaign fields, phone and goal', () => {
  const page = visit();
  const formData = new Map(Object.entries(page.fields).map(([key, field]) => [key, field.value]));
  formData.set('phone', '202-555-0100');
  formData.set('goal', 'Managed IT Support');
  page.form.dispatchEvent(Object.assign(new Event('formdata'), {formData}));
  assert.deepEqual(formData.get('message').split('\n').slice(1), [
    'Phone: 202-555-0100', 'Primary goal: Managed IT Support', 'utm_source: google',
    'utm_medium: cpc', 'utm_campaign: local', 'utm_term: it support team', 'gclid: sample'
  ]);
  assert.equal(page.location.destination, undefined);
  page.accept();
  assert.equal(page.location.destination, '/thank-you.html');
});

test('only a fresh acceptance counts and only after the production analytics signal', () => {
  const store = new Map();
  const page = visit({store});
  page.click();
  assert.equal(page.tags.length, 0);
  page.allow();
  page.click();
  page.accept();
  assert.deepEqual(page.conversions(), ['AW-123456/call']);
  const thanks = visit({thanks: true, store});
  assert.equal(thanks.tags.length, 0);
  thanks.allow();
  assert.deepEqual(thanks.conversions(), ['AW-123456/lead']);
  const reload = visit({thanks: true, store});
  reload.allow();
  assert.deepEqual(reload.conversions(), []);
  assert.doesNotMatch(JSON.stringify(page.tags), /sample|utm_|gclid|support/);
});

test('placeholder configuration never emits Google Ads tags', () => {
  const page = visit({code: configured.replace('AW-123456', 'AW-XXXXXXXXXX')});
  page.allow();
  page.click();
  assert.equal(page.tags.length, 0);
});
