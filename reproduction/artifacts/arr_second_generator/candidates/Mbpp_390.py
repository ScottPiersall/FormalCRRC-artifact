def add_string(list_, string):
    """
    Applies a given format string to all of the elements in a list.

    Args:
        list_ (list): The list of elements to apply the format string to.
        string (str): The format string to apply to each element.

    Returns:
        list: A new list with the format string applied to each element.
    """
    return [string.format(i) for i in list_]

# Test the function
assert add_string([1,2,3,4],'temp{0}')==['temp1', 'temp2', 'temp3', 'temp4']
