from itertools import chain, accumulate

def total_match(lst1, lst2):
    total1 = sum(len(s) for s in lst1)
    total2 = sum(len(s) for s in lst2)

    if total1 < total2:
        return list(filter(lambda x: x in lst2, lst1))
    elif total1 > total2:
        return list(filter(lambda x: x in lst1, lst2))
    else:
        return lst1

# Test cases
print(total_match([], []))  # []
print(total_match(['hi', 'admin'], ['hI', 'Hi']))  # ['hI', 'Hi']
print(total_match(['hi', 'admin'], ['hi', 'hi', 'admin', 'project']))  # ['hi', 'admin']
print(total_match(['hi', 'admin'], ['hI', 'hi', 'hi']))  # ['hI', 'hi', 'hi']
print(total_match(['4'], ['1', '2', '3', '4', '5']))  # ['4']
