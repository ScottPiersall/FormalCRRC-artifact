from collections import Counter

def unique_Element(arr):
    counter = Counter(arr)
    return len(counter) == 1 and len(arr) == counter[arr[0]]

# Test the function
assert unique_Element([1,1,1]) == True
assert unique_Element([1,2]) == False
assert unique_Element([1]) == True
assert unique_Element([1,1,2,2,3]) == False
