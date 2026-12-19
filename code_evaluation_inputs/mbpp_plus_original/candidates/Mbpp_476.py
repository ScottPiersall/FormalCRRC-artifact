from typing import List
import functools

def big_sum(nums: List[int]) -> int:
    max_num, min_num = functools.reduce(lambda a, b: (max(a[0], b[0]), min(a[1], b[1])), enumerate(nums), (max(nums), min(nums)))
    return max_num + min_num

# Test case
assert big_sum([1,2,3]) == 4
