from typing import List

def overlapping(list1: List[int], list2: List[int]) -> bool:
    return any(element in list2 for element in list1)

# Test the function
assert overlapping([1, 2, 3, 4, 5], [6, 7, 8, 9]) == False
assert overlapping([1, 2, 3, 4, 5], [1, 6, 7, 8, 9]) == True
