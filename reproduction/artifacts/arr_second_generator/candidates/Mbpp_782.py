def odd_length_sum(arr):
    """
    This function calculates the sum of all odd length subarrays in a given array.

    Args:
        arr (list): A list of integers.

    Returns:
        int: The sum of all odd length subarrays.

    Example:
        >>> odd_length_sum([1,2,4])
        14
    """
    n = len(arr)
    total_sum = 0
    for i in range(n):
        for j in range(i, n):
            # Check if the length of the subarray is odd
            if (j - i + 1) % 2 != 0:
                # Add the sum of the subarray to the total sum
                total_sum += sum(arr[i:j+1])
    return total_sum
