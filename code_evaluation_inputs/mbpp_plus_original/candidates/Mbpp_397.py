from math import floor

def median_numbers(a, b, c):
    sorted_numbers = sorted([a, b, c])
    if len(sorted_numbers) % 2 == 0:
        median = (sorted_numbers[floor(len(sorted_numbers) / 2)] + sorted_numbers[floor(len(sorted_numbers) / 2) - 1]) / 2
    else:
        median = sorted_numbers[floor(len(sorted_numbers) / 2)]
    return median

assert median_numbers(25, 55, 65) == 55.0
