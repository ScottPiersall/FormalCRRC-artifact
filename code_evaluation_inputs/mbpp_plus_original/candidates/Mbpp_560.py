from typing import Tuple

def union_elements(test_tup1: Tuple, test_tup2: Tuple) -> Tuple:
    union_set = set(test_tup1) | set(test_tup2)
    return sorted(union_set)

# Test the function
assert union_elements((3, 4, 5, 6), (5, 7, 4, 10)) == (3, 4, 5, 6, 7, 10)
