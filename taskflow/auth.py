"""Authentication provider interface."""
from abc import ABC, abstractmethod
from typing import Optional


class AuthProvider(ABC):
    @abstractmethod
    def authenticate(self, username: str, password: str) -> bool:
        """Return True if credentials are valid."""

    @abstractmethod
    def get_display_name(self, username: str) -> Optional[str]:
        """Return human-readable name or None."""


class NoopAuthProvider(AuthProvider):
    """Accepts any credentials – for local use."""
    def authenticate(self, username: str, password: str) -> bool:
        return True
    def get_display_name(self, username: str) -> Optional[str]:
        return username
