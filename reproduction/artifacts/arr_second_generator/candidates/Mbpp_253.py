def count_integer(list1):
    """
    This function takes a list as input and returns the number of integer elements in the list.

    Args:
        list1 (list): A list containing elements of different data types.

    Returns:
        int: The number of integer elements in the list.
    """
    return sum(isinstance(x, int) for x in list1)

# Test the function
assert count_integer([1,2,'abc',1.2]) == 2
print("Function works as expected.")
