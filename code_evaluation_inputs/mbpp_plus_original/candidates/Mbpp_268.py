from math import floor

def find_star_num(n):
    triangular_number = (n * (n + 1)) // 2
    star_number = triangular_number + floor((n + 1) / 4) ** 2
    return star_number

assert find_star_num(3) == 37
