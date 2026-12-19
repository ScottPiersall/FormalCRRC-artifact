from typing import List

def max_Abs_Diff(arr: List[int]) -> int:
    if not arr:
        return 0

    arr.sort()
    return arr[-1] - arr[0]

# Test the function
assert max_Abs_Diff((2,1,5,3)) == 4
