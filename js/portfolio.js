(() => {
  'use strict';
  const $ = (selector, root = document) => root.querySelector(selector);
  const all = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const motion = () => window.gsap && !reduced.matches;
  const reveal = element => {
    if (motion()) gsap.fromTo(element, { y: 10, opacity: 0 }, {
      y: 0, opacity: 1, duration: .34, ease: 'power2.out', clearProps: 'transform,opacity', overwrite: true
    });
  };

  function navigation() {
    const theme = $('.theme');
    const update = () => {
      const dark = root.dataset.theme === 'dark';
      theme.setAttribute('aria-pressed', String(dark));
      theme.title = 'Switch to ' + (dark ? 'light' : 'dark') + ' theme';
      theme.setAttribute('aria-label', theme.title);
      $('meta[name="theme-color"]').content = dark ? '#18151e' : '#faf6f2';
    };
    update();
    window.addEventListener('pageshow', () => {
      try {
        const saved = localStorage.getItem('portfolio-theme');
        if (['light', 'dark'].includes(saved)) root.dataset.theme = saved;
      } catch { /* Storage is optional. */ }
      update();
    });
    let transition;
    theme.addEventListener('click', () => {
      const change = () => {
        root.dataset.theme = root.dataset.theme === 'light' ? 'dark' : 'light';
        try { localStorage.setItem('portfolio-theme', root.dataset.theme); } catch {}
        update();
      };
      if (document.startViewTransition && !reduced.matches) {
        transition?.skipTransition();
        const rect = theme.getBoundingClientRect();
        root.style.setProperty('--tx', rect.x + rect.width / 2 + 'px');
        root.style.setProperty('--ty', rect.y + rect.height / 2 + 'px');
        root.classList.add('switching');
        const current = transition = document.startViewTransition(change);
        // Skipping an in-flight reveal still applies the requested theme.
        current.ready.catch(error => {
          if (error.name !== 'AbortError') console.error(error);
        });
        current.finished.finally(() => {
          if (transition === current) root.classList.remove('switching');
        });
      } else {
        document.body.classList.add('fade');
        change();
        setTimeout(() => document.body.classList.remove('fade'), 500);
      }
    });
    $('[data-print]')?.addEventListener('click', () => window.print());
    const copy = $('[data-copy]');
    copy.addEventListener('click', async () => {
      const email = copy.previousElementSibling;
      const status = copy.nextElementSibling;
      try {
        await navigator.clipboard.writeText(email.textContent);
        status.textContent = 'Copied';
      } catch {
        getSelection().selectAllChildren(email);
        status.textContent = 'Email selected';
      }
      setTimeout(() => status.textContent = '', 2500);
    });
  }

  function capabilities() {
    const showSkills = () => {
      const details = document.getElementById(location.hash.slice(1));
      if (!details?.matches('.skills details')) return;
      details.open = true;
      requestAnimationFrame(() => {
        details.scrollIntoView({block:'center'});
        $('summary', details).focus({preventScroll:true});
      });
    };
    window.addEventListener('hashchange', showSkills);
    showSkills();
  }

  function archive(data) {
    const rows = all('.project'), filters = all('[data-filter]');
    const stage = $('.stage'), image = $('img',stage);
    const desktop = matchMedia('(min-width:801px)');
    let selected, shown;
    async function preview(row) {
      if (!row || row === shown || !desktop.matches) return;
      shown = row;
      const source = $('.mobile-preview img', row);
      const name = data[row.id].name;
      const pending = new Image();
      pending.sizes = source.sizes;
      pending.srcset = source.srcset;
      pending.src = source.src;
      try { await pending.decode(); } catch { /* Let the browser retry the source. */ }
      if (shown !== row) return;
      stage.dataset.gallery = row.id;
      stage.setAttribute('aria-label', 'Open ' + name + ' gallery');
      image.srcset = source.srcset;
      image.src = source.src;
      image.alt = source.alt;
      $('.caption span').textContent = name;
      $('.caption span:last-child').textContent = $('small', row).textContent + ' / ' + String(rows.length).padStart(2,'0');
      if (motion()) gsap.fromTo(image, {scale:.965}, {scale:1,duration:.45,overwrite:true,ease:'power3.out',clearProps:'transform'});
    }
    function select(row, animate = true) {
      selected = row;
      for (const item of rows) {
        $('.row',item).setAttribute('aria-expanded',String(item === row));
        $('.project-info',item).hidden = item !== row;
      }
      if (row && animate) reveal($('.project-info',row));
      preview(row);
    }
    rows.forEach(row => {
      const button = $('.row',row);
      button.onclick = () => {
        const before = button.getBoundingClientRect().top;
        const next = selected === row ? null : row;
        select(next);
        if (filters.length) history.replaceState(null,'',location.pathname + location.search + (next ? '#' + row.id : ''));
        // Maintain the reader's position when a taller entry above closes.
        const top = button.getBoundingClientRect().top;
        if (top < 0 || before - top > 60) window.scrollBy({top:top - Math.min(before,100),behavior:'instant'});
        if (next && button.getBoundingClientRect().top > innerHeight * .58) row.scrollIntoView({block:'start'});
      };
      row.onpointermove = e => { if (e.pointerType !== 'touch') preview(row); };
      row.addEventListener('focusin', () => preview(row));
    });
    desktop.addEventListener('change', () => preview(selected || rows.find(row=>!row.hidden)));
    $('.index').onpointerleave = () => preview(selected);
    const deepLink = () => {
      const row = rows.find(r => '#' + r.id === location.hash);
      if (row?.hidden) filter('All');
      if (row) {
        select(row,false);
        requestAnimationFrame(() => row.scrollIntoView({behavior:'instant'}));
      }
    };
    function filter(value) {
      filters.forEach(btn => btn.setAttribute('aria-pressed', String(value === btn.dataset.filter)));
      const visible = rows.filter(row => {
        row.hidden = value !== 'All' && value !== row.dataset.category;
        return !row.hidden;
      });
      $('.filters span').textContent = visible.length + ' projects';
      select(visible[0],false);
      if (motion()) gsap.fromTo(visible, {opacity:0,x:-10}, {
        opacity:1,x:0,stagger:.025,duration:.3,overwrite:true,clearProps:'transform,opacity'
      });
    }
    filters.forEach(btn => btn.onclick = () => {
      if (location.hash) history.replaceState(null,'',location.pathname + location.search);
      filter(btn.dataset.filter);
    });
    select(rows[0],false);
    deepLink();
    window.addEventListener('hashchange',deepLink);
  }

  function dialogs(data) {
    const gallery = $('#gallery'), photo = $('.viewer img'), viewer = $('.viewer');
    const previous = $('.prev'), next = $('.next'), chat = $('#inquiry'), message = $('textarea',chat);
    const strip = $('.strip');
    let record,index,start;
    function show(n) {
      const images = record.images;
      index = (n + images.length) % images.length;
      const item = images[index];
      photo.hidden = false;
      $('.viewer p').hidden = true;
      photo.alt = item.alt;
      photo.src = '/' + item.src;
      $('.original').href = photo.src;
      $('[role=status]',gallery).textContent = (index+1) + ' / ' + images.length;
      previous.hidden = next.hidden = images.length < 2;
      Array.from(strip.children).forEach((btn,i) => btn.setAttribute('aria-pressed',String(index === i)));
    }
    photo.onerror = () => { photo.hidden = true; $('.viewer p').hidden = false; };
    photo.onload = () => reveal(photo);
    previous.onclick = () => show(index-1);
    next.onclick = () => show(index+1);
    gallery.onkeydown = e => {
      if (['ArrowLeft','ArrowRight'].includes(e.key)) {
        e.preventDefault();
        show(index + (e.key === 'ArrowRight' ? 1 : -1));
      }
    };
    viewer.ontouchstart = e => start = e.touches.length === 1 ? e.touches[0] : null;
    viewer.addEventListener('touchend', e => {
      if (!start) return;
      const dx = e.changedTouches[0].clientX - start.clientX;
      if (Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(e.changedTouches[0].clientY - start.clientY)) {
        if (e.cancelable) e.preventDefault();
        show(index + (dx < 0 ? 1 : -1));
      }
      start = null;
    }, {passive:false});
    viewer.ontouchcancel = () => start = null;
    // A fast swipe can suppress the browser's next synthetic click. Handle a
    // stationary touch on the controls once, leaving mouse and keyboard native.
    let tap;
    gallery.addEventListener('touchstart', e => {
      tap = e.touches.length === 1 && e.target.closest('button') ? e.touches[0] : null;
    }, {passive:true});
    gallery.addEventListener('touchend', e => {
      const button = e.target.closest('button');
      if (!tap || !button || !e.cancelable) return;
      const end = e.changedTouches[0];
      if (Math.hypot(tap.clientX-end.clientX,tap.clientY-end.clientY) < 10) {
        e.preventDefault();
        button.click();
      }
      tap = null;
    }, {passive:false});
    all('[data-gallery]').forEach(button => button.onclick = () => {
      record = data[button.dataset.gallery];
      $('#project-title').textContent = record.name;
      strip.replaceChildren();
      if (record.images.length > 1) {
        const total = record.images.length;
        strip.style.setProperty('--frames',total);
        strip.style.setProperty('--sheet','url("/assets/strips/'+button.dataset.gallery+'.webp")');
        record.images.forEach((item,i) => {
          const frame = document.createElement('button');
          frame.setAttribute('aria-label',item.alt);
          frame.style.backgroundPosition = (100*i/(total-1))+'% center';
          frame.onclick = () => show(i);
          strip.append(frame);
        });
      }
      show(0);
      gallery.showModal();
    });
    message.oninput = () => $('a',chat).href = 'https://wa.me/639660476105?text=' + encodeURIComponent(message.value.trim());
    all('[data-buy-template]').forEach(button => button.onclick = () => {
      $('#inquiry-title').textContent = button.dataset.buyTemplate;
      message.value = 'Hi Lester, I am interested in buying the ' + button.dataset.buyTemplate + ' Template.';
      message.oninput();
      chat.showModal();
      message.focus();
    });
    all('dialog').forEach(dialog => {
      $('.close',dialog).onclick = () => dialog.close();
      dialog.onclick = e => {
        if (e.target !== dialog) return;
        const {left,right,top,bottom} = dialog.getBoundingClientRect();
        if (e.clientX < left || e.clientX > right || e.clientY < top || e.clientY > bottom) dialog.close();
      };
    });
  }

  const legacy = {home:'/',projects:'/projects/',resume:'/resume/',templates:'/projects/',building:'/projects/'};
  if (document.body.dataset.page === 'home') {
    const redirect = () => {
      const hash = location.hash.slice(1);
      if (!Object.hasOwn(legacy,hash)) return false;
      location.replace(legacy[hash]);
      return true;
    };
    if (redirect()) return;
    window.addEventListener('hashchange',redirect);
  }
  navigation();
  if ($('.skills')) capabilities();
  if ($('#gallery-data')) {
    const data = JSON.parse($('#gallery-data').textContent);
    dialogs(data);
    archive(data);
  }
})();
