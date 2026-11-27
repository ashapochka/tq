"""The configuration of the repository's own ``src/tq/config.toml``, for tests.

Every expected name, version and tuning value in a test comes from here, never from a
literal, so a change to the file does not break the tests.
"""

from functools import cache

from tq.domain.settings import Settings
from tq.storage.configuration import ConfigurationFile


@cache
def configured_settings() -> Settings:
    """The settings the repository's configuration file holds (read once)."""
    return ConfigurationFile().read()
