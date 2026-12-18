"""Link resolver port."""

from abc import ABC, abstractmethod
from typing import Optional


class LinkResolver(ABC):
    """Port: find the target URL for a short code."""

    @abstractmethod
    def resolve(self, code: str) -> Optional[str]:
        """Return the target URL, or None when the code does not exist.

        Raise LinkLookupError when the lookup cannot be completed.
        """
