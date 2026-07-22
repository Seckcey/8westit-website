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
  navToggle.addEventListener('click', () => {
    const isOpen = nav.classList.toggle('is-open');
    navToggle.setAttribute('aria-expanded', String(isOpen));
  });
  nav.addEventListener('click', (event) => {
    if (event.target.tagName === 'A') {
      nav.classList.remove('is-open');
      navToggle.setAttribute('aria-expanded', 'false');
    }
  });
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
