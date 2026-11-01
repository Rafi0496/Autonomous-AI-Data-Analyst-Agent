/**
 * Autonomous AI Data Analyst - Client-Side Instant Interaction Engine
 * Zero-latency client triggers for theme, layout, routing, and tactile interaction.
 */
(function() {
  // 0. Restore persistent sidebar state immediately before paint
  try {
    if (localStorage.getItem('aa_sidebar_collapsed') === 'true') {
      var sb = document.querySelector('.app-sidebar');
      if (sb) sb.classList.add('collapsed');
    }
  } catch(e) {}

  // 1. Instant Theme Switcher without server roundtrip lag or CSS transition thrash
  window.__toggleThemeInstant = function() {
    try {
      var html = document.documentElement;
      var body = document.body;
      var current = html.getAttribute('data-theme') || 
                    (body.classList.contains('theme-dark') ? 'dark' : 'light');
      var next = current === 'dark' ? 'light' : 'dark';

      html.classList.add('no-transition');
      body.classList.add('no-transition');
      html.setAttribute('data-theme', next);
      body.setAttribute('data-theme', next);

      if (next === 'light') {
        body.classList.remove('theme-dark');
        body.classList.add('theme-light');
      } else {
        body.classList.remove('theme-light');
        body.classList.add('theme-dark');
      }

      try {
        localStorage.setItem('aa_theme_mode', next);
      } catch(e) {}

      requestAnimationFrame(function() {
        requestAnimationFrame(function() {
          html.classList.remove('no-transition');
          body.classList.remove('no-transition');
        });
      });
    } catch(err) {
      console.warn('Instant theme toggle error:', err);
    }
  };

  // 2. Instant Sidebar Collapse/Expand trigger
  window.__toggleSidebarInstant = function() {
    try {
      var sb = document.querySelector('.app-sidebar');
      if (sb) {
        sb.classList.toggle('collapsed');
        var isCollapsed = sb.classList.contains('collapsed');
        try {
          localStorage.setItem('aa_sidebar_collapsed', isCollapsed ? 'true' : 'false');
        } catch(e) {}
      }
    } catch(err) {
      console.warn('Instant sidebar toggle error:', err);
    }
  };

  // 3. Client-side Enter key handler for chat without per-keystroke server roundtrips
  document.addEventListener('keydown', function(e) {
    if (e.target && e.target.id === 'chat-input-textarea') {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        var btn = document.getElementById('chat-send-btn') || e.target.closest('div')?.querySelector('button');
        if (btn && !btn.disabled) {
          btn.click();
        }
      }
    }
  });

  // 4. Instant Optimistic Tab Highlighting on Click (0ms dead click)
  document.addEventListener('click', function(e) {
    var item = e.target.closest('.sidebar-nav-item');
    if (item) {
      document.querySelectorAll('.sidebar-nav-item.active').forEach(function(el) {
        el.classList.remove('active');
        el.removeAttribute('aria-current');
      });
      item.classList.add('active');
      item.setAttribute('aria-current', 'page');
    }
  }, true);

  // 5. Instant Button Interaction Feedback & Loading Spinners (Tactile response)
  document.addEventListener('click', function(e) {
    var btn = e.target.closest('button, [role="button"], .neu-btn-primary, .neu-btn-secondary');
    if (!btn || btn.disabled || btn.classList.contains('is-submitting')) return;

    var txt = (btn.textContent || '').trim().toLowerCase();
    var isAsyncAction = btn.getAttribute('data-action') === 'async' ||
                        btn.id === 'chat-send-btn' ||
                        txt.includes('load benchmark') ||
                        txt.includes('run analysis') ||
                        txt.includes('export') ||
                        txt.includes('upload') ||
                        txt.includes('sign in') ||
                        txt.includes('register');

    if (isAsyncAction) {
      btn.classList.add('is-submitting');
      setTimeout(function() {
        btn.classList.remove('is-submitting');
      }, 3500);
    }
  }, true);

  // 6. Retrigger Page Transition on Route Change (Next.js Navigation & History Popstate)
  function retriggerPageTransition() {
    var container = document.querySelector('.page-transition');
    if (container) {
      container.classList.remove('page-transition');
      void container.offsetWidth; // Force CSS reflow
      container.classList.add('page-transition');
    }
  }

  window.addEventListener('popstate', retriggerPageTransition);

  var lastHref = window.location.href;
  var observer = new MutationObserver(function() {
    if (window.location.href !== lastHref) {
      lastHref = window.location.href;
      retriggerPageTransition();
    }
  });
  observer.observe(document.body || document.documentElement, { childList: true, subtree: true });

})();
