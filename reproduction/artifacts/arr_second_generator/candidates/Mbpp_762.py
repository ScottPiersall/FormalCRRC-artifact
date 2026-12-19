def check_monthnumber_number(monthnum):
    """
    This function checks whether the given month number contains 30 days or not.
    
    Parameters:
    monthnum (int): The month number from 1 to 12.
    
    Returns:
    bool: True if the month contains 30 days, False otherwise.
    """
    # Define a list of months that have 30 days
    months_with_30_days = [4, 6, 9, 11]
    
    # Check if the given month number is in the list of months with 30 days
    return monthnum in months_with_30_days

# Test the function
assert check_monthnumber_number(6) == True
assert check_monthnumber_number(5) == False
assert check_monthnumber_number(12) == True
