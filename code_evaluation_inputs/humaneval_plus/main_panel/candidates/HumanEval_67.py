import re

def fruit_distribution(s, n):
    # Extract the number of apples and oranges using regular expressions
    apples_match = re.search(r'(\d+) apples', s)
    oranges_match = re.search(r'(\d+) oranges', s)

    if not apples_match or not oranges_match:
        raise ValueError("Invalid fruit distribution string")

    apples = int(apples_match.group(1))
    oranges = int(oranges_match.group(1))

    # Calculate the number of mangoes
    mangoes = n - apples - oranges

    return mangoes
