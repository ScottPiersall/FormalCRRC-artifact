from typing import List

def even_position(nums: List[int]) -> bool:
    for i, num in enumerate(nums):
        if i % 2 == 0 and num % 2 != 0:
            return False
    return True

# Test case
assert even_position([3,2,1]) == False
