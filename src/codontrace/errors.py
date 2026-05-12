"""Explicit public exception types for CodonTrace."""

from __future__ import annotations


class CodonTraceError(Exception):
    """Base class for all CodonTrace public API errors."""


class ConfigurationError(CodonTraceError, ValueError):
    """Raised when a user-provided configuration is invalid."""


class PlacementError(CodonTraceError, ValueError):
    """Raised when agents or world objects cannot be placed safely."""


class UnsupportedActionError(CodonTraceError, ValueError):
    """Raised when an action name is unsupported by the selected registry."""


class InsufficientATPError(CodonTraceError, ValueError):
    """Raised when an ATP operation cannot be paid for."""


class ReplayError(CodonTraceError, ValueError):
    """Raised when replay/export data cannot be restored safely."""


class PluginError(CodonTraceError, ValueError):
    """Raised when plugin discovery or plugin registration fails."""
