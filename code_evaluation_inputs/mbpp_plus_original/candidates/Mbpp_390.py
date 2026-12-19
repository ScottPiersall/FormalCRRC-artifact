import re

def add_string(lst, format_string):
    formatted_lst = []
    for i, element in enumerate(lst):
        formatted_element = format_string.format(str(element))
        formatted_lst.append(formatted_element)
    return formatted_lst
