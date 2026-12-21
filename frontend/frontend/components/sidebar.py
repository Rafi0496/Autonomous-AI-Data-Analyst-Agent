"""Collapsible Left Sidebar Component (pure CSS collapse, zero React flicker)."""
import reflex as rx
from frontend.components.neu_components import neu_icon_button
from frontend.state import AppState, RecentJobModel
from frontend.theme import (
    ACCENT_COLOR,
    RADIUS_FULL,
    RADIUS_MD,
    RADIUS_SM,
    SHADOW_INSET,
    SHADOW_RAISED_SM,
    SURFACE_COLOR,
    TEXT_COLOR,
    TEXT_MUTED,
)


def sidebar_nav_item(label: str, icon: str, route: str, tab_id: str) -> rx.Component:
    """Primary nav item; labels hide cleanly via CSS when .app-sidebar.collapsed is set."""
    is_active = AppState.current_page_tab == tab_id

    return rx.link(
        rx.hstack(
            rx.icon(
                tag=icon,
                size=17,
                color=rx.cond(is_active, ACCENT_COLOR, TEXT_MUTED),
                flex_shrink=0,
            ),
            rx.text(
                label,
                class_name="sidebar-label",
                font_weight=rx.cond(is_active, "600", "500"),
                color=rx.cond(is_active, TEXT_COLOR, TEXT_MUTED),
                font_size="0.86rem",
            ),
            spacing="3",
            align_items="center",
            padding_y="0.58rem",
            padding_x="0.8rem",
            border_radius=RADIUS_MD,
            class_name=rx.cond(is_active, "sidebar-nav-item active", "sidebar-nav-item"),
            custom_attrs={
                "data-route": route,
                "aria-current": rx.cond(is_active, "page", "false"),
                "title": label,
            },
            width="100%",
        ),
        href=route,
        text_decoration="none",
        width="100%",
    )


def recent_job_item(job: RecentJobModel) -> rx.Component:
    """Recent analysis job entry with separate pin button so pinning never triggers navigation."""
    status_color = rx.cond(
        job.status == "completed",
        "var(--status-success)",
        rx.cond(job.status == "failed", "var(--status-error)", "var(--status-warning)"),
    )

    return rx.hstack(
        rx.link(
            rx.hstack(
                rx.box(
                    width="7px",
                    height="7px",
                    border_radius=RADIUS_FULL,
                    background_color=status_color,
                    flex_shrink=0,
                ),
                rx.text(
                    job.dataset_name,
                    font_size="0.79rem",
                    color=TEXT_COLOR,
                    class_name="sidebar-label",
                    max_width="155px",
                ),
                spacing="2",
                align_items="center",
                width="100%",
                min_width="0",
            ),
            href="/dashboard",
            text_decoration="none",
            flex="1",
            min_width="0",
            on_click=AppState.load_job(job.job_id),
        ),
        rx.box(
            rx.icon(
                tag="pin",
                size=12,
                color=rx.cond(job.is_pinned, ACCENT_COLOR, TEXT_MUTED),
            ),
            cursor="pointer",
            padding="0.25rem",
            border_radius=RADIUS_SM,
            flex_shrink=0,
            _hover={"color": ACCENT_COLOR, "background_color": "var(--accent-subtle)"},
            on_click=AppState.toggle_pin_job(job.job_id),
            title="Pin or unpin run",
        ),
        spacing="1",
        align_items="center",
        padding_y="0.38rem",
        padding_x="0.55rem",
        border_radius=RADIUS_SM,
        _hover={"background_color": "var(--surface-sunken)"},
        width="100%",
    )


def sidebar_section_header(title: str) -> rx.Component:
    return rx.text(
        title.upper(),
        font_size="0.66rem",
        font_weight="700",
        color="var(--text-tertiary)",
        letter_spacing="0.08em",
        padding_x="0.6rem",
        margin_top="0.9rem",
        margin_bottom="0.25rem",
        class_name="sidebar-label",
    )


