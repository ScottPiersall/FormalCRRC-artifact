def max_of_nth(matrix, n):
    """
    Returns the maximum value in the nth column of a given matrix.

    Args:
        matrix (list of lists): A 2D list representing a matrix.
        n (int): The column index (0-based).

    Returns:
        int: The maximum value in the nth column.

    Raises:
        ValueError: If n is out of range.
    """
    if n < 0 or n >= len(matrix[0]):
        raise ValueError("Column index out of range")

    return max(row[n] for row in matrix)

# Test the function
assert max_of_nth([[5, 6, 7], [1, 3, 5], [8, 9, 19]], 2) == 19
