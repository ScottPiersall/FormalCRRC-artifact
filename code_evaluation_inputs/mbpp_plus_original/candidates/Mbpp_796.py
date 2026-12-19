from typing import Dict

def return_sum(d: Dict[str, int]) -> int:
    total = 0
    for item in d.values():
        total += item
    return total

# Test the function
assert return_sum({'a': 100, 'b':200, 'c':300}) == 600
