def is_product_even(arr):
    """
    This function checks whether the product of numbers in a list is even or not.

    Args:
        arr (list): A list of integers.

    Returns:
        bool: True if the product of numbers in the list is even, False otherwise.
    """
    # Check if the input is a list
    if not isinstance(arr, list):
        raise TypeError("Input must be a list")

    # Check if all elements in the list are integers
    if not all(isinstance(num, int) for num in arr):
        raise TypeError("All elements in the list must be integers")

    # Calculate the product of numbers in the list
    product = 1
    for num in arr:
        product *= num

    # Check if the product is even
    return product % 2 == 0

# Test the function
assert is_product_even([1, 2, 3])
