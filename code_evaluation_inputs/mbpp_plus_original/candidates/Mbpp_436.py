from typing import List

def neg_nos(list1: List[int]) -> List[int]:
    return [num for num in list1 if num < 0]

# Test the function
assert neg_nos([-1,4,5,-6]) == [-1,-6]
