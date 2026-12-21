"""Fluid Flux Glass Flow theme tokens & oval glass component styles for Reflex."""
from typing import Dict, Any

# Primary Palette & Tokens (all resolve dynamically via html[data-theme="dark|light"])
BG_COLOR = "var(--bg)"
SURFACE_COLOR = "var(--surface)"
TEXT_COLOR = "var(--text-primary)"
TEXT_MUTED = "var(--text-secondary)"
TEXT_PRIMARY = "var(--text-primary)"
TEXT_SECONDARY = "var(--text-secondary)"
TEXT_TERTIARY = "var(--text-tertiary)"
TEXT_ON_PRIMARY = "var(--text-on-primary)"
TEXT_ERROR = "var(--text-error)"
TEXT_SUCCESS = "var(--text-success)"
TEXT_WARNING = "var(--text-warning)"
ACCENT_COLOR = "var(--accent)"
ACCENT_HOVER = "var(--accent-hover)"
ACCENT_SUBTLE = "var(--accent-subtle)"
ACCENT_TEXT = "var(--accent-text)"
BORDER_SUBTLE = "var(--border-subtle)"

# Supporting Pastel Palette
SAGE_COLOR = "var(--color-sage)"
SAGE_SUBTLE = "var(--color-sage-subtle)"
SAGE_TEXT = "var(--color-sage-text)"

DUSTY_BLUE_COLOR = "var(--color-dusty-blue)"
DUSTY_BLUE_SUBTLE = "var(--color-dusty-blue-subtle)"
DUSTY_BLUE_TEXT = "var(--color-dusty-blue-text)"

LAVENDER_COLOR = "var(--color-lavender)"
LAVENDER_SUBTLE = "var(--color-lavender-subtle)"
LAVENDER_TEXT = "var(--color-lavender-text)"

SAND_COLOR = "var(--color-sand)"
SAND_SUBTLE = "var(--color-sand-subtle)"
SAND_TEXT = "var(--color-sand-text)"

ROSE_MIST_COLOR = "var(--color-rose-mist)"
ROSE_MIST_SUBTLE = "var(--color-rose-mist-subtle)"
ROSE_MIST_TEXT = "var(--color-rose-mist-text)"

# Glass Shadows
SHADOW_DARK = "var(--shadow-dark)"
SHADOW_LIGHT = "var(--shadow-light)"
SHADOW_RAISED = "var(--shadow-raised)"
SHADOW_RAISED_SM = "var(--shadow-raised-sm)"
SHADOW_INSET = "var(--shadow-inset)"
SHADOW_INSET_DEEP = "var(--shadow-inset-deep)"

# Radii — Buttons & pills strictly use RADIUS_FULL (oval/capsule shape)
RADIUS_SM = "12px"
RADIUS_MD = "18px"
RADIUS_LG = "24px"
RADIUS_XL = "28px"
RADIUS_FULL = "9999px"

# Typography
FONT_SANS = "var(--font-sans)"
FONT_SERIF = "var(--font-serif)"

# Glass Card Styles
CARD_STYLE: Dict[str, Any] = {
    "background": "var(--glass-bg)",
    "backdrop_filter": "var(--glass-blur)",
    "box_shadow": SHADOW_RAISED,
    "border_radius": RADIUS_LG,
    "padding": "1.5rem",
    "border": "1px solid var(--glass-border)",
}

CARD_SM_STYLE: Dict[str, Any] = {
    "background": "var(--glass-bg)",
    "backdrop_filter": "var(--glass-blur)",
    "box_shadow": SHADOW_RAISED_SM,
    "border_radius": RADIUS_MD,
    "padding": "1rem",
    "border": "1px solid var(--glass-border)",
}

INSET_CONTAINER_STYLE: Dict[str, Any] = {
    "background": "var(--glass-sunken)",
    "backdrop_filter": "var(--glass-blur-sm)",
    "box_shadow": SHADOW_INSET,
    "border_radius": RADIUS_MD,
    "padding": "1.25rem",
    "border": "1px solid var(--border-subtle)",
}

# Oval Pill Glass Buttons
PRIMARY_BTN_STYLE: Dict[str, Any] = {
    "background": "var(--btn-primary-bg)",
    "color": ACCENT_TEXT,
    "border_radius": RADIUS_FULL,
    "border": "1px solid var(--btn-primary-border)",
    "font_weight": "600",
    "cursor": "pointer",
    "padding": "0.62rem 1.45rem",
    "box_shadow": "var(--btn-primary-shadow)",
}

SECONDARY_BTN_STYLE: Dict[str, Any] = {
    "background": "var(--btn-glass-bg)",
    "color": TEXT_COLOR,
    "box_shadow": "var(--btn-glass-shadow)",
    "border_radius": RADIUS_FULL,
    "border": "1px solid var(--glass-border)",
    "font_weight": "500",
    "cursor": "pointer",
    "padding": "0.6rem 1.35rem",
    "backdrop_filter": "var(--glass-blur-sm)",
}

INPUT_STYLE: Dict[str, Any] = {
    "background": "var(--glass-sunken)",
    "box_shadow": SHADOW_INSET,
    "color": TEXT_COLOR,
    "border_radius": RADIUS_FULL,
    "border": "1px solid var(--border-subtle)",
    "padding": "0.65rem 1.15rem",
    "outline": "none",
}

STATUS_PILL_STYLE: Dict[str, Any] = {
    "background": "var(--glass-bg)",
    "box_shadow": SHADOW_RAISED_SM,
    "border_radius": RADIUS_FULL,
    "padding": "0.3rem 0.85rem",
    "border": "1px solid var(--glass-border)",
    "display": "inline-flex",
    "align_items": "center",
    "gap": "0.45rem",
    "backdrop_filter": "var(--glass-blur-sm)",
}
