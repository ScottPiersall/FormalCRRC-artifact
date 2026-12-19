import re

def count_Substrings(s):
    # Find all non-empty substrings in the input string
    substrings = re.findall(r'\d+', s)

    # Initialize a counter for the desired substrings
    count = 0

    # Iterate through all substrings and check if the sum of digits equals the length
    for substring in substrings:
        sum_digits = sum(int(digit) for digit in substring)
        if len(substring) == sum_digits:
            count += 1

    return count
