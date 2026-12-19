from typing import List

def Find_Min_Length(lst: List[List[any]]) -> int:
    if not lst:
        return 0

    return min(map(len, lst))

# Test the function
assert Find_Min_Length([[1],[1,2]]) == 1
