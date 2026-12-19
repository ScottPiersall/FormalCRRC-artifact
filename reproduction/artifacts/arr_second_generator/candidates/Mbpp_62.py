def smallest_num(xs):
    """
    This function finds the smallest number in a given list.

    Args:
        xs (list): A list of numbers.

    Returns:
        int: The smallest number in the list.

    Raises:
        ValueError: If the list is empty.
    """
    if not xs:
        raise ValueError("List is empty")
    return min(xs)

# Test the function
assert smallest_num([10, 20, 1, 45, 99]) == 1
assert smallest_num([-5, 0, 5]) == -5
assert smallest_num([5]) == 5
try:
    smallest_num([])
except ValueError as e:
    assert str(e) == "List is empty"
