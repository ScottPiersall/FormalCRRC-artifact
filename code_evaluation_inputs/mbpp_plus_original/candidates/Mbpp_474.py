import functools

def replace_char(str1, ch, newch):
    return functools.reduce(lambda x, y: x.replace(y, newch), [ch], str1)

# Test the function
assert replace_char("polygon",'y','l')==("pollgon")
