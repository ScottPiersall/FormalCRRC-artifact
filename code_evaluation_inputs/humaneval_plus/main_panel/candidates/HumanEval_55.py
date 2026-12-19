from typing import Optional

def fib(n: int) -> Optional[int]:
    """Return n-th Fibonacci number.
    >>> fib(10)
    55
    >>> fib(1)
    1
    >>> fib(8)
    21
    """

    # Base cases
    if n <= 0:
        return None
    elif n == 1:
        return 1
    elif n == 2:
        return 1

    # Recursive case
    return fib(n - 1) + fib(n - 2)
