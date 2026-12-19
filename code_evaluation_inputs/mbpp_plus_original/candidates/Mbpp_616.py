from typing import Tuple

def tuple_modulo(test_tup1: Tuple[int], test_tup2: Tuple[int]) -> Tuple[int]:
    if len(test_tup1) != len(test_tup2):
        raise ValueError("Both tuples must have the same length.")

    result = tuple(i % j for i, j in zip(test_tup1, test_tup2))
    return result
