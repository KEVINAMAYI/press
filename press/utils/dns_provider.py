# press/press/utils/dns_provider.py

from __future__ import annotations
from abc import ABC, abstractmethod

class DNSProviderError(Exception):
    pass

class DNSProvider(ABC):
    """Abstract base class for DNS Providers."""

    @abstractmethod
    def create_txt(self, zone_id: str, name: str, value: str) -> None:
        """Create a TXT record in the DNS zone."""
        raise NotImplementedError

    @abstractmethod
    def delete_txt(self, zone_id: str, name: str, value: str) -> None:
        """Delete a TXT record in the DNS zone."""
        raise NotImplementedError

    @abstractmethod
    def wait_for_txt(self, zone_id: str, name: str, value: str, timeout: int = 60) -> bool:
        """Wait for a TXT record to propagate."""
        raise NotImplementedError
