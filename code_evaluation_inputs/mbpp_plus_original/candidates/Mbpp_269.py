import string

def ascii_value(k):
    if k in string.ascii_letters:
        return ord(k)
    elif k in string.digits:
        return ord(k) - ord('0') + 10
    else:
        raise ValueError(f"'{k}' is not a valid ASCII character or digit.")

# Test the function
assert ascii_value('A') == 65
assert ascii_value('1') == 49
assert ascii_value('!') == 33
assert ascii_value('z') == 122
assert ascii_value('9') == 57
assert ascii_value('ä') == None
