"""The official brandbook palette, applied to the terminal interface.

Source of truth: https://sergeyromanenko.com/about/brandbook/

The brandbook describes a light-only identity built on warm paper, natural
beige, earthy tones, terracotta, olive and restrained ochre. This module holds
every colour once, so screens never hardcode hex values. ``styles/brandbook.tcss``
declares the same tokens for the Textual CSS engine.

Typography roles in the brandbook (Instrument Serif, Inter, IBM Plex Mono) are
owned by the terminal emulator. Where the roles matter, this application uses
weight, italics and alignment instead: monospace for SQL, counts and metadata,
regular text for interface labels.
"""

from __future__ import annotations

from rich.syntax import Syntax
from rich.text import Text
from textual.theme import Theme

PAPER = "#f3f0eb"
SURFACE = "#faf7f2"
CARD = "#fffefd"
INK = "#302d29"
INK_DEEP = "#24211e"
MUTED = "#655d51"
LABEL = "#726857"
LINE = "#e4dcce"
RULE = "#cfc3ae"
TERRACOTTA = "#9a5b3c"
OLIVE = "#5f6647"
OCHRE = "#a8863c"
STONE = "#b8a994"
HOVER_WASH = "#f1ebe1"
ACCENT_FOREGROUND = "#fffaf5"

BRAND_THEME_NAME = "brandbook"

BRAND_THEME = Theme(
    name=BRAND_THEME_NAME,
    primary=TERRACOTTA,
    secondary=OLIVE,
    accent=TERRACOTTA,
    warning=OCHRE,
    error=TERRACOTTA,
    success=OLIVE,
    foreground=INK,
    background=PAPER,
    surface=SURFACE,
    panel=SURFACE,
    boost=PAPER,
    dark=False,
    variables={
        "paper": PAPER,
        "surface-card": CARD,
        "ink": INK,
        "ink-deep": INK_DEEP,
        "muted": MUTED,
        "label": LABEL,
        "line": LINE,
        "rule": RULE,
        "terracotta": TERRACOTTA,
        "olive": OLIVE,
        "ochre": OCHRE,
        "stone": STONE,
        "hover-wash": HOVER_WASH,
        "accent-fg": ACCENT_FOREGROUND,
        "footer-key-foreground": TERRACOTTA,
        "footer-description-foreground": MUTED,
        "block-cursor-foreground": ACCENT_FOREGROUND,
        "block-cursor-background": TERRACOTTA,
        "block-cursor-text-style": "none",
        "input-selection-background": "#9a5b3c 35%",
    },
)


def heading(text: str) -> Text:
    """A screen or section title."""
    return Text(text, style=f"bold {INK}")


def muted(text: str) -> Text:
    """Secondary prose and descriptions."""
    return Text(text, style=MUTED)


def label(text: str) -> Text:
    """Low-emphasis captions and metadata. The brandbook sets labels in italic."""
    return Text(text, style=f"italic {LABEL}")


def meta(text: str) -> Text:
    """Counts, versions and other measurement-style metadata."""
    return Text(text, style=LABEL)


def accent(text: str) -> Text:
    """The single terracotta emphasis of a composition."""
    return Text(text, style=f"bold {TERRACOTTA}")


def marker(text: str) -> Text:
    """A quiet olive marker for a supporting heading."""
    return Text(text, style=f"bold {OLIVE}")


def sql(text: str, background: str = CARD) -> Syntax:
    """SQL source with a light syntax theme that suits warm paper."""
    return Syntax(text, "sql", theme="friendly", background_color=background, word_wrap=True)
