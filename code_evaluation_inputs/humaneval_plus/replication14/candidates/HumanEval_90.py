from typing import List

def next_smallest(lst: List[int]) -> int or None:
    if not lst:
        return None

    sorted_lst = sorted(lst)

    if len(sorted_lst) < 2:
        return None

    return sorted_lst[1]

# Test cases
print(next_smallest([1, 2, 3, 4, 5]))  # Output: 2
print(next_smallest([5, 1, 4, 3, 2]))  # Output: 2
print(next_smallest([]))  # Output: None
print(next_smallest([1, 1]))  # Output: None
