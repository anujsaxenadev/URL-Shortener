"""Business errors for the link service."""


class DomainError(Exception):
    """Base class for business rule violations."""


class InvalidUrlError(DomainError):
    """The submitted URL is not valid."""


class InvalidAliasError(DomainError):
    """The requested alias does not follow the alias rules."""


class AliasTakenError(DomainError):
    """The code or alias is already used by another link."""


class LinkNotFoundError(DomainError):
    """No link exists for the requested code."""


class CodeGenerationError(DomainError):
    """No unique code could be allocated."""
