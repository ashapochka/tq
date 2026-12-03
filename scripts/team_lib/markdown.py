"""Text that a notebook shows rendered as Markdown."""


class Markdown:
    """Text a notebook shows rendered as Markdown; its plain form is the same text."""

    def __init__(self, lines: list[str]) -> None:
        self.text = "\n".join(lines)

    def _repr_markdown_(self) -> str:
        """Return the text; Jupyter calls this to render the object."""
        return self.text

    def __repr__(self) -> str:
        return self.text
