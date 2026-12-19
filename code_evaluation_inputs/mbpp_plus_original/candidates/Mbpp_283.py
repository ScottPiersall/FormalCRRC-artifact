from collections import Counter

def validate(n):
    if not isinstance(n, int) or n < 0:
        return False

    counter = Counter(str(n))
    for digit, freq in counter.items():
        if int(digit) > freq:
            return False

    return True
