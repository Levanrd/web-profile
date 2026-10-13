(() => {
  'use strict';
  const isMockup = document.body.dataset.mockup === 'true';
  const themeToggle = document.getElementById('theme-toggle');
  function syncThemeControls() {
    const current = document.documentElement.dataset.theme;
    const target = current === 'light' ? 'dark' : 'light';
    themeToggle?.setAttribute('aria-label', `Switch to ${target} theme`);
    themeToggle?.setAttribute('title', `Switch to ${target} theme`);
    themeToggle?.setAttribute('aria-pressed', String(current === 'light'));
    const themeColor = document.querySelector('meta[name="theme-color"]');
    if (themeColor) themeColor.content = current === 'light' ? '#f1f3f5' : current === 'dark' ? '#14171d' : '#1749d1';
  }
  syncThemeControls();
  themeToggle?.addEventListener('click', () => {
    const next = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light';
    document.documentElement.dataset.theme = next;
    syncThemeControls();
    if (!isMockup) {
      try { localStorage.setItem('portfolio-theme', next); } catch (_) { /* Storage is optional. */ }
    }
  });

  // Preserve incoming URLs from the original hash-navigation portfolio.
  const legacy = ['home', 'building', 'projects', 'templates', 'resume'];
  const hash = window.location.hash.slice(1);
  if (!isMockup && ['/', '/index.html'].includes(location.pathname) && legacy.includes(hash)) {
    location.replace(hash === 'home' ? '/' : ['building', 'templates'].includes(hash) ? '/projects/' : `/${hash}/`);
    return;
  }

  const filterButtons = document.querySelectorAll('[data-filter]');
  const cards = document.querySelectorAll('.work-grid .work-card');
  filterButtons.forEach(button => button.addEventListener('click', () => {
    filterButtons.forEach(other => other.setAttribute('aria-pressed', String(other === button)));
    let count = 0;
    cards.forEach(card => {
      card.hidden = button.dataset.filter !== 'All' && card.dataset.category !== button.dataset.filter;
      if (!card.hidden) count += 1;
    });
    const countLabel = document.querySelector('.filter-count');
    if (countLabel) countLabel.textContent = `${count} ${document.body.dataset.page}`;
    const empty = document.querySelector('.filter-empty');
    if (empty) empty.hidden = count > 0;
  }));

  const data = JSON.parse(document.getElementById('gallery-data')?.textContent || '{}');
  const modal = document.getElementById('imageModal');
  const image = document.getElementById('modalImage');
  let activeRecord;
  let activeIndex = 0;
  function showImage(index) {
    if (!activeRecord) return;
    const images = activeRecord.images;
    activeIndex = (index + images.length) % images.length;
    image.src = '/' + images[activeIndex].src;
    image.alt = images[activeIndex].alt;
    document.getElementById('modalTitle').textContent = activeRecord.name;
    document.getElementById('modalStatus').textContent = `${activeIndex + 1} of ${images.length}`;
    document.getElementById('modalPrev').disabled = images.length < 2;
    document.getElementById('modalNext').disabled = images.length < 2;
  }
  document.querySelectorAll('[data-preview]').forEach(button => button.addEventListener('click', () => {
    activeRecord = data[button.dataset.preview];
    if (!activeRecord) return;
    showImage(0);
    modal.showModal();
  }));
  document.getElementById('modalPrev')?.addEventListener('click', () => showImage(activeIndex - 1));
  document.getElementById('modalNext')?.addEventListener('click', () => showImage(activeIndex + 1));
  document.querySelector('[data-close-dialog]')?.addEventListener('click', () => modal.close());
  modal?.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') { event.preventDefault(); showImage(activeIndex - 1); }
    if (event.key === 'ArrowRight') { event.preventDefault(); showImage(activeIndex + 1); }
  });

  const chat = document.getElementById('templateChat');
  const message = document.getElementById('templateChatMessage');
  const whatsapp = document.getElementById('templateWhatsAppLink');
  function updateWhatsApp() {
    whatsapp.href = 'https://wa.me/639660476105?text=' + encodeURIComponent(message.value.trim());
  }
  document.querySelectorAll('[data-buy-template]').forEach(button => button.addEventListener('click', () => {
    const title = button.dataset.buyTemplate;
    document.getElementById('templateChatSelection').textContent = title;
    message.value = `Hi Lester, I am interested in buying the ${title} Template.`;
    updateWhatsApp();
    chat.showModal();
    message.focus();
  }));
  message?.addEventListener('input', updateWhatsApp);
  document.querySelector('[data-close-chat]')?.addEventListener('click', () => chat.close());
  [modal, chat].forEach(dialog => dialog?.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
  }));
  document.querySelector('[data-print-resume]')?.addEventListener('click', () => window.print());

  if (!isMockup && typeof window.gtag === 'function') {
    window.gtag('event', 'page_view', { page_title: document.title, page_path: location.pathname, page_location: 'https://www.levanrd.com' + location.pathname });
  }
})();
