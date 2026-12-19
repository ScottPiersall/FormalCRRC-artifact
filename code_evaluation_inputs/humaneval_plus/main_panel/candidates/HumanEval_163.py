from math import ceil, floor

def generate_integers(a, b):
    """
    Given two positive integers a and b, return the even digits between a
    and b, in ascending order.

    For example:
    generate_integers(2, 8) => [2, 4, 6, 8]
    generate_integers(8, 2) => [2, 4, 6, 8]
    generate_integers(10, 14) => []
    """
    # Convert a and b to strings for easier digit manipulation
    a_str = str(a)
    b_str = str(b)

    # Find the number of digits in each number
    a_len = len(a_str)
    b_len = len(b_str)

    # Determine the maximum number of digits to process
    max_len = max(a_len, b_len)

    # Initialize an empty list to store the results
    result = []

    # Iterate over the digits of a and b, starting from the most significant digit
    for i in range(max_len - 1, -1, -1):
        # Get the ith digit of a and b
        a_digit = int(a_str[i]) if i < a_len else 0
        b_digit = int(b_str[i]) if i < b_len else 0

        # If the current digit is even and greater than or equal to the previous digit,
        # add it to the result list
        if (a_digit % 2 == 0) and (a_digit >= b_digit):
            result.append(a_digit)

    # Remove duplicates from the result list and sort it in ascending order
    result = sorted(list(set(result)))

    return result
