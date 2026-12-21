/**
 * Autonomous AI Data Analyst - Client-Side Instant Interaction Engine
 * Zero-latency client triggers for theme, layout, routing, and tactile interaction.
 * Avoids global MutationObservers and forced synchronous reflows for 60fps smoothness.
 */
(function() {
  // 0. Restore persistent theme & sidebar state immediately before paint
  try {
    var savedTheme = localStorage.getItem('aa_theme_mode') || 'dark';
    var html = document.documentElement;
    html.setAttribute('data-theme', savedTheme);
    if (document.body) {
      document.body.setAttribute('data-theme', savedTheme);
    }
    if (localStorage.getItem('aa_sidebar_collapsed') === 'true') {
      var sb = document.querySelector('.app-sidebar');
      if (sb) sb.classList.add('collapsed');
    }
  } catch(e) {}

  // 1. Instant Theme Switcher (0ms, zero CSS transition thrash)
  window.__toggleThemeInstant = function() {
    try {
      var html = document.documentElement;
      var body = document.body;
      var current = html.getAttribute('data-theme') ||
                    (body && body.classList.contains('theme-dark') ? 'dark' : 'light');
      var next = current === 'dark' ? 'light' : 'dark';

      html.classList.add('no-transition');
      if (body) body.classList.add('no-transition');
      html.setAttribute('data-theme', next);
      if (body) {
        body.setAttribute('data-theme', next);
        body.classList.remove(next === 'light' ? 'theme-dark' : 'theme-light');
        body.classList.add(next === 'light' ? 'theme-light' : 'theme-dark');
      }

      try {
        localStorage.setItem('aa_theme_mode', next);
      } catch(e) {}

      requestAnimationFrame(function() {
        requestAnimationFrame(function() {
          html.classList.remove('no-transition');
          if (body) body.classList.remove('no-transition');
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

  // 4. Instant Optimistic Tab Highlighting on Click (0ms visual feedback)
  document.addEventListener('click', function(e) {
    var item = e.target.closest('.sidebar-nav-item');
    if (item) {
      var activeItems = document.querySelectorAll('.sidebar-nav-item.active');
      for (var i = 0; i < activeItems.length; i++) {
        activeItems[i].classList.remove('active');
        activeItems[i].removeAttribute('aria-current');
      }
      item.classList.add('active');
      item.setAttribute('aria-current', 'page');
    }
  }, true);

  // 5. Targeted loading feedback only for true async action buttons
  document.addEventListener('click', function(e) {
    var btn = e.target.closest('button, [role="button"]');
    if (!btn || btn.disabled || btn.classList.contains('is-submitting')) return;

    var txt = (btn.textContent || '').trim().toLowerCase();
    var isAsyncAction = btn.getAttribute('data-action') === 'async' ||
                        btn.id === 'chat-send-btn' ||
                        txt === 'load benchmark' ||
                        txt.indexOf('run analysis') !== -1 ||
                        txt.indexOf('export pdf') !== -1 ||
                        txt.indexOf('export docx') !== -1 ||
                        txt.indexOf('generate report') !== -1;

    if (isAsyncAction) {
      btn.classList.add('is-submitting');
      setTimeout(function() {
        btn.classList.remove('is-submitting');
      }, 2500);
    }
  }, true);

  // 6. Lightweight history-hook page transition (zero MutationObserver, zero forced reflow)
  var lastPath = window.location.pathname;
  function notifyRouteChange() {
    var nextPath = window.location.pathname;
    if (nextPath === lastPath) return;
    lastPath = nextPath;
    requestAnimationFrame(function() {
      var container = document.querySelector('.page-transition');
      if (!container) return;
      container.classList.remove('page-transition');
      requestAnimationFrame(function() {
        container.classList.add('page-transition');
      });
    });
  }

  window.addEventListener('popstate', notifyRouteChange);
  ['pushState', 'replaceState'].forEach(function(method) {
    var original = history[method];
    if (typeof original === 'function') {
      history[method] = function() {
        var result = original.apply(this, arguments);
        notifyRouteChange();
        return result;
      };
    }
  });
})();
