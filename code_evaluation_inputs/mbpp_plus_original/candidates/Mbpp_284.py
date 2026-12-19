from typing import List

def check_element(list1: List[str], element: str) -> bool:
    return all(item == element for item in list1)

# Test the function
assert not check_element(["green", "orange", "black", "white"], 'blue')
