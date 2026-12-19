def max_subarray_product(arr):
    """
    This function finds the maximum product subarray of the given array.
    
    Args:
        arr (list): A list of integers.
    
    Returns:
        int: The maximum product of a subarray.
    """
    
    # Initialize maximum and minimum product ending at the current position
    max_product = min_product = result = arr[0]
    
    # Iterate over the array starting from the second element
    for i in range(1, len(arr)):
        # If the current element is negative, swap max_product and min_product
        # because multiplying a negative number swaps the maximum and minimum product
        if arr[i] < 0:
            max_product, min_product = min_product, max_product
            
        # Update max_product and min_product
        max_product = max(arr[i], max_product * arr[i])
        min_product = min(arr[i], min_product * arr[i])
        
        # Update the result
        result = max(result, max_product)
    
    return result

# Test the function
assert max_subarray_product([1, -2, -3, 0, 7, -8, -2]) == 112
