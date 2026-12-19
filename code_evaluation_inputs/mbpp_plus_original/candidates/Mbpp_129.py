from itertools import chain, accumulate

def row_sum(row):
    return sum(row)

def col_sum(col):
    return sum(col)

def diag_sum(diag):
    return sum(diag)

def magic_square_test(my_matrix):
    n = len(my_matrix)
    if n != len(my_matrix[0]):
        return False

    row_sums = list(accumulate(chain(*my_matrix), row_sum))
    col_sums = [col_sum(col) for col in zip(*my_matrix)]
    diag_sums = [diag_sum([my_matrix[i][i] for i in range(n)])] + \
                [diag_sum([my_matrix[i][n - i - 1] for i in range(n)])]

    return all([row_sums[0] == row_sums[-1]]) and \
           all(col_sums == row_sums[0]) and \
           all(diag_sums == row_sums[0])

# Test case
assert magic_square_test([[7, 12, 1, 14], [2, 13, 8, 11], [16, 3, 10, 5], [9, 6, 15, 4]]) == True
