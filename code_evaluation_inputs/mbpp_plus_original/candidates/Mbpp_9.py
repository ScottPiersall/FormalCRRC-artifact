from itertools import islice

def find_Rotations(s):
    if len(s) <= 1:
        return 0

    concatenated_string = s + s
    index = next((i for i, sub in enumerate(islice(concatenated_string, len(s), None)) if sub == s), None)

    if index is None:
        return -1  # The string does not have a rotation

    return (index // len(s)) + 1

# Test the function
assert find_Rotations("aaaa") == 1
