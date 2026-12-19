def return_sum(d):
    """
    This function calculates the sum of all items in a given dictionary.
    
    Args:
        d (dict): A dictionary containing key-value pairs.
    
    Returns:
        int: The sum of all values in the dictionary.
    
    Raises:
        TypeError: If the input is not a dictionary.
    """
    if not isinstance(d, dict):
        raise TypeError("Input must be a dictionary.")
    
    return sum(d.values())

# Test the function
assert return_sum({'a': 100, 'b':200, 'c':300}) == 600
