"""App Layout Shell with unified single-source-of-truth theming, responsive sidebar, and clear page header."""
import reflex as rx
from frontend.components.neu_components import (
    neu_button,
    neu_card,
    neu_icon_button,
    neu_input,
)
from frontend.components.sidebar import sidebar
from frontend.state import AppState
from frontend.theme import (
    ACCENT_COLOR,
    FONT_SANS,
    RADIUS_FULL,
    RADIUS_MD,
    SHADOW_RAISED_SM,
    SURFACE_COLOR,
    TEXT_COLOR,
    TEXT_MUTED,
)


def sparc_logo_mark(size: str = "36px") -> rx.Component:
    """Unique geometric SPARC brand emblem (4-point spark/prism + grounded orbit node)."""
    return rx.image(
        src="/sparc-logo.svg",
        alt="SPARC Logo",
        width=size,
        height=size,
        flex_shrink=0,
        display="block",
    )


def flux_background_stage() -> rx.Component:
    """GPU-composited 3D Fluid Flux ambient glass orbs & orbital perspective ring."""
    return rx.box(
        rx.box(class_name="flux-orb flux-orb-1"),
        rx.box(class_name="flux-orb flux-orb-2"),
        rx.box(class_name="flux-orb flux-orb-3"),
        rx.box(class_name="flux-orb flux-orb-4"),
        rx.box(class_name="flux-ring-3d"),
        class_name="flux-bg-stage",
        custom_attrs={"aria-hidden": "true"},
    )


def theme_toggle_button() -> rx.Component:
    """Zero-lag atomic theme toggle button. Icons are swapped purely via html[data-theme] CSS."""
    return rx.box(
        rx.box(
            rx.icon(tag="moon", size=15, color=TEXT_COLOR),
            class_name="theme-icon-dark",
            align_items="center",
            justify_content="center",
        ),
        rx.box(
            rx.icon(tag="sun", size=15, color=TEXT_COLOR),
            class_name="theme-icon-light",
            align_items="center",
            justify_content="center",
        ),
        display="inline-flex",
        align_items="center",
        justify_content="center",
        width="34px",
        height="34px",
        border_radius=RADIUS_FULL,
        background_color=SURFACE_COLOR,
        border="1px solid var(--border-subtle)",
        box_shadow=SHADOW_RAISED_SM,
        cursor="pointer",
        on_click=rx.call_script("window.__toggleThemeInstant?.();"),
        _hover={"border_color": "var(--border-strong)", "transform": "translateY(-1px)"},
        _active={"transform": "scale(0.95)"},
        transition="transform var(--dur-hover) var(--ease-out), border-color var(--dur-hover) var(--ease-out)",
        title="Toggle dark / light theme",
        custom_attrs={"aria-label": "Toggle dark or light theme", "role": "button", "tabindex": "0"},
    )


