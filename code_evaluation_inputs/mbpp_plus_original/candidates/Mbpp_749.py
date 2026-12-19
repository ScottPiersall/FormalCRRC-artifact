import operator

def sort_numeric_strings(nums_str):
    return sorted(nums_str, key=operator.atoi)

# Test the function
assert sort_numeric_strings( ['4','12','45','7','0','100','200','-12','-500'])==[-500, -12, 0, 4, 7, 12, 45, 100, 200]
