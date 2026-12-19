from typing import Optional

def jacobsthal_num(n: int) -> int:
    if n == 0:
        return 0
    if n == 1:
        return 1
    return (jacobsthal_num(n // 2) + jacobsthal_num(n // 2 + 1)) % 2

# Test the function
assert jacobsthal_num(5) == 11
