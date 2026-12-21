"""The rule library: astrology rules stored as data, and the code that checks them.

A rule is "if the chart has this, it points that way", with a weight, a source
and an approval status. Rules are data (library.json), not code, so an
astrologer can read, change and approve them without touching the program.
"""

from .engine import area_view, evaluate, get_rule, library, library_version, render

__all__ = ["area_view", "evaluate", "get_rule", "library", "library_version", "render"]
