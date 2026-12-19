def lateralsurface_cube(l):
    """
    Calculate the lateral surface area of a cube given its side length.

    Args:
        l (float): The side length of the cube.

    Returns:
        float: The lateral surface area of the cube.

    Raises:
        ValueError: If the side length is less than or equal to 0.
    """
    if l <= 0:
        raise ValueError("Side length must be greater than 0")

    # The lateral surface area of a cube is given by the formula 4 * side_length^2
    lateral_surface_area = 4 * (l ** 2)
    return lateral_surface_area

# Test the function
assert lateralsurface_cube(5) == 100
