def find_remainder(arr, n):
    """
    This function calculates the product of the array elements modulo n.

    Args:
        arr (list): A list of integers.
        n (int): The modulo number.

    Returns:
        int: The product of the array elements modulo n.
    """
    # Initialize the product with 1
    product = 1
    
    # Iterate over each element in the array
    for num in arr:
        # Multiply the product by the current number
        product *= num
        
        # Take the modulo n to avoid large numbers
        product %= n
    
    # Return the final product modulo n
    return product % n

# Test the function
assert find_remainder([100, 10, 5, 25, 35, 14], 11) == 9
