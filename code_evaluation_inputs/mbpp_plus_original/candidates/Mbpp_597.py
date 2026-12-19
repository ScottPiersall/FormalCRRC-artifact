from typing import List

def find_kth(arr1: List[int], arr2: List[int], k: int) -> int:
    merged_arr = sorted(arr1 + arr2)
    return merged_arr[k - 1]

# Test the function
assert find_kth([2, 3, 6, 7, 9], [1, 4, 8, 10], 5) == 6
