from operator import add
from functools import reduce

def sort_matrix(M):
    # Calculate the sum of each row
    row_sums = [sum(row) for row in M]

    # Find the indices of the sorted row sums
    sorted_indices = sorted(range(len(M)), key=lambda i: row_sums[i])

    # Sort the matrix using the sorted indices
    sorted_matrix = [M[i] for i in sorted_indices]

    return sorted_matrix
