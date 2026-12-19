import re

def max_run_uppercase(test_str):
    matches = re.finditer(r'([A-Z]+)', test_str)
    max_length = 0
    current_length = 0

    for match in matches:
        current_length += len(match.group(1))
        max_length = max(max_length, current_length)

    return max_length
