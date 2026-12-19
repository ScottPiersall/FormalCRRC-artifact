def is_undulating(n):
    """
    Checks whether the given number is undulating or not.
    
    A number is undulating if it has a pattern of increasing and decreasing digits.
    
    Parameters:
    n (int): The number to check.
    
    Returns:
    bool: True if the number is undulating, False otherwise.
    """
    # Convert the number to a string to easily access each digit
    str_n = str(n)
    
    # If the number has less than 3 digits, it cannot be undulating
    if len(str_n) < 3:
        return False
    
    # Initialize a flag to track whether the number is undulating
    is_undulating = False
    
    # Iterate over the digits in the number
    for i in range(1, len(str_n) - 1):
        # If the current digit is greater than the previous digit and less than the next digit, the number is undulating
        if str_n[i] > str_n[i - 1] and str_n[i] < str_n[i + 1]:
            is_undulating = True
        # If the current digit is less than the previous digit and greater than the next digit, the number is undulating
        elif str_n[i] < str_n[i - 1] and str_n[i] > str_n[i + 1]:
            is_undulating = True
        # If the number is already known to be undulating, we can stop checking
        if is_undulating:
            break
    
    # Return whether the number is undulating
    return is_undulating

# Test the function
assert is_undulating(1212121)
