/**
 * Autonomous AI Data Analyst — Fluid Flux Glass Interaction & 3D Tilt Engine
 * - Single source of truth theme (html[data-theme] + Reflex localStorage 'theme')
 * - Instant 0ms sidebar collapse & mobile drawer
 * - Zero-debounce chat Enter submit
 * - rAF-throttled interactive 3D cursor tilt + specular sheen on glass cards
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
        sb.classList.toggle('collapsed', localStorage.getItem('aa_sidebar_collapsed') === 'true');
      }
    } catch (e) {}
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', restoreSidebarState);
  } else {
    restoreSidebarState();
  }

  // 1. Atomic Instant Theme Toggle (0ms, zero inversion)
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

  // 2. Instant Sidebar Collapse / Mobile Drawer Toggle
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

  // 3. Enter submits chat form directly (zero debounce race)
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
    if (btn.id === 'chat-send-btn') return;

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

  // 6. Smooth rAF-throttled 3D Cursor Tilt & Specular Glass Sheen
  var prefersReduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!prefersReduced) {
    var TILT_SELECTOR = '.landing-feature-card, .landing-benchmark-card, [data-tilt-3d="true"]';
    var activeCard = null;
    var rafId = null;
    var pendingEvent = null;

    function resetCard(card) {
      if (!card) return;
      card.classList.remove('is-tilting');
      card.style.setProperty('--rx', '0deg');
      card.style.setProperty('--ry', '0deg');
      card.style.setProperty('--tz', '0px');
      card.style.setProperty('--sheen-o', '0');
    }

    function applyTilt() {
      rafId = null;
      if (!pendingEvent || !activeCard) return;
      var rect = activeCard.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) return;

      var x = pendingEvent.clientX - rect.left;
      var y = pendingEvent.clientY - rect.top;
      var px = Math.max(0, Math.min(1, x / rect.width));
      var py = Math.max(0, Math.min(1, y / rect.height));

      var maxDeg = rect.height > 320 ? 3.5 : 6.5;
      var rx = (0.5 - py) * maxDeg * 2;
      var ry = (px - 0.5) * maxDeg * 2;

      activeCard.style.setProperty('--rx', rx.toFixed(2) + 'deg');
      activeCard.style.setProperty('--ry', ry.toFixed(2) + 'deg');
      activeCard.style.setProperty('--tz', '8px');
      activeCard.style.setProperty('--mx', (px * 100).toFixed(1) + '%');
      activeCard.style.setProperty('--my', (py * 100).toFixed(1) + '%');
      activeCard.style.setProperty('--sheen-o', '1');
    }

    document.addEventListener('pointermove', function(e) {
      if (e.pointerType !== 'mouse') return;
      var target = e.target && e.target.closest ? e.target.closest(TILT_SELECTOR) : null;
      if (target !== activeCard) {
        resetCard(activeCard);
        activeCard = target;
        if (activeCard) activeCard.classList.add('is-tilting');
      }
      if (activeCard) {
        pendingEvent = e;
        if (!rafId) rafId = requestAnimationFrame(applyTilt);
      }
    }, { passive: true });

    document.addEventListener('pointerleave', function() {
      resetCard(activeCard);
      activeCard = null;
    });
  }

  // 7. Re-sync sidebar & subtle 3D page enter animation on SPA navigation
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
