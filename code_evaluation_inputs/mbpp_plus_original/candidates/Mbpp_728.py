from typing import List

def sum_list(lst1: List[int], lst2: List[int]) -> List[int]:
    if len(lst1) != len(lst2):
        raise ValueError("Both lists should have the same length.")

    result = []
    for i in range(len(lst1)):
        result.append(lst1[i] + lst2[i])

    return result

# Test the function
assert sum_list([10, 20, 30], [15, 25, 35]) == [25, 45, 65]
