def unique_product(list_data):
    """
    This function calculates the product of unique numbers in a given list.

    Args:
        list_data (list): A list of integers.

    Returns:
        int: The product of unique numbers in the list.

    Raises:
        ValueError: If the input list is empty.
    """
    if not list_data:
        raise ValueError("Input list cannot be empty")

    # Convert the list to a set to remove duplicates
    unique_nums = set(list_data)
    
    # Initialize the product with 1
    product = 1
    
    # Iterate over the unique numbers and multiply them
    for num in unique_nums:
        product *= num
    
    return product

# Test the function
assert unique_product([10, 20, 30, 40, 20, 50, 60, 40]) == 720000000
