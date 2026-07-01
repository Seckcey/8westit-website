const searchInput = document.querySelector('[data-blog-search]');
const filterButtons = Array.from(document.querySelectorAll('[data-blog-filter]'));
const cards = Array.from(document.querySelectorAll('[data-blog-card]'));

function applyBlogFilters() {
  const query = (searchInput?.value || '').trim().toLowerCase();
  const activeFilter = filterButtons.find((button) => button.classList.contains('is-active'))?.dataset.blogFilter || 'all';

  cards.forEach((card) => {
    const matchesSearch = !query || card.dataset.search.includes(query);
    const matchesFilter = activeFilter === 'all' || card.dataset.category === activeFilter;
    card.hidden = !(matchesSearch && matchesFilter);
  });
}

filterButtons.forEach((button) => {
  button.addEventListener('click', () => {
    filterButtons.forEach((item) => item.classList.remove('is-active'));
    button.classList.add('is-active');
    applyBlogFilters();
  });
});

if (searchInput) {
  searchInput.addEventListener('input', applyBlogFilters);
}
