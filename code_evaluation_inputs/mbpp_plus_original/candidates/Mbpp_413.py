from typing import List, Tuple

def extract_nth_element(list1: List[Tuple[str, int, int]], n: int) -> List[str]:
    if not list1 or n < 0:
        return []

    return [item[0] for item in list1 if n >= 0 and len(list1) > n >= 0]

# Test the function
assert extract_nth_element([('Greyson Fulton', 98, 99), ('Brady Kent', 97, 96), ('Wyatt Knott', 91, 94), ('Beau Turnbull', 94, 98)], 0) == ['Greyson Fulton', 'Brady Kent', 'Wyatt Knott', 'Beau Turnbull']
