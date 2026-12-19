from typing import List

def Extract(lst: List[List[any]]) -> List[any]:
    return [sublist[0] for sublist in lst]

# Test the function
assert Extract([[1, 2], [3, 4, 5], [6, 7, 8, 9]]) == [1, 3, 6]
