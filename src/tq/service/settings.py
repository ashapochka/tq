"""Application layer: the settings every command runs with."""

from tq.domain.settings import Settings
from tq.storage.configuration import ConfigurationFile


def load_settings() -> Settings:
    """Read tq's configuration file.

    Returns:
        The settings the file holds.

    Raises:
        ConfigurationError: If the file is missing, unreadable, not TOML, or lacks a valid
            value.
    """
    return ConfigurationFile().read()
