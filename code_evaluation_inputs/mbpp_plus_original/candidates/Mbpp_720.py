from typing import Tuple, Dict

def add_dict_to_tuple(test_tup: Tuple, test_dict: Dict) -> Tuple:
    return test_tup + tuple(test_dict.items())

# Test the function
assert add_dict_to_tuple((4, 5, 6), {"MSAM" : 1, "is" : 2, "best" : 3}) == (4, 5, 6, ('MSAM', 1), ('is', 2), ('best', 3))
