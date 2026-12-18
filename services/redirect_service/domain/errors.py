"""Errors for the redirect service."""


class LinkLookupError(Exception):
    """The link service could not be reached or returned an invalid response."""
