def count_Pairs(arr, n):
    """
    This function takes a list of integers and counts the number of possible unordered pairs 
    where both elements are unequal.

    Parameters:
    arr (list): A list of integers.
    n (int): The number of elements in the list.

    Returns:
    int: The number of possible unordered pairs where both elements are unequal.
    """
    # Create a dictionary to store the frequency of each element in the list
    freq = {}
    for num in arr:
        if num in freq:
            freq[num] += 1
        else:
            freq[num] = 1

    # Initialize a variable to store the count of pairs
    count = 0

    # Iterate over the frequency dictionary
    for key in freq:
        # For each element, calculate the number of pairs it can form with other elements
        # This is done by multiplying the frequency of the current element with the frequency of all other elements
        # Since we are counting unordered pairs, we need to divide the result by 2 to avoid counting each pair twice
        count += freq[key] * (freq[key] - 1) // 2

    # Since we have counted the pairs for each element separately, we need to subtract the pairs that have been counted twice
    # For example, if the list contains two pairs (1, 2) and (2, 1), we have counted this pair twice, once for each element
    # So, we need to subtract the number of pairs that have been counted twice
    for key in freq:
        # For each element, calculate the number of pairs that have been counted twice
        # This is done by multiplying the frequency of the current element with the frequency of all other elements
        # Since we are counting unordered pairs, we need to divide the result by 2 to avoid counting each pair twice
        count -= freq[key] * (freq[key] - 1) // 2

    # Return the total count of pairs
    return count

# Test the function
assert count_Pairs([1,2,1],3) == 2
