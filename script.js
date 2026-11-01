const header = document.querySelector('[data-header]');
const navToggle = document.querySelector('[data-nav-toggle]');
const nav = document.querySelector('[data-nav]');
const year = document.querySelector('[data-year]');

if (year) year.textContent = new Date().getFullYear();

const setHeaderState = () => {
  if (!header) return;
  header.classList.toggle('is-scrolled', window.scrollY > 12);
};
setHeaderState();
window.addEventListener('scroll', setHeaderState, { passive: true });

if (navToggle && nav) {
  const setNavOpen = (isOpen) => {
    nav.classList.toggle('is-open', isOpen);
    navToggle.setAttribute('aria-expanded', String(isOpen));
    navToggle.setAttribute('aria-label', isOpen ? 'Close navigation' : 'Open navigation');
  };
  navToggle.addEventListener('click', () => {
    setNavOpen(!nav.classList.contains('is-open'));
  });
  nav.addEventListener('click', (event) => {
    if (event.target.closest('a')) setNavOpen(false);
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && nav.classList.contains('is-open')) {
      setNavOpen(false);
      navToggle.focus();
    }
  });
  document.addEventListener('click', (event) => {
    if (!nav.contains(event.target) && !navToggle.contains(event.target)) setNavOpen(false);
  });
  // Close the open menu when focus moves outside both the menu and its toggle (Tab past the last link, or
  // Shift+Tab back from the toggle).
  const closeOnFocusOut = (event) => {
    const next = event.relatedTarget;
    if (nav.classList.contains('is-open') && next && !nav.contains(next) && !navToggle.contains(next)) setNavOpen(false);
  };
  nav.addEventListener('focusout', closeOnFocusOut);
  navToggle.addEventListener('focusout', closeOnFocusOut);
  window.matchMedia('(min-width: 1101px)').addEventListener('change', () => setNavOpen(false));
  header?.classList.add('nav-ready');
}

const revealEls = document.querySelectorAll('.reveal');
if ('IntersectionObserver' in window) {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.16 });
  revealEls.forEach((el) => observer.observe(el));
} else {
  revealEls.forEach((el) => el.classList.add('is-visible'));
}

/* Founding Crew availability.
 *
 * The number is fetched rather than baked into the markup so it can move
 * without a site deploy. It is a real count of places genuinely left in a real
 * cohort of 36 — not a decoration. This page's entire argument is that we tell
 * you the price when the rest of the market will not, and a countdown that
 * does not match what the signup page actually accepts is the single cheapest
 * way to throw that away.
 *
 * Fails quiet: if the fetch fails the markup's own number stands, so a visitor
 * never sees a blank or a zero that would read as sold out.
 */
const foundingCounts = document.querySelectorAll('[data-founding-remaining]');
if (foundingCounts.length) {
  fetch('/assets/founding.json', { cache: 'no-store' })
    .then((response) => (response.ok ? response.json() : null))
    .then((data) => {
      if (!data || typeof data.remaining !== 'number' || data.remaining < 0) return;
      const left = data.remaining;
      foundingCounts.forEach((el) => {
        el.textContent = left === 0
          ? 'The Founding Crew is full'
          : `${left} place${left === 1 ? '' : 's'} left`;
      });
    })
    .catch(() => {
      /* Availability is not worth interrupting the page for. */
    });
}

/* MSP platform pricing: monthly/annual billing toggle */
const billingToggle = document.querySelector('[data-billing-toggle]');
if (billingToggle) {
  const buttons = billingToggle.querySelectorAll('[data-billing]');
  const applyBilling = (period) => {
    buttons.forEach((btn) => {
      const isActive = btn.dataset.billing === period;
      btn.classList.toggle('is-active', isActive);
      btn.setAttribute('aria-pressed', String(isActive));
    });
    document.querySelectorAll('.pricing-amount[data-monthly]').forEach((el) => {
      el.textContent = period === 'monthly' ? el.dataset.monthly : el.dataset.annual;
    });
    document.querySelectorAll('.pricing-billed[data-monthly]').forEach((el) => {
      el.textContent = period === 'monthly' ? el.dataset.monthly : el.dataset.annual;
    });
  };
  buttons.forEach((btn) => {
    btn.addEventListener('click', () => applyBilling(btn.dataset.billing));
  });
}
