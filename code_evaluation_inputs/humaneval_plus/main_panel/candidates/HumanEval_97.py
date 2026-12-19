from typing import Union

def multiply(a: Union[int, float], b: Union[int, float]) -> int:
    """
    This function takes two numbers and returns the product of their unit digits.
    Assume the input is always valid.
    Examples:
    multiply(148, 412) should return 16.
    multiply(19, 28) should return 72.
    multiply(2020, 1851) should return 0.
    multiply(14,-15) should return 20.
    """
    # Extract the unit digits
    a_unit = abs(a) % 10
    b_unit = abs(b) % 10

    # Return the product of the unit digits
    return a_unit * b_unit
