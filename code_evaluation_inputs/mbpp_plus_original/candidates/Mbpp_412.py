from typing import List

def remove_odd(l: List[int]) -> List[int]:
    return [num for num in l if num % 2 == 0]

# Test the function
assert remove_odd([1,2,3]) == [2]
