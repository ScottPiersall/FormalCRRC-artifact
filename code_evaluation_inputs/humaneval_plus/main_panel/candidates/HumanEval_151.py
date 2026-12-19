from typing import List

def double_the_difference(lst: List[int]) -> int:
    squares = sum(i**2 for i in lst if i > 0 and i % 2 != 0)
    return 2 * squares if squares else 0
