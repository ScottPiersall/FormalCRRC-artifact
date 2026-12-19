from typing import List, Tuple

def get_equal(Input: List[Tuple]) -> bool:
    if not Input:
        return True

    first_tuple_length = len(Input[0])
    for tuple_ in Input[1:]:
        if len(tuple_) != first_tuple_length:
            return False

    return True