def sidebar() -> rx.Component:
    """Collapsible Left Sidebar controlled strictly by .app-sidebar.collapsed CSS class."""
    return rx.box(
        rx.vstack(
            # 1. Brand & Collapse Toggle
            rx.hstack(
                rx.link(
                    rx.hstack(
                        rx.box(
                            rx.icon(tag="bot", size=17, color="#FFFFFF"),
                            padding="0.42rem",
                            border_radius=RADIUS_MD,
                            background_color=ACCENT_COLOR,
                            flex_shrink=0,
                        ),
                        rx.vstack(
                            rx.text(
                                "AutoAnalyst",
                                font_size="0.98rem",
                                font_weight="700",
                                color=TEXT_COLOR,
                                line_height="1.15",
                            ),
                            rx.text(
                                "Autonomous Agent",
                                font_size="0.68rem",
                                color=TEXT_MUTED,
                            ),
                            spacing="0",
                            align_items="flex-start",
                            class_name="sidebar-brand-text",
                        ),
                        spacing="2",
                        align_items="center",
                    ),
                    href="/",
                    text_decoration="none",
                ),
                rx.spacer(class_name="sidebar-label"),
                rx.box(
                    rx.icon(tag="panel-left", size=15, color=TEXT_COLOR),
                    on_click=rx.call_script("window.__toggleSidebarInstant?.();"),
                    background_color=SURFACE_COLOR,
                    border="1px solid var(--border-subtle)",
                    box_shadow=SHADOW_RAISED_SM,
                    border_radius=RADIUS_FULL,
                    width="30px",
                    height="30px",
                    display="inline-flex",
                    align_items="center",
                    justify_content="center",
                    cursor="pointer",
                    _hover={"border_color": "var(--border-strong)"},
                    title="Collapse or expand sidebar",
                    custom_attrs={"role": "button", "aria-label": "Toggle sidebar", "tabindex": "0"},
                ),
                width="100%",
                align_items="center",
                padding_bottom="0.75rem",
                class_name="sidebar-header-row",
            ),

            # 2. Search (CSS toggles collapsed icon vs expanded input)
            rx.box(
                rx.hstack(
                    rx.icon(tag="search", size=14, color=TEXT_MUTED, flex_shrink=0),
                    rx.input(
                        placeholder="Search analyses...",
                        value=AppState.sidebar_search_query,
                        on_change=AppState.set_sidebar_search,
                        debounce_timeout=200,
                        class_name="neu-input-field",
                        width="100%",
                    ),
                    spacing="2",
                    align_items="center",
                    width="100%",
                ),
                class_name="neu-input-container sidebar-search-expanded",
                padding="0.42rem 0.7rem",
                width="100%",
                margin_bottom="0.5rem",
            ),
            rx.box(
                rx.box(
                    rx.icon(tag="search", size=15, color=TEXT_MUTED),
                    padding="0.5rem",
                    border_radius=RADIUS_MD,
                    background_color="var(--surface-sunken)",
                    border="1px solid var(--border-subtle)",
                    cursor="pointer",
                    on_click=rx.call_script("window.__toggleSidebarInstant?.();"),
                    title="Expand sidebar to search",
                ),
                class_name="sidebar-search-collapsed",
                width="100%",
                justify_content="center",
                margin_bottom="0.5rem",
            ),

            # 3. Primary Navigation
            rx.vstack(
                sidebar_nav_item("Home", "home", "/", "home"),
                sidebar_nav_item("Datasets", "database", "/upload", "upload"),
                sidebar_nav_item("Run Monitor", "activity", "/run", "run"),
                sidebar_nav_item("Dashboard", "layout-dashboard", "/dashboard", "dashboard"),
                sidebar_nav_item("Chat", "message-square", "/chat", "chat"),
                sidebar_nav_item("Reports", "file-text", "/reports", "reports"),
                sidebar_nav_item("Settings", "settings", "/settings", "settings"),
                spacing="1",
                width="100%",
            ),

            # 4. Pinned & Recent Runs (hidden cleanly when collapsed)
            rx.box(
                rx.cond(
                    AppState.pinned_jobs.length() > 0,
                    rx.vstack(
                        sidebar_section_header("Pinned"),
                        rx.foreach(AppState.pinned_jobs, lambda job: recent_job_item(job)),
                        spacing="1",
                        width="100%",
                    ),
                ),
                rx.vstack(
                    sidebar_section_header("Recent Analyses"),
                    rx.cond(
                        AppState.today_jobs.length() > 0,
                        rx.vstack(
                            rx.text("Today", font_size="0.7rem", color="var(--text-tertiary)", font_weight="600", padding_x="0.6rem"),
                            rx.foreach(AppState.today_jobs, lambda j: recent_job_item(j)),
                            spacing="1",
                            width="100%",
                        ),
                    ),
                    rx.cond(
                        AppState.yesterday_jobs.length() > 0,
                        rx.vstack(
                            rx.text("Yesterday", font_size="0.7rem", color="var(--text-tertiary)", font_weight="600", padding_x="0.6rem"),
                            rx.foreach(AppState.yesterday_jobs, lambda j: recent_job_item(j)),
                            spacing="1",
                            width="100%",
                        ),
                    ),
                    rx.cond(
                        AppState.older_jobs.length() > 0,
                        rx.vstack(
                            rx.text("Older", font_size="0.7rem", color="var(--text-tertiary)", font_weight="600", padding_x="0.6rem"),
                            rx.foreach(AppState.older_jobs, lambda j: recent_job_item(j)),
                            spacing="1",
                            width="100%",
                        ),
                    ),
                    rx.cond(
                        AppState.recent_jobs.length() == 0,
                        rx.text(
                            "No past runs yet",
                            font_size="0.74rem",
                            color="var(--text-tertiary)",
                            padding_x="0.6rem",
                            font_style="italic",
                        ),
                    ),
                    spacing="2",
                    width="100%",
                    max_height="34vh",
                    overflow_y="auto",
                ),
                class_name="sidebar-collapsible-section",
                width="100%",
            ),

            rx.spacer(),

            # 5. User Account Chip
            rx.hstack(
                rx.box(
                    rx.text(AppState.user_initial, font_weight="700", font_size="0.82rem", color="#FFFFFF"),
                    width="32px",
                    height="32px",
                    border_radius=RADIUS_FULL,
                    background_color=ACCENT_COLOR,
                    display="flex",
                    align_items="center",
                    justify_content="center",
                    flex_shrink=0,
                    cursor="pointer",
                    on_click=AppState.toggle_auth_dialog,
                    title="Account",
                ),
                rx.hstack(
                    rx.vstack(
                        rx.text(
                            rx.cond(AppState.is_authenticated, AppState.current_user_name, "Guest User"),
                            font_size="0.8rem",
                            font_weight="600",
                            color=TEXT_COLOR,
                            class_name="sidebar-label",
                            max_width="130px",
                        ),
                        rx.text(
                            rx.cond(AppState.is_authenticated, AppState.current_user_email, "Not signed in"),
                            font_size="0.68rem",
                            color=TEXT_MUTED,
                            class_name="sidebar-label",
                            max_width="130px",
                        ),
                        spacing="0",
                        align_items="flex-start",
                    ),
                    rx.spacer(),
                    rx.cond(
                        AppState.is_authenticated,
                        neu_icon_button(icon="log-out", on_click=AppState.logout, size=13, tooltip="Sign out"),
                        neu_icon_button(icon="log-in", on_click=AppState.toggle_auth_dialog, size=13, tooltip="Sign in"),
                    ),
                    spacing="2",
                    align_items="center",
                    flex="1",
                    min_width="0",
                    class_name="sidebar-user-details",
                ),
                spacing="2",
                align_items="center",
                padding="0.6rem",
                border_radius=RADIUS_MD,
                background_color="var(--surface-sunken)",
                border="1px solid var(--border-subtle)",
                width="100%",
                class_name="sidebar-user-card",
            ),
            spacing="2",
            height="100%",
            width="100%",
            align_items="flex-start",
        ),
        class_name="app-sidebar",
    )
