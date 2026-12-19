from typing import List

def pluck(arr: List[int]) -> List[int]:
    even_values = [(val, idx) for idx, val in enumerate(arr) if val % 2 == 0]

    if not even_values:
        return []

    smallest_value, smallest_index = min(even_values)
    return [smallest_value, smallest_index]
