def count_samepair(list1, list2, list3):
    """
    This function counts the number of items that are identical in the same position of three given lists.

    Args:
        list1 (list): The first list to compare.
        list2 (list): The second list to compare.
        list3 (list): The third list to compare.

    Returns:
        int: The number of items that are identical in the same position of the three lists.
    """
    # Initialize a counter to store the number of identical items
    count = 0
    
    # Use the built-in zip function to iterate over the three lists in parallel
    for item1, item2, item3 in zip(list1, list2, list3):
        # Check if the items at the current position are identical
        if item1 == item2 == item3:
            # If they are identical, increment the counter
            count += 1
    
    # Return the total count of identical items
    return count

# Test the function
assert count_samepair([1,2,3,4,5,6,7,8],[2,2,3,1,2,6,7,9],[2,1,3,1,2,6,7,9]) == 3