def auth_modal() -> rx.Component:
    """Minimal centered raised card authentication dialog."""
    return rx.dialog.root(
        rx.dialog.content(
            neu_card(
                rx.vstack(
                    rx.hstack(
                        rx.vstack(
                            rx.dialog.title(
                                rx.cond(
                                    AppState.auth_mode == "login",
                                    "Sign In to SPARC",
                                    "Create Analyst Account",
                                ),
                                font_size="1.25rem",
                                font_weight="700",
                                color=TEXT_COLOR,
                            ),
                            rx.dialog.description(
                                rx.cond(
                                    AppState.auth_mode == "login",
                                    "Access your isolated datasets and analytical reports.",
                                    "Register for multi-user isolated datasets and agent runs.",
                                ),
                                font_size="0.825rem",
                                color=TEXT_MUTED,
                            ),
                            spacing="0",
                            align_items="flex-start",
                        ),
                        rx.spacer(),
                        rx.dialog.close(
                            rx.icon(tag="x", size=18, color=TEXT_MUTED, cursor="pointer"),
                            on_click=AppState.toggle_auth_dialog,
                        ),
                        width="100%",
                        align_items="center",
                    ),
                    rx.cond(
                        AppState.auth_error != "",
                        rx.callout(
                            AppState.auth_error,
                            icon="triangle-alert",
                            color_scheme="red",
                            size="1",
                            width="100%",
                        ),
                    ),
                    rx.cond(
                        AppState.auth_mode == "register",
                        rx.vstack(
                            rx.text("Full Name", font_size="0.8rem", color=TEXT_MUTED, font_weight="500"),
                            neu_input(
                                placeholder="Alex Morgan",
                                value=AppState.auth_name_input,
                                on_change=AppState.set_auth_name,
                            ),
                            spacing="1",
                            width="100%",
                        ),
                    ),
                    rx.vstack(
                        rx.text("Email Address", font_size="0.8rem", color=TEXT_MUTED, font_weight="500"),
                        neu_input(
                            placeholder="analyst@example.com",
                            value=AppState.auth_email_input,
                            on_change=AppState.set_auth_email,
                            type="email",
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    rx.vstack(
                        rx.text("Password", font_size="0.8rem", color=TEXT_MUTED, font_weight="500"),
                        neu_input(
                            placeholder="••••••••",
                            value=AppState.auth_password_input,
                            on_change=AppState.set_auth_password,
                            type="password",
                        ),
                        spacing="1",
                        width="100%",
                    ),
                    rx.cond(
                        AppState.auth_mode == "login",
                        neu_button(
                            "Sign In",
                            variant="primary",
                            width="100%",
                            padding="0.75rem",
                            on_click=AppState.login,
                        ),
                        neu_button(
                            "Create Account",
                            variant="primary",
                            width="100%",
                            padding="0.75rem",
                            on_click=AppState.register,
                        ),
                    ),
                    rx.hstack(
                        rx.cond(
                            AppState.auth_mode == "login",
                            rx.hstack(
                                rx.text("Don't have an account?", font_size="0.8rem", color=TEXT_MUTED),
                                rx.button(
                                    "Register",
                                    variant="ghost",
                                    size="1",
                                    color=ACCENT_COLOR,
                                    on_click=lambda: AppState.set_auth_mode("register"),
                                ),
                                spacing="1",
                                align_items="center",
                            ),
                            rx.hstack(
                                rx.text("Already have an account?", font_size="0.8rem", color=TEXT_MUTED),
                                rx.button(
                                    "Sign In",
                                    variant="ghost",
                                    size="1",
                                    color=ACCENT_COLOR,
                                    on_click=lambda: AppState.set_auth_mode("login"),
                                ),
                                spacing="1",
                                align_items="center",
                            ),
                        ),
                        justify="center",
                        width="100%",
                    ),
                    spacing="4",
                    width="100%",
                ),
                padding="2rem",
            ),
            background="transparent",
            box_shadow="none",
            border="none",
            max_width="440px",
        ),
        open=AppState.show_auth_dialog,
    )


def top_status_bar(page_title: str = "") -> rx.Component:
    """Structured top bar with mobile menu trigger, page title, theme toggle, and user badge."""
    return rx.box(
        rx.hstack(
            # Mobile hamburger toggle (<900px)
            rx.box(
                neu_icon_button(
                    icon="menu",
                    on_click=rx.call_script("window.__toggleSidebarInstant?.();"),
                    size=16,
                    tooltip="Open navigation menu",
                ),
                display=["block", "block", "none"],
            ),
            # Clear current page heading
            rx.cond(
                page_title != "",
                rx.text(
                    page_title,
                    font_size="1.05rem",
                    font_weight="700",
                    color=TEXT_COLOR,
                    letter_spacing="-0.015em",
                ),
            ),
            # Waking up server indicator
            rx.cond(
                AppState.is_server_waking,
                rx.hstack(
                    rx.icon(tag="activity", size=13, color=ACCENT_COLOR, class_name="neu-active-step-pulse"),
                    rx.text("Waking up the server...", font_size="0.75rem"),
                    class_name="server-waking-banner",
                    spacing="2",
                    align_items="center",
                ),
            ),
            rx.spacer(),
            # Top-right quick actions
            rx.hstack(
                theme_toggle_button(),
                rx.cond(
                    AppState.is_authenticated,
                    rx.box(
                        rx.hstack(
                            rx.box(
                                width="6px",
                                height="6px",
                                border_radius=RADIUS_FULL,
                                background_color="var(--status-success)",
                            ),
                            rx.text(
                                AppState.current_user_name,
                                font_size="0.78rem",
                                font_weight="500",
                                color=TEXT_COLOR,
                            ),
                            spacing="2",
                            align_items="center",
                        ),
                        padding="0.35rem 0.75rem",
                        border_radius=RADIUS_FULL,
                        background_color=SURFACE_COLOR,
                        border="1px solid var(--border-subtle)",
                        box_shadow=SHADOW_RAISED_SM,
                    ),
                    neu_button(
                        "Sign In",
                        variant="secondary",
                        padding="0.4rem 0.9rem",
                        font_size="0.78rem",
                        on_click=AppState.toggle_auth_dialog,
                    ),
                ),
                spacing="2",
                align_items="center",
            ),
            width="100%",
            align_items="center",
            padding_y="0.85rem",
            padding_x="1.5rem",
        ),
        width="100%",
        class_name="workspace-topbar",
        position="sticky",
        top="0",
        z_index="30",
    )


def landing_navbar() -> rx.Component:
    """Edge-to-edge landing navigation bar: SPARC logo/title top-left, links centered, controls top-right."""
    return rx.box(
        rx.hstack(
            # Left: Brand Logo & Title (flush top-leftmost)
            rx.link(
                rx.hstack(
                    sparc_logo_mark("36px"),
                    rx.vstack(
                        rx.text(
                            "SPARC",
                            font_size="1.05rem",
                            font_weight="700",
                            color=TEXT_COLOR,
                            letter_spacing="0.04em",
                            line_height="1.15",
                        ),
                        rx.text(
                            "Autonomous AI Agent",
                            font_size="0.68rem",
                            color=TEXT_MUTED,
                            letter_spacing="0.03em",
                        ),
                        spacing="0",
                        align_items="flex-start",
                    ),
                    spacing="2",
                    align_items="center",
                ),
                href="/",
                text_decoration="none",
                flex_shrink=0,
            ),

            # Center: Anchor Links (truly centered across full viewport width on desktop)
            rx.hstack(
                rx.link("Upload", href="#upload-section", class_name="landing-nav-link"),
                rx.link("Features", href="#features", class_name="landing-nav-link"),
                rx.link("How It Works", href="#how-it-works", class_name="landing-nav-link"),
                spacing="1",
                align_items="center",
                display=["none", "none", "flex"],
                position="absolute",
                left="50%",
                transform="translateX(-50%)",
            ),

            # Right: Theme Toggle + Sign In + Get Started CTA (flush top-rightmost)
            rx.hstack(
                theme_toggle_button(),
                rx.cond(
                    AppState.is_authenticated,
                    rx.box(
                        rx.hstack(
                            rx.box(width="7px", height="7px", border_radius=RADIUS_FULL, background_color="var(--status-success)"),
                            rx.text(AppState.current_user_name, font_size="0.8rem", font_weight="600", color=TEXT_COLOR),
                            spacing="2",
                            align_items="center",
                        ),
                        padding="0.4rem 0.85rem",
                        border_radius=RADIUS_FULL,
                        background_color=SURFACE_COLOR,
                        border="1px solid var(--border-subtle)",
                    ),
                    neu_button(
                        "Sign In",
                        variant="secondary",
                        padding="0.45rem 0.95rem",
                        font_size="0.82rem",
                        on_click=AppState.toggle_auth_dialog,
                    ),
                ),
                rx.link(
                    neu_button(
                        rx.hstack(
                            rx.text("Get Started", font_weight="600", font_size="0.82rem"),
                            rx.icon(tag="arrow-right", size=14),
                            spacing="2",
                            align_items="center",
                        ),
                        variant="primary",
                        padding="0.48rem 1.05rem",
                    ),
                    href="/upload",
                    text_decoration="none",
                ),
                spacing="2",
                align_items="center",
                flex_shrink=0,
            ),
            width="100%",
            padding_x="1rem",
            padding_y="0.72rem",
            justify_content="space-between",
            align_items="center",
            position="relative",
        ),
        class_name="landing-navbar",
        width="100%",
    )


def landing_layout(content: rx.Component) -> rx.Component:
    """Full-width Fluid Flux Glass landing layout with 3D ambient orbs."""
    return rx.box(
        flux_background_stage(),
        landing_navbar(),
        rx.box(
            content,
            width="100%",
            max_width="1160px",
            margin="0 auto",
            padding_x="1.5rem",
            padding_bottom="4rem",
            class_name="landing-page-container page-transition",
            key="page-landing",
        ),
        auth_modal(),
        background_color="transparent",
        color=TEXT_COLOR,
        font_family=FONT_SANS,
        min_height="100vh",
        width="100%",
    )


def app_layout(page_title: str, content: rx.Component, max_width: str = "1080px") -> rx.Component:
    """Fluid Flux Glass workspace shell with 3D ambient orbs & collapsible glass sidebar."""
    return rx.box(
        flux_background_stage(),
        # Mobile drawer scrim (<900px)
        rx.box(
            class_name="sidebar-scrim",
            on_click=rx.call_script("window.__closeMobileSidebar?.();"),
        ),
        rx.hstack(
            sidebar(),
            rx.vstack(
                top_status_bar(page_title),
                rx.box(
                    content,
                    width="100%",
                    max_width=max_width,
                    margin="0 auto",
                    padding_x="1.5rem",
                    padding_y="1.5rem",
                    padding_bottom="3rem",
                    class_name="neu-page-container page-transition",
                    key=f"page-{page_title.lower().replace(' ', '-')}",
                ),
                auth_modal(),
                width="100%",
                min_height="100vh",
                spacing="0",
                align_items="stretch",
                flex="1",
                min_width="0",
            ),
            spacing="0",
            width="100%",
            min_height="100vh",
            align_items="stretch",
            class_name="workspace-shell-enter",
        ),
        background_color="transparent",
        color=TEXT_COLOR,
        font_family=FONT_SANS,
        min_height="100vh",
        width="100%",
    )
