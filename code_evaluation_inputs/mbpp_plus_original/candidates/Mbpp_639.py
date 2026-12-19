from typing import List

def sample_nam(sample_names: List[str]) -> int:
    total_length = 0
    for name in sample_names:
        if name[0].isupper():
            total_length += len(name)
    return total_length

# Test the function
assert sample_nam(['sally', 'Dylan', 'rebecca', 'Diana', 'Joanne', 'keith']) == 16
