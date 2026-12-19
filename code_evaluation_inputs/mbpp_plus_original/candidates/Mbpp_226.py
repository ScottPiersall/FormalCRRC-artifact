import assertpy as assert

def odd_values_string(str1):
    result = ''
    for index, char in enumerate(str1):
        if index % 2 != 0:
            result += char
    return result

assert odd_values_string('abcdef') == 'ace'
