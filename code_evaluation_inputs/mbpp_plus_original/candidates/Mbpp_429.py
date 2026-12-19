from typing import Tuple

def and_tuples(test_tup1: Tuple[int], test_tup2: Tuple[int]) -> Tuple[int]:
    result = [i[0] if (i[1] == i[0]) else i[1] for i in zip(test_tup1, test_tup2)]
    return tuple(result)

# Test the function
assert and_tuples((10, 4, 6, 9), (5, 2, 3, 3)) == (0, 0, 2, 1)
