def sequential_search(dlist, item):
    for i, value in enumerate(dlist):
        if value == item:
            return (True, i)
    return (False, -1)

# Test the function
assert sequential_search([11,23,58,31,56,77,43,12,65,19], 31) == (True, 3)
