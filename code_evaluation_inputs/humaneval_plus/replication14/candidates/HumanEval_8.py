from typing import List, Tuple

def sum_product(numbers: List[int]) -> Tuple[int, int]:
    """ For a given list of integers, return a tuple consisting of a sum and a product of all the integers in a list.
    Empty sum should be equal to 0 and empty product should be equal to 1.
    """
    if not numbers:
        return (0, 1)

    sum_val = 0
    product_val = 1

    for number in numbers:
        sum_val += number
        product_val *= number

    return (sum_val, product_val)
