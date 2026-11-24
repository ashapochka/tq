"""The ``tq`` package: a minimalist command-line task tracker.

Layers, from the outside in: ``cli`` (presentation), ``service``
(application), ``domain`` (pure rules) and ``storage`` (persistence). See the
"Architecture" section of the README for the dependency rules.
"""

COMMAND_NAME = "tq"
"""The name of the command, used for the entry point and in user messages."""
