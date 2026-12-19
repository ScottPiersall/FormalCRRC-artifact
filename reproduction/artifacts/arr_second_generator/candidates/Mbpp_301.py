def dict_depth(d, depth=1):
    """
    Calculate the depth of a dictionary.

    Args:
    d (dict): The dictionary to calculate the depth of.
    depth (int, optional): The current depth. Defaults to 1.

    Returns:
    int: The depth of the dictionary.
    """
    if not isinstance(d, dict):
        return depth
    max_depth = depth
    for v in d.values():
        max_depth = max(max_depth, dict_depth(v, depth + 1))
    return max_depth

# Test the function
assert dict_depth({'a':1, 'b': {'c': {'d': {}}}}) == 4
