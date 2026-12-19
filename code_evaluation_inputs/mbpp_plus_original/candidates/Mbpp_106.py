from typing import List, Tuple
import functools

def add_lists(test_list: List[int], test_tup: Tuple[int, ...]) -> Tuple[int, ...]:
    return tuple(test_tup + test_list)

# Test the function
assert add_lists([5, 6, 7], (9, 10)) == (9, 10, 5, 6, 7)
