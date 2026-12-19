import re

def snake_to_camel(word):
    words = re.split('_', word)
    camel_case_word = words[0]
    for i in range(1, len(words)):
        camel_case_word += words[i].capitalize()
    return camel_case_word

# Test the function
assert snake_to_camel('python_program') == 'PythonProgram'
