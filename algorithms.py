def _get_value(item, key):
    if key is None:
        return item
    return item[key]


def _merge(left, right, key=None):
    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if _get_value(left[i], key) <= _get_value(right[j], key):
            result.append(left[i])
            i = i + 1
        else:
            result.append(right[j])
            j = j + 1

    while i < len(left):
        result.append(left[i])
        i = i + 1

    while j < len(right):
        result.append(right[j])
        j = j + 1

    return result


def merge_sort_recursive(data, key=None):
    if len(data) <= 1:
        return list(data)

    mid = len(data) // 2
    left_sorted = merge_sort_recursive(data[:mid], key)
    right_sorted = merge_sort_recursive(data[mid:], key)
    return _merge(left_sorted, right_sorted, key)


def merge_sort_iterative(data, key=None):
    arr = list(data)
    n = len(arr)
    size = 1

    while size < n:
        left_start = 0
        while left_start < n:
            mid = left_start + size
            if mid > n:
                mid = n

            right_end = left_start + 2 * size
            if right_end > n:
                right_end = n

            merged = _merge(arr[left_start:mid], arr[mid:right_end], key)
            idx = 0
            while idx < len(merged):
                arr[left_start + idx] = merged[idx]
                idx = idx + 1

            left_start = left_start + 2 * size

        size = size * 2

    return arr