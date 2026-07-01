const postList = document.querySelector('[data-post-list]');
const postForm = document.querySelector('[data-post-form]');
const preview = document.querySelector('[data-preview]');
const previewTitle = document.querySelector('[data-preview-title]');
const editorTitle = document.querySelector('[data-editor-title]');
const saveState = document.querySelector('[data-save-state]');

const fields = {
  title: document.querySelector('[data-field="title"]'),
  slug: document.querySelector('[data-field="slug"]'),
  status: document.querySelector('[data-field="status"]'),
  publishedAt: document.querySelector('[data-field="publishedAt"]'),
  author: document.querySelector('[data-field="author"]'),
  category: document.querySelector('[data-field="category"]'),
  tags: document.querySelector('[data-field="tags"]'),
  excerpt: document.querySelector('[data-field="excerpt"]'),
  metaTitle: document.querySelector('[data-field="metaTitle"]'),
  metaDescription: document.querySelector('[data-field="metaDescription"]'),
  coverImage: document.querySelector('[data-field="coverImage"]'),
  content: document.querySelector('[data-field="content"]')
};

const stats = {
  total: document.querySelector('[data-total-posts]'),
  published: document.querySelector('[data-published-posts]'),
  scheduled: document.querySelector('[data-scheduled-posts]'),
  draft: document.querySelector('[data-draft-posts]')
};

let posts = [];
let currentOriginalSlug = '';
let slugEditedManually = false;

const starterContent = `# Small Business IT Cleanup Checklist

Use this starter draft as a writing template, then replace it with your own article.

## Start with accounts

- Confirm every user account has a clear owner.
- Remove stale accounts that no longer belong to active staff.
- Turn on multi-factor authentication for email and administrative access.

## Review devices and backups

- Confirm workstations are patched.
- Document key network equipment.
- Test whether important business data can actually be restored.

## Document the support path

Write down who handles email, internet, Wi-Fi, backups, security alerts, and vendor support. The goal is simple: reduce guesswork before something breaks.`;

function createBlankPost() {
  return {
    title: '',
    slug: '',
    status: 'draft',
    publishedAt: '',
    author: '8 West IT, LLC',
    category: 'Small Business IT',
    tags: [],
    excerpt: '',
    metaTitle: '',
    metaDescription: '',
    coverImage: '',
    content: starterContent
  };
}

function showState(message, type = '') {
  saveState.textContent = message;
  saveState.classList.toggle('is-error', type === 'error');
  saveState.classList.toggle('is-success', type === 'success');
}

function escapeHtml(value) {
  return String(value ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function slugify(value) {
  return String(value ?? '')
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 90);
}

function toLocalDateInput(isoDate) {
  if (!isoDate) return '';
  const date = new Date(isoDate);
  if (Number.isNaN(date.getTime())) return '';
  const localDate = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return localDate.toISOString().slice(0, 16);
}

function fromLocalDateInput(value) {
  if (!value) return '';
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? '' : date.toISOString();
}

function formatDate(isoDate) {
  if (!isoDate) return 'No date';
  const date = new Date(isoDate);
  if (Number.isNaN(date.getTime())) return 'No date';
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric'
  }).format(date);
}

function isPublicNow(post) {
  if (!['published', 'scheduled'].includes(post.status)) return false;
  if (!post.publishedAt) return post.status === 'published';
  return new Date(post.publishedAt).getTime() <= Date.now();
}

function updateStats() {
  stats.total.textContent = posts.length;
  stats.published.textContent = posts.filter(isPublicNow).length;
  stats.scheduled.textContent = posts.filter((post) => post.status === 'scheduled' && !isPublicNow(post)).length;
  stats.draft.textContent = posts.filter((post) => post.status === 'draft').length;
}

function renderPostList() {
  if (!posts.length) {
    postList.innerHTML = '<p class="empty-rail">No posts saved yet.</p>';
    return;
  }

  postList.innerHTML = posts.map((post) => {
    const activeClass = post.slug === currentOriginalSlug ? ' is-active' : '';
    return `<button class="post-item${activeClass}" type="button" data-load-post="${escapeHtml(post.slug)}">
      <strong>${escapeHtml(post.title)}</strong>
      <span class="post-item-meta">
        <span class="status-pill status-${escapeHtml(post.status)}">${escapeHtml(post.status)}</span>
        <span>${escapeHtml(formatDate(post.publishedAt || post.updatedAt || post.createdAt))}</span>
      </span>
    </button>`;
  }).join('');
}

