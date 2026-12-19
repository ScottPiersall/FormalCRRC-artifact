import re

def remove_length(test_str, K):
    words = test_str.split()
    filtered_words = [word for word in words if len(word) != K]
    return ' '.join(filtered_words)

# Test the function
assert remove_length('The person is most value tet', 3) == 'person is most value'
