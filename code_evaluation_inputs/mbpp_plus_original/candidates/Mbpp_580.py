from typing import Union, Tuple, Iterable

def extract_even(test_tuple: Union[Tuple, Iterable]) -> Tuple:
    def _extract_even(element):
        if isinstance(element, (int, float)):
            return element if element % 2 == 0 else None
        elif isinstance(element, (tuple, list)):
            return tuple(filter(_extract_even, element))
        else:
            return element

    return tuple(filter(_extract_even, test_tuple))

# Test the function
assert extract_even((4, 5, (7, 6, (2, 4)), 6, 8)) == (4, (6, (2, 4)), 6, 8)
