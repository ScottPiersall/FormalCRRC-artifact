def check_monthnumb_number(monthnum2):
    """
    This function checks whether the given month number contains 31 days or not.

    Args:
        monthnum2 (int): The month number to be checked.

    Returns:
        bool: True if the month contains 31 days, False otherwise.
    """
    # Define a list of months that have 31 days
    months_with_31_days = [1, 3, 5, 7, 8, 10, 12]
    
    # Check if the given month number is in the list of months with 31 days
    return monthnum2 in months_with_31_days

# Test the function
assert check_monthnumb_number(5) == True
assert check_monthnumb_number(2) == False
