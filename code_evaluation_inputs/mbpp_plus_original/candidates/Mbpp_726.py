from typing import Tuple

def multiply_elements(test_tup: Tuple[int, ...]) -> Tuple[int, ...]:
    result = tuple()
    for i in range(len(test_tup) - 1):
        result += (test_tup[i] * test_tup[i+1],)
    return result

# Test the function
assert multiply_elements((1, 5, 7, 8, 10)) == (5, 35, 56, 80)
