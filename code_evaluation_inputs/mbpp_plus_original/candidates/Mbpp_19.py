from typing import List

def test_duplicate(arraynums: List[int]) -> bool:
    if len(arraynums) == len(set(arraynums)):
        return False
    else:
        return True

# Test the function
assert test_duplicate([1,2,3,4,5]) == False
assert test_duplicate([1,2,2,4,5]) == True
