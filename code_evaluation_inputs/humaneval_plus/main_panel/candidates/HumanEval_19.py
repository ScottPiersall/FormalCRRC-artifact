from typing import List
from collections import OrderedDict

def sort_numbers(numbers: str) -> str:
    """ Input is a space-delimited string of numberals from 'zero' to 'nine'.
    Valid choices are 'zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight' and 'nine'.
    Return the string with numbers sorted from smallest to largest
    >>> sort_numbers('three one five')
    'one three five'
    """

    # Create an OrderedDict to store the numbers and their positions
    number_dict = OrderedDict((k, v) for v, k in enumerate(('zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine')))

    # Split the input string into a list of numbers
    numbers_list = numbers.split()

    # Sort the list using the OrderedDict as a key function
    sorted_numbers = sorted(numbers_list, key=lambda x: number_dict[x])

    # Join the sorted list back into a string and return it
    return ' '.join(sorted_numbers)
