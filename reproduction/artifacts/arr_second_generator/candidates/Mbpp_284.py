def check_element(list1, element):
    """
    Checks whether all items in the list are equal to the given element.

    Args:
        list1 (list): The list to be checked.
        element: The element to be compared with.

    Returns:
        bool: True if all items in the list are equal to the given element, False otherwise.
    """
    return all(item == element for item in list1)

# Test the function
assert check_element(["green", "orange", "black", "white"],'blue')==False
assert check_element(["green", "green", "green", "green"],'green')==True
assert check_element([1, 1, 1, 1],1)==True
assert check_element([1, 2, 3, 4],1)==False
