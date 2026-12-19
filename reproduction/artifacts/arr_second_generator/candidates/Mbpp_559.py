def max_sub_array_sum(a, size):
    """
    This function finds the sum of the largest contiguous sublist in the given list.

    Args:
        a (list): The input list of integers.
        size (int): The size of the input list.

    Returns:
        int: The sum of the largest contiguous sublist.

    """
    # Initialize the maximum sum and the current sum to the first element of the list
    max_sum = current_sum = a[0]

    # Iterate over the list starting from the second element
    for i in range(1, size):
        # Update the current sum to be the maximum of the current element and the sum of the current element and the previous current sum
        current_sum = max(a[i], current_sum + a[i])
        
        # Update the maximum sum to be the maximum of the current maximum sum and the current sum
        max_sum = max(max_sum, current_sum)

    # Return the maximum sum
    return max_sum

# Test the function
assert max_sub_array_sum([-2, -3, 4, -1, -2, 1, 5, -3], 8) == 7
