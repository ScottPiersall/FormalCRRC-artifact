from typing import List

def merge_sorted_list(num1: List[int], num2: List[int], num3: List[int]) -> List[int]:
    merged_list = num1 + num2 + num3
    return sorted(merged_list)

# Test the function
assert merge_sorted_list([25, 24, 15, 4, 5, 29, 110], [19, 20, 11, 56, 25, 233, 154], [24, 26, 54, 48]) == [4, 5, 11, 15, 19, 20, 24, 24, 25, 25, 26, 29, 48, 54, 56, 110, 154, 233]
