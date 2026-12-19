def sum_even_and_even_index(arr):
    """
    This function calculates the sum of even numbers at even positions in a given list.

    Args:
        arr (list): A list of integers.

    Returns:
        int: The sum of even numbers at even positions in the list.

    Raises:
        ValueError: If the input list is empty or contains non-integer values.
    """
    # Check if the input list is empty
    if not arr:
        raise ValueError("Input list is empty")

    # Check if the list contains non-integer values
    if not all(isinstance(x, int) for x in arr):
        raise ValueError("Input list contains non-integer values")

    # Initialize the sum to 0
    total_sum = 0

    # Iterate over the list with enumerate to get both index and value
    for i, num in enumerate(arr):
        # Check if the number is even and the index is even
        if num % 2 == 0 and i % 2 == 0:
            # Add the even number to the sum
            total_sum += num

    # Return the sum of even numbers at even positions
    return total_sum

# Test the function
assert sum_even_and_even_index([5, 6, 12, 1, 18, 8]) == 30
