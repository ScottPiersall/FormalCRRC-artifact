def reverse_Array_Upto_K(input, k):
    """
    Reverses the input array up to the given position k.

    Args:
        input (list): The input list to be reversed.
        k (int): The position up to which the array is to be reversed.

    Returns:
        list: The input list with elements reversed up to position k.
    """
    # Check if k is within the bounds of the input list
    if k < 0 or k > len(input):
        raise ValueError("k is out of bounds")

    # Reverse the list up to position k
    return input[:k][::-1] + input[k:]

# Test the function
assert reverse_Array_Upto_K([1, 2, 3, 4, 5, 6], 4) == [4, 3, 2, 1, 5, 6]
