from functools import lru_cache

def max_sum_increasing_subseq(a, n, index, k):
    @lru_cache(maxsize=None)
    def dp(i, include_k=False):
        if i > n:
            return 0
        if i == n:
            return a[i] if not include_k else max(a[i], dp(k, True))

        res = max(a[i] + dp(j) for j in range(i+1, min(n, k)+1))
        if include_k:
            res = max(res, a[i] + dp(k, True))
        return res

    return dp(index, False) + a[k] if k <= n else dp(index, False)

assert max_sum_increasing_subseq([1, 101, 2, 3, 100, 4, 5], 7, 4, 6) == 11
