def sort_matrix(M):
    """
    Sorts a given matrix in ascending order according to the sum of its rows.

    Args:
        M (list of lists): A 2D list representing the matrix.

    Returns:
        list of lists: The sorted matrix.
    """
    # Use the sorted function with a custom key to sort the matrix
    # The key is a lambda function that calculates the sum of each row
    return sorted(M, key=lambda row: sum(row))

# Test the function
assert sort_matrix([[1, 2, 3], [2, 4, 5], [1, 1, 1]]) == [[1, 1, 1], [1, 2, 3], [2, 4, 5]]
