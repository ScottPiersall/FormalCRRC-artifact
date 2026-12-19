from typing import List

def rotate_right(l: List[int], m: int) -> List[int]:
    if not l or m < 0 or len(l) < m:
        raise ValueError("Invalid arguments")

    return l[-m:] + l[:-m]

# Test the function
assert rotate_right([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 3) == [8, 9, 10, 1, 2, 3, 4, 5, 6, 7]
