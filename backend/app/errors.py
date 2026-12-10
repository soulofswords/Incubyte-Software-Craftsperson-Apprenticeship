"""Domain exceptions. Services raise these; main.py maps them to HTTP responses."""


class DomainError(Exception):
    """Base class for business-rule violations."""

    status_code = 400

    def __init__(self, detail: str):
        super().__init__(detail)
        self.detail = detail


class ConflictError(DomainError):
    status_code = 409


class NotFoundError(DomainError):
    status_code = 404


class ForbiddenError(DomainError):
    status_code = 403


class InvalidCredentialsError(DomainError):
    status_code = 401