function setFormPost(post) {
  currentOriginalSlug = post.slug || '';
  slugEditedManually = Boolean(post.slug);

  fields.title.value = post.title || '';
  fields.slug.value = post.slug || '';
  fields.status.value = post.status || 'draft';
  fields.publishedAt.value = toLocalDateInput(post.publishedAt);
  fields.author.value = post.author || '8 West IT, LLC';
  fields.category.value = post.category || 'Small Business IT';
  fields.tags.value = Array.isArray(post.tags) ? post.tags.join(', ') : '';
  fields.excerpt.value = post.excerpt || '';
  fields.metaTitle.value = post.metaTitle || '';
  fields.metaDescription.value = post.metaDescription || '';
  fields.coverImage.value = post.coverImage || '';
  fields.content.value = post.content || '';

  editorTitle.textContent = post.title || 'New Post';
  showState('Ready');
  renderPreview();
  renderPostList();
}

function collectPost(statusOverride = '') {
  const status = statusOverride || fields.status.value;
  const publishedAt = fromLocalDateInput(fields.publishedAt.value);

  if (status === 'scheduled' && !publishedAt) {
    throw new Error('Scheduled posts need a publish date.');
  }

  return {
    title: fields.title.value.trim(),
    slug: slugify(fields.slug.value || fields.title.value),
    status,
    publishedAt,
    author: fields.author.value.trim(),
    category: fields.category.value.trim(),
    tags: fields.tags.value.split(',').map((tag) => tag.trim()).filter(Boolean),
    excerpt: fields.excerpt.value.trim(),
    metaTitle: fields.metaTitle.value.trim(),
    metaDescription: fields.metaDescription.value.trim(),
    coverImage: fields.coverImage.value.trim(),
    content: fields.content.value.trim()
  };
}

async function loadPosts(selectSlug = '') {
  const response = await fetch('/api/posts');
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error || 'Unable to load posts.');
  }

  posts = payload.posts || [];
  updateStats();

  const selected = posts.find((post) => post.slug === selectSlug)
    || posts.find((post) => post.slug === currentOriginalSlug)
    || posts[0]
    || createBlankPost();

  setFormPost(selected);
}

async function savePost(statusOverride = '', options = {}) {
  try {
    const post = collectPost(statusOverride);

    if (options.publishNow) {
      post.status = 'published';
      post.publishedAt = new Date().toISOString();
    }

    const response = await fetch('/api/posts', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        originalSlug: currentOriginalSlug,
        post
      })
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error || 'Unable to save post.');
    }

    currentOriginalSlug = payload.post.slug;
    showState('Saved', 'success');
    await loadPosts(payload.post.slug);
  } catch (error) {
    showState(error.message, 'error');
  }
}

