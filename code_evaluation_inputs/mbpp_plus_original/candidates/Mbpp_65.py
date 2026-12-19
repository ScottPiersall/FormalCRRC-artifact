from typing import List

def recursive_list_sum(data_list: List) -> int:
    total = 0
    for item in data_list:
        if isinstance(item, list):
            total += recursive_list_sum(item)
        else:
            total += item
    return total

# Test the function
assert recursive_list_sum([[1, 2, [3,4],[5,6]]]) == 21
