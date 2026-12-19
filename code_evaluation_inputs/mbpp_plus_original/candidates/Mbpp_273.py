from typing import Tuple

def substract_elements(test_tup1: Tuple, test_tup2: Tuple) -> Tuple:
    assert len(test_tup1) == len(test_tup2), "Both tuples must have the same length."
    result = tuple(x1 - x2 for x1, x2 in zip(test_tup1, test_tup2))
    assert all(isinstance(x, (int, float)) for x in result), "All elements in the tuples must be numbers."
    return result
