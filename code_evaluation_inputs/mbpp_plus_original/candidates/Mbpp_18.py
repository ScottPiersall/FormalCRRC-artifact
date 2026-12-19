from functools import reduce

def remove_dirty_chars(string, second_string):
    return ''.join(filter(lambda x: x not in second_string, string))

# Test the function
assert remove_dirty_chars("probasscurve", "pros") == 'bacuve'
