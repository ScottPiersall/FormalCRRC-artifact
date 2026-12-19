def parabola_directrix(a, b, c):
    """
    Calculate the directrix of a parabola given its coefficients.

    The directrix of a parabola is a line perpendicular to the axis of symmetry
    and located at a distance equal to the focal length from the vertex.

    The focal length (p) is given by the formula p = 1 / (4 * a), where a is the
    coefficient of the squared term in the parabola's equation.

    The directrix is then given by the equation y = -p.

    Parameters:
    a (float): The coefficient of the squared term in the parabola's equation.
    b (float): The coefficient of the linear term in the parabola's equation.
    c (float): The constant term in the parabola's equation.

    Returns:
    float: The y-coordinate of the directrix.
    """
    # Check if the parabola is vertical (a == 0) and raise a ValueError if so
    if a == 0:
        raise ValueError("The parabola is vertical and does not have a directrix.")

    # Calculate the focal length (p)
    p = 1 / (4 * a)

    # Calculate the y-coordinate of the directrix
    directrix = -p

    return directrix

# Test the function
assert parabola_directrix(5, 3, 2) == -198
