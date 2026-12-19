def perimeter_pentagon(a):
    """
    Calculate the perimeter of a regular pentagon given the length of its side.

    Args:
        a (float): The length of one side of the pentagon.

    Returns:
        float: The perimeter of the pentagon.

    Raises:
        ValueError: If the input is not a positive number.
    """
    if a <= 0:
        raise ValueError("The length of the side must be a positive number.")

    # The perimeter of a regular polygon is the number of sides times the length of one side
    n = 5  # Number of sides in a pentagon
    perimeter = n * a
    return perimeter

# Test the function
assert perimeter_pentagon(5) == 25
