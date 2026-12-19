def find_sum(arr):
    """
    This function calculates the sum of non-repeated elements in a given list.

    Args:
        arr (list): A list of integers.

    Returns:
        int: The sum of non-repeated elements in the list.

    Example:
        >>> find_sum([1,2,3,1,1,4,5,6])
        21
    """
    # Create a dictionary to store the frequency of each element
    freq_dict = {}
    for num in arr:
        if num in freq_dict:
            freq_dict[num] += 1
        else:
            freq_dict[num] = 1

    # Initialize the sum of non-repeated elements
    non_repeated_sum = 0

    # Iterate over the dictionary and add the elements with frequency 1 to the sum
    for num, freq in freq_dict.items():
        if freq == 1:
            non_repeated_sum += num

    return non_repeated_sum

# Test the function
assert find_sum([1,2,3,1,1,4,5,6]) == 21
