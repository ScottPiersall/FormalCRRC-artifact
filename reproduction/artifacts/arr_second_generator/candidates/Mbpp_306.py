def max_sum_increasing_subseq(a, n, index, k):
    """
    This function finds the maximum sum of increasing subsequence from prefix until ith index 
    and also including a given kth element which is after i, i.e., k > i.

    Args:
        a (list): A list of integers.
        n (int): The number of elements in the list.
        index (int): The index up to which the subsequence is considered.
        k (int): The index of the element to be included in the subsequence.

    Returns:
        int: The maximum sum of increasing subsequence.
    """
    
    # Initialize a list to store the maximum sum of increasing subsequence up to each index
    max_sum = [0] * (n + 1)
    
    # Initialize a list to store the previous element in the increasing subsequence
    prev = [None] * (n + 1)
    
    # Initialize the maximum sum and previous element for the first element
    max_sum[1] = a[0]
    prev[1] = None
    
    # Iterate over the list to fill the max_sum and prev lists
    for i in range(2, n + 1):
        max_sum[i] = a[i - 1]
        prev[i] = i - 1
        for j in range(1, i):
            if a[i - 1] > a[j - 1] and max_sum[i] < max_sum[j] + a[i - 1]:
                max_sum[i] = max_sum[j] + a[i - 1]
                prev[i] = j
    
    # Find the maximum sum of increasing subsequence up to the given index
    max_sum_index = index
    while prev[max_sum_index] is not None:
        max_sum_index = prev[max_sum_index]
    
    # Find the maximum sum of increasing subsequence including the kth element
    max_sum_k = float('-inf')
    for i in range(index + 1, k):
        max_sum_k = max(max_sum_k, max_sum[i] + a[k - 1])
    
    # Return the maximum sum of increasing subsequence including the kth element
    return max(max_sum[max_sum_index], max_sum_k)

# Test the function
assert max_sum_increasing_subseq([1, 101, 2, 3, 100, 4, 5], 7, 4, 6) == 11
