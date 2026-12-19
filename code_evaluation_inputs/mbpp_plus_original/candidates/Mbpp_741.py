from collections import Counter

def all_Characters_Same(s):
    counter = Counter(s)
    return len(counter) == 1

# Test the function
assert all_Characters_Same("python") == False
assert all_Characters_Same("a") == True