function sanitizeHref(value) {
  const href = String(value ?? '').trim();
  if (/^(https?:|mailto:|\/|#)/i.test(href)) return href;
  return '';
}

function renderInlineMarkdown(value) {
  let output = escapeHtml(value);
  output = output.replace(/`([^`]+)`/g, '<code>$1</code>');
  output = output.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  output = output.replace(/\*([^*]+)\*/g, '<em>$1</em>');
  output = output.replace(/\[([^\]]+)\]\(([^)]+)\)/g, (match, label, href) => {
    const safeHref = sanitizeHref(href);
    return safeHref ? `<a href="${escapeHtml(safeHref)}">${label}</a>` : label;
  });
  return output;
}

function markdownToHtml(markdown) {
  const lines = String(markdown ?? '').replace(/\r\n/g, '\n').split('\n');
  const html = [];
  let paragraph = [];
  let inList = false;
  let inCode = false;
  let codeLines = [];

  function flushParagraph() {
    if (!paragraph.length) return;
    html.push(`<p>${renderInlineMarkdown(paragraph.join(' '))}</p>`);
    paragraph = [];
  }

  function closeList() {
    if (!inList) return;
    html.push('</ul>');
    inList = false;
  }

  function closeCode() {
    if (!inCode) return;
    html.push(`<pre><code>${escapeHtml(codeLines.join('\n'))}</code></pre>`);
    inCode = false;
    codeLines = [];
  }

  lines.forEach((rawLine) => {
    const trimmed = rawLine.trim();

    if (trimmed.startsWith('```')) {
      if (inCode) {
        closeCode();
      } else {
        flushParagraph();
        closeList();
        inCode = true;
      }
      return;
    }

    if (inCode) {
      codeLines.push(rawLine);
      return;
    }

    if (!trimmed) {
      flushParagraph();
      closeList();
      return;
    }

    const heading = trimmed.match(/^(#{1,3})\s+(.+)$/);
    if (heading) {
      flushParagraph();
      closeList();
      const level = heading[1].length + 1;
      html.push(`<h${level}>${renderInlineMarkdown(heading[2])}</h${level}>`);
      return;
    }

    const listItem = trimmed.match(/^[-*]\s+(.+)$/);
    if (listItem) {
      flushParagraph();
      if (!inList) {
        html.push('<ul>');
        inList = true;
      }
      html.push(`<li>${renderInlineMarkdown(listItem[1])}</li>`);
      return;
    }

    const quote = trimmed.match(/^>\s?(.+)$/);
    if (quote) {
      flushParagraph();
      closeList();
      html.push(`<blockquote>${renderInlineMarkdown(quote[1])}</blockquote>`);
      return;
    }

    paragraph.push(trimmed);
  });

  closeCode();
  flushParagraph();
  closeList();

  return html.join('');
}

function renderPreview() {
  const title = fields.title.value.trim() || 'Untitled Post';
  const excerpt = fields.excerpt.value.trim();
  const date = fromLocalDateInput(fields.publishedAt.value);

  previewTitle.textContent = title;
  preview.innerHTML = `
    <p class="eyebrow">${escapeHtml(fields.category.value || 'Small Business IT')}</p>
    <h1>${escapeHtml(title)}</h1>
    <div class="blog-meta">
      <span>${escapeHtml(formatDate(date))}</span>
      <span>${escapeHtml(fields.author.value || '8 West IT, LLC')}</span>
    </div>
    ${excerpt ? `<p>${escapeHtml(excerpt)}</p>` : ''}
    ${markdownToHtml(fields.content.value)}
  `;
}

async function generateStaticSite() {
  showState('Generating static files...');
  try {
    const response = await fetch('/api/generate', { method: 'POST' });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.error || 'Unable to generate static site.');
    }

    showState(`Generated ${payload.files.length} files, ${payload.publicPosts} public posts`, 'success');
    await loadPosts(currentOriginalSlug);
  } catch (error) {
    showState(error.message, 'error');
  }
}

postList.addEventListener('click', (event) => {
  const button = event.target.closest('[data-load-post]');
  if (!button) return;
  const post = posts.find((item) => item.slug === button.dataset.loadPost);
  if (post) setFormPost(post);
});

document.querySelector('[data-new-post]').addEventListener('click', () => {
  setFormPost(createBlankPost());
});

document.querySelector('[data-preview-button]').addEventListener('click', renderPreview);
document.querySelector('[data-generate-button]').addEventListener('click', generateStaticSite);
document.querySelector('[data-save-draft]').addEventListener('click', () => savePost('draft'));
document.querySelector('[data-schedule]').addEventListener('click', () => savePost('scheduled'));
document.querySelector('[data-publish-now]').addEventListener('click', () => savePost('published', { publishNow: true }));

postForm.addEventListener('submit', (event) => {
  event.preventDefault();
  savePost();
});

fields.title.addEventListener('input', () => {
  if (!slugEditedManually) {
    fields.slug.value = slugify(fields.title.value);
  }
  if (!fields.metaTitle.value.trim()) {
    fields.metaTitle.value = fields.title.value.trim().slice(0, 70);
  }
  renderPreview();
});

fields.slug.addEventListener('input', () => {
  slugEditedManually = true;
  fields.slug.value = slugify(fields.slug.value);
});

Object.values(fields).forEach((field) => {
  field.addEventListener('input', () => {
    showState('Unsaved changes');
    renderPreview();
  });
});

loadPosts().catch((error) => {
  showState(error.message, 'error');
});
