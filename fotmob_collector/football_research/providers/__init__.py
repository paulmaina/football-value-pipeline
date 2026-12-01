"""Provider registry and implementations."""

from .base import DiscoveryUnavailableError, ResearchProvider
from .fotmob import FotMobProvider

__all__ = [
    "DiscoveryUnavailableError",
    "FotMobProvider",
    "ResearchProvider",
    "get_provider",
]


def get_provider(name: str, http_client, config) -> ResearchProvider:
    """Instantiate a registered research provider by name."""
    normalized = name.strip().lower()
    if normalized == "fotmob":
        return FotMobProvider(http_client=http_client, config=config)
    raise ValueError(f"Unsupported provider: {name!r}. Available providers: fotmob")
