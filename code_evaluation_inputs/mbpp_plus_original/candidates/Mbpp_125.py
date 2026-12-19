from collections import defaultdict

def find_length(string):
    count_zero, count_one = defaultdict(int), defaultdict(int)
    max_diff, max_len = 0, 0

    for char in string:
        if char == '0':
            count_zero['current'] += 1
            count_zero['total'] += 1
        else:
            count_one['current'] += 1
            count_one['total'] += 1

        if count_zero['current'] > count_one['current']:
            diff = count_zero['total'] - count_one['total']
            if diff > max_diff:
                max_diff = diff
                max_len = len(string)
        elif count_zero['current'] < count_one['current']:
            diff = count_one['total'] - count_zero['total']
            if diff > max_diff:
                max_diff = diff
                max_len = len(string) - 1
        else:
            max_len += 1

    return max_diff
