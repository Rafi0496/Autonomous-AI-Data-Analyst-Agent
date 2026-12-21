/**
 * Autonomous AI Data Analyst - Client-Side Instant Interaction Engine
 * Single source of truth for theme (html[data-theme] + Reflex localStorage 'theme'),
 * instant sidebar collapse/mobile drawer, and zero-debounce chat Enter submission.
 */
(function() {
  function applyTheme(theme) {
    var t = theme === 'light' ? 'light' : 'dark';
    var html = document.documentElement;
    html.setAttribute('data-theme', t);
    html.classList.remove('light', 'dark');
    html.classList.add(t);
    html.style.colorScheme = t;
    try {
      localStorage.setItem('aa_theme_mode', t);
      localStorage.setItem('theme', t);
    } catch (e) {}
  }

  // 0. Sync theme & sidebar immediately on load
  try {
    var savedTheme = localStorage.getItem('aa_theme_mode') || localStorage.getItem('theme') || 'dark';
    applyTheme(savedTheme);
  } catch (e) {}

  function restoreSidebarState() {
    try {
      var sb = document.querySelector('.app-sidebar');
      if (sb && window.innerWidth > 900) {
        if (localStorage.getItem('aa_sidebar_collapsed') === 'true') {
          sb.classList.add('collapsed');
        } else {
          sb.classList.remove('collapsed');
        }
      }
    } catch (e) {}
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', restoreSidebarState);
  } else {
    restoreSidebarState();
  }

  // 1. Atomic Instant Theme Toggle (0ms, zero server round-trip, never inverts!)
  window.__toggleThemeInstant = function() {
    try {
      var html = document.documentElement;
      var current = html.getAttribute('data-theme') || 'dark';
      var next = current === 'dark' ? 'light' : 'dark';

      html.classList.add('no-transition');
      applyTheme(next);

      requestAnimationFrame(function() {
        requestAnimationFrame(function() {
          html.classList.remove('no-transition');
        });
      });
    } catch (err) {
      console.warn('Theme toggle error:', err);
    }
  };

  // 2. Instant Sidebar Collapse / Mobile Drawer Toggle (0ms, zero flicker)
  window.__toggleSidebarInstant = function() {
    try {
      var sb = document.querySelector('.app-sidebar');
      var scrim = document.querySelector('.sidebar-scrim');
      if (!sb) return;

      if (window.innerWidth <= 900) {
        var opening = !sb.classList.contains('mobile-open');
        sb.classList.toggle('mobile-open', opening);
        if (scrim) scrim.classList.toggle('visible', opening);
      } else {
        var collapsed = !sb.classList.contains('collapsed');
        sb.classList.toggle('collapsed', collapsed);
        try {
          localStorage.setItem('aa_sidebar_collapsed', collapsed ? 'true' : 'false');
        } catch (e) {}
      }
    } catch (err) {
      console.warn('Sidebar toggle error:', err);
    }
  };

  window.__closeMobileSidebar = function() {
    var sb = document.querySelector('.app-sidebar');
    var scrim = document.querySelector('.sidebar-scrim');
    if (sb) sb.classList.remove('mobile-open');
    if (scrim) scrim.classList.remove('visible');
  };

  // 3. Enter submits chat form directly (zero debounce race!)
  document.addEventListener('keydown', function(e) {
    if (e.target && e.target.id === 'chat-input-textarea') {
      if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        var form = e.target.closest('form');
        if (form) {
          if (typeof form.requestSubmit === 'function') {
            form.requestSubmit();
          } else {
            var submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.disabled) submitBtn.click();
          }
        }
      }
    }
  });

  // 4. Instant Optimistic Sidebar Highlight + auto-close mobile drawer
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
      if (window.innerWidth <= 900) {
        window.__closeMobileSidebar();
      }
    }
  }, true);

  // 5. Targeted loading spinner only on true async action buttons
  document.addEventListener('click', function(e) {
    var btn = e.target.closest('button, [role="button"]');
    if (!btn || btn.disabled || btn.classList.contains('is-submitting')) return;
    if (btn.id === 'chat-send-btn') return; // handled by React is_chatting state

    var txt = (btn.textContent || '').trim().toLowerCase();
    var isAsyncAction = btn.getAttribute('data-action') === 'async' ||
                        txt === 'load benchmark' ||
                        txt.indexOf('run analysis') !== -1 ||
                        txt.indexOf('export pdf') !== -1 ||
                        txt.indexOf('export docx') !== -1 ||
                        txt.indexOf('generate & export') !== -1;

    if (isAsyncAction) {
      btn.classList.add('is-submitting');
      setTimeout(function() {
        btn.classList.remove('is-submitting');
      }, 2500);
    }
  }, true);

  // 6. Re-sync sidebar & subtle page enter animation on SPA navigation (zero MutationObserver)
  var lastPath = window.location.pathname;
  function notifyRouteChange() {
    var nextPath = window.location.pathname;
    if (nextPath === lastPath) return;
    lastPath = nextPath;
    requestAnimationFrame(function() {
      restoreSidebarState();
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
