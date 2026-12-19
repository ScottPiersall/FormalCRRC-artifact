from typing import Tuple

def check_none(test_tup: Tuple) -> bool:
    for element in test_tup:
        if element is None:
            return True
    return False
