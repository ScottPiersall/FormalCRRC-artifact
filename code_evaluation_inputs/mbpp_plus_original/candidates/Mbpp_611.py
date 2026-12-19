from typing import List

def max_of_nth(test_list: List[List[int]], N: int) -> int:
    if not test_list or not test_list[0]:
        raise ValueError("Input list cannot be empty or contain empty sublists.")

    max_value = float('-inf')
    for row in test_list:
        if len(row) > N:
            max_value = max(max_value, row[N])

    return max_value
