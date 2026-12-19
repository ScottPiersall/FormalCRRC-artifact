from functools import (reduce)

def circular_shift(x, shift):
    """Circular shift the digits of the integer x, shift the digits right by shift
    and return the result as a string.
    If shift > number of digits, return digits reversed.
    """

    # Convert the integer to a list of digits
    digits = list(str(x))

    # Perform the circular shift
    shifted_digits = digits[shift:] + digits[:shift]

    # If shift is greater than the number of digits, return the reversed digits
    if shift > len(digits):
        shifted_digits = digits[::-1]

    # Convert the shifted list of digits back to an integer
    result = int(''.join(shifted_digits))

    return str(result)
