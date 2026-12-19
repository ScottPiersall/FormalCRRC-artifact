def sample_nam(sample_names):
    """
    This function calculates the sum of the lengths of names in a given list 
    that start with an uppercase letter.

    Args:
        sample_names (list): A list of names.

    Returns:
        int: The sum of the lengths of names that start with an uppercase letter.
    """
    return sum(len(name) for name in sample_names if name[0].isupper())

# Test the function
assert sample_nam(['sally', 'Dylan', 'rebecca', 'Diana', 'Joanne', 'keith']) == 16
