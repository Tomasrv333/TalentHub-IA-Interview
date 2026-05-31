"""Domain exceptions — no external dependencies allowed in Core."""


class DomainException(Exception):
    """Base class for all domain exceptions."""


class NotFoundException(DomainException):
    pass


class ConflictException(DomainException):
    pass


class ValidationException(DomainException):
    pass


class ForbiddenException(DomainException):
    pass


class UnauthorizedException(DomainException):
    pass


class ExternalServiceException(DomainException):
    def __init__(self, service: str, message: str) -> None:
        super().__init__(f"[{service}] {message}")
        self.service = service
