from collections import defaultdict

def convert_list_dictionary(l1, l2, l3):
    if len(l1) != len(l2) or len(l1) != len(l3):
        raise ValueError("Lists must have the same length.")

    result = defaultdict(lambda: defaultdict(int))
    for i in range(len(l1)):
        result[l1[i]][l2[i]] = l3[i]

    return list(map(dict, result.items()))
