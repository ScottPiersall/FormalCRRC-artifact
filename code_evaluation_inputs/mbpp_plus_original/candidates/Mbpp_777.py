from typing import List

def find_sum(arr: List[int]) -> int:
    unique_elements = set(arr)
    sum_of_unique_elements = sum(unique_elements)
    return sum_of_unique_elements

assert find_sum([1,2,3,1,1,4,5,6]) == 21
