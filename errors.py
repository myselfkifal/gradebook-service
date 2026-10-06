"""Custom exception classes for gradebook-service."""


class GradebookError(Exception):
    """Base exception class for gradebook service errors."""


class ValidationError(GradebookError):
    """Raised when request input validation fails."""


class NotFoundError(GradebookError):
    """Raised when a requested resource is not found."""


class ConflictError(GradebookError):
    """Raised when an entity with the given ID already exists."""
