"""Domain-level exceptions."""
class ToolkitError(Exception):
    """Base exception for expected toolkit errors."""
class ValidationError(ToolkitError, ValueError):
    """Raised when a supplied value is outside the supported domain."""
