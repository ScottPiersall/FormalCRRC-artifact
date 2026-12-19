from typing import Tuple

def index_multiplication(test_tup1: Tuple, test_tup2: Tuple) -> Tuple:
    assert len(test_tup1) == len(test_tup2), "Both tuples should have the same length."

    result = tuple(map(lambda x, y: x * y, test_tup1, test_tup2))
    return result

# Test the function
assert index_multiplication(((1, 3), (4, 5), (2, 9), (1, 10)),((6, 7), (3, 9), (1, 1), (7, 3))) == ((6, 21), (12, 45), (2, 9), (7, 30))
