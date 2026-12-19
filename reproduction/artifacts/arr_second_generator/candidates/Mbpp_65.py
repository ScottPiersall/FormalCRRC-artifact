def recursive_list_sum(data_list):
    """
    This function recursively flattens a list and returns the sum of all its elements.

    Args:
        data_list (list): A list that may contain integers, floats, or other lists.

    Returns:
        float: The sum of all elements in the list.
    """
    total_sum = 0  # Initialize a variable to store the sum
    for element in data_list:  # Iterate over each element in the list
        if isinstance(element, list):  # Check if the element is a list
            total_sum += recursive_list_sum(element)  # Recursively call the function on the sublist
        else:
            total_sum += element  # If the element is not a list, add it to the sum
    return total_sum  # Return the total sum

# Test the function
assert recursive_list_sum([1, 2, [3, 4], [5, 6]]) == 21
