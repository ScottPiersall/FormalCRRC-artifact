from typing import Tuple

def add_pairwise(test_tup: Tuple[int, ...]) -> Tuple[int, ...]:
    if not test_tup:
        return tuple()

    result = [test_tup[0]]
    for i in range(1, len(test_tup)):
        result.append(result[-1] + test_tup[i])

    return tuple(result)

# Test the function
assert add_pairwise((1, 5, 7, 8, 10)) == (6, 12, 15, 18)
