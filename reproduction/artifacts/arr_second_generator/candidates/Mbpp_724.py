def power_base_sum(base, power):
    """
    This function calculates the sum of all digits of the base to the specified power.

    Args:
        base (int): The base number.
        power (int): The power to which the base is raised.

    Returns:
        int: The sum of all digits of the base to the specified power.
    """
    # Calculate the base to the specified power
    result = base ** power
    
    # Convert the result to a string to easily iterate over each digit
    str_result = str(result)
    
    # Initialize a variable to store the sum of the digits
    digit_sum = 0
    
    # Iterate over each character (digit) in the string
    for digit in str_result:
        # Add the integer value of the digit to the sum
        digit_sum += int(digit)
    
    # Return the sum of the digits
    return digit_sum

# Test the function
assert power_base_sum(2, 100) == 115
