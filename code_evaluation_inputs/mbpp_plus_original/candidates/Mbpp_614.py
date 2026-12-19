from typing import Tuple

def cummulative_sum(test_list: list[Tuple[int, ...]]) -> int:
    total = 0
    for sub_tuple in test_list:
        for num in sub_tuple:
            total += num
    return total

# Test the function
assert cummulative_sum([(1, 3), (5, 6, 7), (2, 6)]) == 30
