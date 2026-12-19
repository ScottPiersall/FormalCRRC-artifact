def max_Product(arr):
    """
    This function finds a pair with the highest product from a given array of integers.

    Args:
        arr (list): A list of integers.

    Returns:
        tuple: A tuple containing the pair of integers with the highest product.

    Raises:
        ValueError: If the input list has less than two elements.
    """
    if len(arr) < 2:
        raise ValueError("Input list must have at least two elements.")

    max_product = float('-inf')
    max_pair = ()

    for i in range(len(arr)):
        for j in range(i + 1, len(arr)):
            product = arr[i] * arr[j]
            if product > max_product:
                max_product = product
                max_pair = (arr[i], arr[j])

    return max_pair

# Test the function
assert max_Product([1,2,3,4,7,0,8,4]) == (7,8)
