def merge_sorted_list(num1, num2, num3):
    """
    Merge three sorted lists into a single sorted list.

    Args:
        num1 (list): The first sorted list.
        num2 (list): The second sorted list.
        num3 (list): The third sorted list.

    Returns:
        list: A single sorted list containing all elements from the input lists.
    """
    # Combine the three lists into one
    merged_list = num1 + num2 + num3
    
    # Sort the merged list in ascending order
    merged_list.sort()
    
    return merged_list

# Test the function
assert merge_sorted_list([25, 24, 15, 4, 5, 29, 110],[19, 20, 11, 56, 25, 233, 154],[24, 26, 54, 48]) == [4, 5, 11, 15, 19, 20, 24, 24, 25, 25, 26, 29, 48, 54, 56, 110, 154, 233]
