from typing import List

def sum_even_and_even_index(arr: List[int]):
    total = 0
    for i, num in enumerate(arr):
        if num % 2 == 0 and i % 2 == 0:
            total += num
    return total

# Test the function
assert sum_even_and_even_index([5, 6, 12, 1, 18, 8]) == 30
