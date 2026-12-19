from functools import cache

def lps(str1):
    n = len(str1)
    @cache
    def dp(i, j):
        if i > j:
            return 0
        if i == j:
            return 1
        if str1[i] == str1[j] and dp(i+1, j-1) == 1:
            return 3
        return max(dp(i+1, j), dp(i, j-1))

    max_len = 0
    for i in range(n):
        for j in range(i, n):
            max_len = max(max_len, dp(i, j))
    return max_len

# Test the function
assert lps("TENS FOR TENS") == 5
