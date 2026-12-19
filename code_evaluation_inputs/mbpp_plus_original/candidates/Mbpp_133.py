from typing import List

def sum_negativenum(nums: List[int]) -> int:
    return sum(num for num in nums if num < 0)

# Test the function
assert sum_negativenum([2, 4, -6, -9, 11, -12, 14, -5, 17]) == -32
