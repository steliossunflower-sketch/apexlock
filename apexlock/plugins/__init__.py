"""
ApexLock domain plugins.
"""

from apexlock.plugins.base import Plugin
from apexlock.plugins.pii_plugin import PIIPlugin
from apexlock.plugins.date_regex_plugin import DateRegexPlugin

__all__ = ["Plugin", "PIIPlugin", "DateRegexPlugin"]

try:
    from apexlock.plugins.math_plugin import MathPlugin
    __all__ = list(__all__) + ["MathPlugin"]
except ImportError:
    pass
