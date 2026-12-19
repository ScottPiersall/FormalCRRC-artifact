def extract_index_list(l1, l2, l3):
    """
    This function finds common elements from three lists. 
    An element is considered common if it appears in all three lists under the same index.

    Args:
        l1 (list): The first list.
        l2 (list): The second list.
        l3 (list): The third list.

    Returns:
        list: A list of common elements.
    """
    # Initialize an empty list to store common elements
    common_elements = []

    # Iterate over the indices of the first list
    for i in range(len(l1)):
        # Check if the current index is within the bounds of the other lists
        if i < len(l2) and i < len(l3):
            # Check if the elements at the current index in all three lists are equal
            if l1[i] == l2[i] == l3[i]:
                # If they are equal, add the element to the list of common elements
                common_elements.append(l1[i])

    # Return the list of common elements
    return common_elements

# Test the function
assert extract_index_list([1, 1, 3, 4, 5, 6, 7],[0, 1, 2, 3, 4, 5, 7],[0, 1, 2, 3, 4, 5, 7]) == [1, 7]
