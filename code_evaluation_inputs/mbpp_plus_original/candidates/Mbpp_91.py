def find_substring(str1, sub_str):
    return any(sub_str in s for s in str1)

# Test the function
assert find_substring(["red", "black", "white", "green", "orange"], "ack") == True
