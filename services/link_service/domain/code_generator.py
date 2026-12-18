"""Short code generation port and random implementation."""

import secrets
from abc import ABC, abstractmethod

# No 0, 1, i, l or o to avoid reading mistakes.
ALPHABET = "23456789abcdefghjkmnpqrstuvwxyz"


class CodeGenerator(ABC):
    """Port: produce a new short code."""

    @abstractmethod
    def generate(self) -> str:
        """Return a candidate code."""


class RandomCodeGenerator(CodeGenerator):
    """Cryptographically random, URL-safe codes."""

    def __init__(self, length: int = 7) -> None:
        if length < 3:
            raise ValueError("Code length must be at least 3.")
        self._length = length

    def generate(self) -> str:
        return "".join(secrets.choice(ALPHABET) for _ in range(self._length))
