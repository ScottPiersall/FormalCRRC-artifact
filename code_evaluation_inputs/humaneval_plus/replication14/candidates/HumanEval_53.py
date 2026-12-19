from typing import Union

def add(x: Union[int, float], y: Union[int, float]) -> Union[int, float]:
    """Add two numbers x and y
    >>> add(2, 3)
    5
    >>> add(5, 7)
    12
    """
    return x + y
