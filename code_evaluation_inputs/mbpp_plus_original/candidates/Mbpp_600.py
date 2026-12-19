from typing import Union

def is_Even(n: Union[int, float]) -> bool:
    if isinstance(n, (int, float)) and n % 2 == 0:
        return True
    else:
        return False

# Assertion for testing
assert is_Even(1) == False
