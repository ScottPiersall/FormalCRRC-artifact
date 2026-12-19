def max_product(arr):
    """
    This function finds the maximum product formed by multiplying numbers of an increasing subsequence of the given array.

    Args:
        arr (list): A list of integers.

    Returns:
        int: The maximum product of an increasing subsequence.
    """
    if not arr:
        return 0

    # Initialize a list to store the maximum product ending at each position
    max_product_at_position = [num for num in arr]

    # Initialize a list to store the minimum product ending at each position
    min_product_at_position = [num for num in arr]

    for i in range(1, len(arr)):
        for j in range(i):
            # Update the maximum product at position i if multiplying the number at position i with the maximum product at position j gives a larger product
            max_product_at_position[i] = max(max_product_at_position[i], max_product_at_position[j] * arr[i])

            # Update the minimum product at position i if multiplying the number at position i with the minimum product at position j gives a larger product
            min_product_at_position[i] = min(min_product_at_position[i], min_product_at_position[j] * arr[i])

    # Return the maximum product found
    return max(max_product_at_position)

# Test the function
assert max_product([3, 100, 4, 5, 150, 6]) == 3000
