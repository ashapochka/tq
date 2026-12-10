# Alpha module.


def outer(a, b):
    assert a
    if a and b:
        return a

    def inner(c):
        return c if c else b

    return inner(b)
