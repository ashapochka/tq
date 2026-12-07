"""A notebook text for the tests of ``review_notebook`` and the review diff's notebook cases."""

import json

MARK = "[output] display_data image/png omitted (5000 bytes)"


def notebook(source: str = "x = 1") -> str:
    """A notebook with one code cell whose output is an image/png of 5000 'A' characters."""
    cell = {
        "cell_type": "code",
        "execution_count": 3,
        "metadata": {},
        "source": [source],
        "outputs": [
            {
                "output_type": "display_data",
                "data": {"image/png": "A" * 5000, "text/plain": ["<Figure>"]},
                "metadata": {},
            }
        ],
    }
    return json.dumps({"cells": [cell], "metadata": {}, "nbformat": 4, "nbformat_minor": 5})
