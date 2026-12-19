from typing import List

def odd_position(nums: List[int]) -> bool:
    for i, num in enumerate(nums):
        if i % 2 == 1 and num % 2 == 0:
            return False
    return True

# Test the function
assert odd_position([2,1,4,3,6,7,6,3]) == True
