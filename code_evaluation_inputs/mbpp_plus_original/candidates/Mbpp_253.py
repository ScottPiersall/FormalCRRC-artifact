from typing import List

def count_integer(list1: List[str]) -> int:
    return sum(map(lambda x: x.isdigit(), list1))

# Test the function
assert count_integer([1,2,'abc',1.2]) == 2
