from typing import List
import functools

def smallest_num(xs: List[int]) -> int:
    return functools.reduce(min, xs)

# Test the function
assert smallest_num([10, 20, 1, 45, 99]) == 1
