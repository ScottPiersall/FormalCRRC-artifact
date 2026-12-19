from typing import TypeVar, Callable

T = TypeVar('T')

def my_reduce(func: Callable[[T, T], T], iterable: list[T], initial: T) -> T:
    """ Perform a reduction on the given iterable using the provided function and initial value.
    """
    accumulator = initial
    for element in iterable:
        accumulator = func(accumulator, element)
    return accumulator

def strlen(string: str) -> int:
    """ Return length of given string
    >>> strlen('')
    0
    >>> strlen('abc')
    3
    """
    return my_reduce(lambda a, b: a + len(b), list(string), 0)
