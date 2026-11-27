"""Domain layer: whole numbers of any length to and from decimal digits.

Python refuses to turn more than about 4300 digits into an integer, or an integer that large
into text (``int`` and ``str`` raise ``ValueError``). A task ID typed with thousands of digits
must still be read and named, so these functions work in pieces that stay below that limit.
The limit is a setting of the whole process (``sys.set_int_max_str_digits``), which tq
should not change for everything else running in it; arithmetic is not limited, so pieces
always work.
"""

_PIECE_DIGITS = 1000
"""How many digits are converted at once: well below Python's limit."""

_PIECE = 10**_PIECE_DIGITS


def int_from_digits(digits: str) -> int:
    """Read a number from its decimal digits, however many there are.

    Args:
        digits: Only the characters 0 to 9. The caller checks that; ``int`` would also
            accept signs, spaces and underscores in a piece.

    Returns:
        The number. Leading zeros do not change it.
    """
    number = 0
    for start in range(0, len(digits), _PIECE_DIGITS):
        piece = digits[start : start + _PIECE_DIGITS]
        number = number * 10 ** len(piece) + int(piece)
    return number


def digits_of(number: int) -> str:
    """Write a non-negative number in decimal, without leading zeros, however large it is.

    Args:
        number: The number, zero or more.

    Returns:
        Its decimal digits.
    """
    pieces: list[str] = []
    while number >= _PIECE:
        number, rest = divmod(number, _PIECE)
        pieces.append(f"{rest:0{_PIECE_DIGITS}d}")
    pieces.append(str(number))
    return "".join(reversed(pieces))
