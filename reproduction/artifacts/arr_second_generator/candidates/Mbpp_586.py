def split_Arr(l, n):
    """
    This function splits a list at the nth element and adds the first part to the end.

    Args:
        l (list): The input list to be split.
        n (int): The index at which the list is to be split.

    Returns:
        list: The modified list with the first part added to the end.
    """
    # Check if n is within the bounds of the list
    if n < 0 or n >= len(l):
        raise ValueError("n is out of range")

    # Split the list into two parts
    first_part = l[:n]
    second_part = l[n:]

    # Combine the second part and the first part
    result = second_part + first_part

    return result

# Test the function
assert split_Arr([12,10,5,6,52,36],2) == [5,6,52,36,12,10]
