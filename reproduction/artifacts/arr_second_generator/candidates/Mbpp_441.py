def surfacearea_cube(l):
    """
    Calculate the surface area of a cube of a given size.

    Args:
        l (int): The length of the cube.

    Returns:
        int: The surface area of the cube.

    Example:
        >>> surfacearea_cube(5)
        150
    """
    # The surface area of a cube is given by the formula 6 * l^2
    return 6 * l ** 2

# Test the function
assert surfacearea_cube(5) == 150
