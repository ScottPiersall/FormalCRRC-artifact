import re

def move_num(test_str):
    numbers = re.findall(r'\d+', test_str)
    non_numbers = ''.join(filter(str.isalpha, test_str))
    return non_numbers + ''.join(sorted(numbers, reverse=True))
