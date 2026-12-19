from typing import List

def count_list(input_list: List) -> int:
    return len(input_list)

# Test the function
assert count_list([[1, 3], [5, 7], [9, 11], [13, 15, 17]]) == 4
