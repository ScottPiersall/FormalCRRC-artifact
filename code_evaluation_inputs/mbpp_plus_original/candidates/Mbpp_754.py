from collections import Counter

def extract_index_list(l1, l2, l3):
    common_elements = set(l1) & set(l2) & set(l3)
    index_list = []
    for i in range(len(l1)):
        if l1[i] in common_elements and l2[i] in common_elements and l3[i] in common_elements:
            index_list.append(i)
    return index_list
