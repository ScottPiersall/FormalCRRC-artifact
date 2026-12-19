from typing import List, Tuple

def rear_extract(test_list: List[Tuple]) -> List[int]:
    return [element[1] for element in test_list]

# Test the function
assert rear_extract([(1, 'Rash', 21), (2, 'Varsha', 20), (3, 'Kil', 19)]) == [21, 20, 19]
