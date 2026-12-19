from copy import deepcopy

def replace_list(list1, list2):
    new_list1 = deepcopy(list1)
    new_list1[-1] = list2
    return new_list1

# Test the function
assert replace_list([1, 3, 5, 7, 9, 10],[2, 4, 6, 8])==[1, 3, 5, 7, 9, 2, 4, 6, 8]
