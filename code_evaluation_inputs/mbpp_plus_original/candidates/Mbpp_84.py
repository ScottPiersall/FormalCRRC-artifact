from typing import List

def sequence(n: int) -> int:
    sequence_list = [0, 1]

    if n <= 1:
        return sequence_list[n]

    for _ in range(2, n):
        sequence_list.append((sequence_list[-1] + sequence_list[-2]) % 10)

    return sequence_list[n]

# Test the function
assert sequence(10) == 6
