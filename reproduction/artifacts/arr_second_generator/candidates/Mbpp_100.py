def next_smallest_palindrome(num):
    """
    Returns the next smallest palindrome of a specified integer.

    Args:
        num (int): The input integer.

    Returns:
        int: The next smallest palindrome of the input integer.
    """
    def is_palindrome(n):
        """Checks if a number is a palindrome."""
        return str(n) == str(n)[::-1]

    def next_num(n):
        """Returns the next number after n."""
        return n + 1

    # Start from the next number of the input
    next_num_to_check = next_num(num)
    
    while True:
        # Check if the next number is a palindrome
        if is_palindrome(next_num_to_check):
            return next_num_to_check
        next_num_to_check = next_num(next_num_to_check)

# Test the function
assert next_smallest_palindrome(99) == 101
