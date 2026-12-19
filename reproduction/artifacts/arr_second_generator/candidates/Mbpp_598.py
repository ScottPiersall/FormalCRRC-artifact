def armstrong_number(number):
    """
    Checks whether the given number is an Armstrong number or not.

    An Armstrong number is a number that is equal to the sum of cubes of its digits.
    For example, 371 is an Armstrong number since 3**3 + 7**3 + 1**3 = 371.

    Args:
        number (int): The number to check.

    Returns:
        bool: True if the number is an Armstrong number, False otherwise.
    """
    # Convert the number to a string to easily access each digit
    str_number = str(number)
    
    # Initialize a variable to store the sum of cubes of the digits
    sum_of_cubes = 0
    
    # Iterate over each digit in the number
    for digit in str_number:
        # Convert the digit back to an integer, cube it, and add it to the sum
        sum_of_cubes += int(digit) ** len(str_number)
    
    # Return True if the sum of cubes is equal to the original number, False otherwise
    return sum_of_cubes == number

# Test the function
assert armstrong_number(153)
print("All tests passed.")
