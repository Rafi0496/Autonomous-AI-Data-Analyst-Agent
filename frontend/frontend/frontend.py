"""Main Reflex frontend application setup and route registration."""
import reflex as rx
from frontend.pages.chat import chat_page
from frontend.pages.dashboard import dashboard_page
from frontend.pages.home import home_page
from frontend.pages.login import login_page
from frontend.pages.reports import reports_page
from frontend.pages.run import run_page
from frontend.pages.settings import settings_page
from frontend.pages.upload import upload_page
from frontend.state import AppState

# Remove the "Built with Reflex" sticky badge completely
rx.App._setup_sticky_badge = lambda self: None

app = rx.App(
    theme=rx.theme(
        appearance="dark",
        has_background=False,
    ),
    stylesheets=[
        "https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap",
        "/styles.css",
    ],
    head_components=[
        rx.el.link(rel="icon", href="/favicon.svg", type="image/svg+xml"),
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin="anonymous"),
        rx.el.script(
            "(function(){try{var t=localStorage.getItem('aa_theme_mode')||localStorage.getItem('theme')||'dark';if(t!=='light'&&t!=='dark')t='dark';localStorage.setItem('aa_theme_mode',t);localStorage.setItem('theme',t);var h=document.documentElement;h.setAttribute('data-theme',t);h.classList.remove('light','dark');h.classList.add(t);h.style.colorScheme=t;var sb=localStorage.getItem('aa_sidebar_collapsed')==='true'?'collapsed':'expanded';h.setAttribute('data-sidebar',sb);}catch(e){}})();"
        ),
        rx.el.script(src="/glass_interactive.js", defer=True),
    ],
)

# Register routes with zero-lag instant handlers
app.add_page(home_page, route="/", title="SPARC | Autonomous AI Data Analyst", on_load=AppState.on_load_home)
app.add_page(login_page, route="/login", title="SPARC | Sign In", on_load=AppState.on_load_login)
app.add_page(upload_page, route="/upload", title="SPARC | Datasets & Quality", on_load=AppState.on_load_upload)
app.add_page(run_page, route="/run", title="SPARC | Run Monitor", on_load=AppState.on_load_run)
app.add_page(dashboard_page, route="/dashboard", title="SPARC | Dashboard", on_load=AppState.on_load_dashboard)
app.add_page(chat_page, route="/chat", title="SPARC | Chat", on_load=AppState.on_load_chat)
app.add_page(reports_page, route="/reports", title="SPARC | Reports", on_load=AppState.on_load_reports)
app.add_page(settings_page, route="/settings", title="SPARC | Settings", on_load=AppState.on_load_settings)
