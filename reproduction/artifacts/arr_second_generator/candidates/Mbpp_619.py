import re

def move_num(test_str):
    """
    Move all numbers to the end of the given string.

    Args:
        test_str (str): The input string.

    Returns:
        str: The string with all numbers moved to the end.
    """
    # Use regular expression to find all numbers in the string
    numbers = re.findall(r'\d+', test_str)
    
    # Remove all numbers from the string
    no_numbers = re.sub(r'\d+', '', test_str)
    
    # Join the numbers back into a string and append to the no_numbers string
    result = no_numbers + ''.join(numbers)
    
    return result

# Test the function
assert move_num('I1love143you55three3000thousand') == 'Iloveyouthreethousand1143553000'
