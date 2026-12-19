from typing import Union

def choose_num(x: Union[int, float], y: Union[int, float]) -> Union[int, float]:
    """This function takes two positive numbers x and y and returns the
    biggest even integer number that is in the range [x, y] inclusive. If
    there's no such number, then the function should return -1.

    For example:
    choose_num(12, 15) = 14
    choose_num(13, 12) = -1
    """

    # Check if x and y are positive numbers
    if not (isinstance(x, (int, float)) and x > 0 and isinstance(y, (int, float)) and y > 0):
        raise ValueError("Both x and y must be positive numbers.")

    # Find the biggest even number in the range [x, y]
    biggest_even = x - (x % 2)
    if biggest_even < y:
        if y % 2 == 0:
            biggest_even = y
        else:
            biggest_even += 2

    # Return the biggest even number or -1 if there's no such number
    return biggest_even if biggest_even <= y else -1
