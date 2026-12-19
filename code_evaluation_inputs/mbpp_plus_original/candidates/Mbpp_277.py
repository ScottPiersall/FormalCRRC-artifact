from collections import defaultdict

def dict_filter(dict1, n):
    filtered_dict = defaultdict(list)
    for key, value in dict1.items():
        if value >= n:
            filtered_dict[key].append(value)
    return dict(filtered_dict)
