from typing import List

def pos_count(l: List[int]) -> int:
    return sum(1 for num in l if num > 0)

# Test the function
assert pos_count([1, -2, 3, -4]) == 2
