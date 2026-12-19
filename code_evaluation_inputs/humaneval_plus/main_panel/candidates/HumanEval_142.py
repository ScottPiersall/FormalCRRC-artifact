from typing import List

def sum_squares(lst: List[int]) -> int:
    result = 0
    for i, num in enumerate(lst):
        if i % 3 == 0:
            result += num ** 2
        elif i % 3 == 0 and i % 4 == 0:
            result += num ** 3
    return result
