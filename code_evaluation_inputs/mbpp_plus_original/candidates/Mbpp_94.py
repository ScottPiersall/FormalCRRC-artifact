from typing import List, Tuple

def index_minimum(test_list: List[Tuple[str, int]]) -> str:
    if not test_list:
        raise ValueError("List cannot be empty")

    min_value = min(test_list, key=lambda x: x[1])
    return min_value[0]

# Test the function
test_list = [('Rash', 143), ('Manjeet', 200), ('Varsha', 100)]
assert index_minimum(test_list) == 'Varsha'
