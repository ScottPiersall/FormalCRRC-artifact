from typing import List

def first_odd(nums: List[int]) -> int:
    for num in nums:
        if num % 2 != 0:
            return num
    raise ValueError("No odd numbers found in the list.")

# Test the function
assert first_odd([1,3,5]) == 1
