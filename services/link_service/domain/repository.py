"""Repository port for short links."""

from abc import ABC, abstractmethod
from typing import Optional

from .models import ShortLink


class LinkRepository(ABC):
    """Storage port. Implementations must raise AliasTakenError on duplicate codes."""

    @abstractmethod
    def add(self, link: ShortLink) -> None:
        """Store a new link."""

    @abstractmethod
    def get(self, code: str) -> Optional[ShortLink]:
        """Return the link for a code, or None when it does not exist."""

    @abstractmethod
    def exists(self, code: str) -> bool:
        """Return True when the code is already used."""

    @abstractmethod
    def close(self) -> None:
        """Release storage resources."""
