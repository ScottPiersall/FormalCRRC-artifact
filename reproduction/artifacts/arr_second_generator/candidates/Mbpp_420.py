def cube_Sum(n):
    """
    This function calculates the sum of cubes of the first n even natural numbers.

    Args:
        n (int): The number of even natural numbers to consider.

    Returns:
        int: The sum of cubes of the first n even natural numbers.

    Raises:
        ValueError: If n is not a positive integer.
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")

    # Initialize the sum of cubes to 0
    cube_sum = 0

    # Loop through the first n even natural numbers
    for i in range(2, 2 * n + 2, 2):
        # Add the cube of the current number to the sum
        cube_sum += i ** 3

    return cube_sum

# Test the function
assert cube_Sum(2) == 72
