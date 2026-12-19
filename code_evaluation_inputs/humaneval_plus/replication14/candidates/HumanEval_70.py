from heapq import heappush, heappop

def strange_sort_list(lst):
    '''
    Given list of integers, return list in strange order.
    Strange sorting, is when you start with the minimum value,
    then maximum of the remaining integers, then minimum and so on.

    Examples:
    strange_sort_list([1, 2, 3, 4]) == [1, 4, 2, 3]
    strange_sort_list([5, 5, 5, 5]) == [5, 5, 5, 5]
    strange_sort_list([]) == []
    '''
    if not lst:
        return []

    min_heap = []
    max_heap = []
    heappush(min_heap, lst[0])

    for num in lst[1:]:
        if len(min_heap) > len(max_heap):
            heappush(max_heap, -heappop(min_heap))
        heappush(min_heap, num)

        if len(min_heap) < len(max_heap) + 1:
            heappush(min_heap, -heappop(max_heap))

    result = []
    while min_heap or max_heap:
        result.append(-1 * heappop(max_heap))
        result.append(heappop(min_heap))

    return result[::-1]
