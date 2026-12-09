"""SQL Introduction Sandbox — an offline terminal SQL playground.

The package keeps database access, bundled example discovery and configuration
free of Textual imports so that they can be tested without launching the UI.
"""

from __future__ import annotations

__version__ = "1.0.0"

APP_NAME = "SQL Introduction Sandbox"
DATABASE_NAME = "Players"

__all__ = ["APP_NAME", "DATABASE_NAME", "__version__"]
