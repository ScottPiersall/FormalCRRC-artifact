from collections import ChainMap

def merge_dictionaries_three(dict1, dict2, dict3):
    merged_dict = {}
    for key, value in ChainMap(dict1, dict2, dict3).items():
        merged_dict[key] = value
    return merged_dict
