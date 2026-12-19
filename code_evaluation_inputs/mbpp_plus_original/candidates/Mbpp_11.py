import functools

def remove_Occ(s, ch):
    return functools.reduce(lambda x, y: x if x[0] != ch or y[0] != ch else (x[0:y[0]] + x[y[1]:]), enumerate(s), '') + s[-1] if ch in s else s

# Test the function
assert remove_Occ("hello", "l") == "heo"
