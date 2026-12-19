def sum_range_list(list1, m, n):
    """
    This function calculates the sum of numbers in a list within a specified range.

    Args:
        list1 (list): The input list of numbers.
        m (int): The start index of the range (inclusive).
        n (int): The end index of the range (inclusive).

    Returns:
        int: The sum of numbers in the list within the specified range.

    Raises:
        ValueError: If the start or end index is out of range.
    """
    # Check if the start or end index is out of range
    if m < 0 or n >= len(list1) or m > n:
        raise ValueError("Invalid start or end index")

    # Use list slicing to get the numbers within the range
    numbers_in_range = list1[m:n+1]

    # Calculate the sum of the numbers in the range
    total = sum(numbers_in_range)

    return total

# Test the function
assert sum_range_list([2,1,5,6,8,3,4,9,10,11,8,12], 8, 10) == 29
