"""Phase 2 (part 1): Sorting algorithms used to prioritise parcels.

Every algorithm sorts a list of (key, original_index) pairs, so ties are broken by
original position -> all of them are *stable* in effect and give identical output.
"""
import random


def _decorate(items, key):
    return [(key(x), i) for i, x in enumerate(items)]


# ---------- Merge Sort : O(n log n) worst case, stable (our chosen algorithm) ----------
def _merge(left, right):
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out


def _merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    return _merge(_merge_sort(arr[:mid]), _merge_sort(arr[mid:]))


def merge_sort(items, key=lambda x: x):
    return [items[i] for _, i in _merge_sort(_decorate(items, key))]


# ---------- Quick Sort : O(n log n) average, O(n^2) worst ----------
def _quick_sort(a, lo, hi):
    while lo < hi:
        p = random.randint(lo, hi)
        a[p], a[hi] = a[hi], a[p]
        pivot, s = a[hi], lo
        for k in range(lo, hi):
            if a[k] < pivot:
                a[k], a[s] = a[s], a[k]; s += 1
        a[s], a[hi] = a[hi], a[s]
        if s - lo < hi - s:            # recurse on smaller part -> O(log n) stack
            _quick_sort(a, lo, s - 1); lo = s + 1
        else:
            _quick_sort(a, s + 1, hi); hi = s - 1


def quick_sort(items, key=lambda x: x):
    a = _decorate(items, key)
    _quick_sort(a, 0, len(a) - 1)
    return [items[i] for _, i in a]


# ---------- Heap Sort : O(n log n) ----------
def _sift_down(a, start, end):
    root = start
    while 2 * root + 1 <= end:
        child = 2 * root + 1
        if child + 1 <= end and a[child] < a[child + 1]:
            child += 1
        if a[root] < a[child]:
            a[root], a[child] = a[child], a[root]; root = child
        else:
            return


def heap_sort(items, key=lambda x: x):
    a = _decorate(items, key)
    n = len(a)
    for s in range((n - 2) // 2, -1, -1):
        _sift_down(a, s, n - 1)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        _sift_down(a, 0, end - 1)
    return [items[i] for _, i in a]


# ---------- Insertion Sort : O(n^2) (baseline for comparison) ----------
def insertion_sort(items, key=lambda x: x):
    a = _decorate(items, key)
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0 and a[j] > cur:
            a[j + 1] = a[j]; j -= 1
        a[j + 1] = cur
    return [items[i] for _, i in a]


def builtin_sort(items, key=lambda x: x):
    """Python's Timsort (reference)."""
    return sorted(items, key=key)


ALGORITHMS = {
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
    "Heap Sort": heap_sort,
    "Insertion Sort": insertion_sort,
    "Python sorted (Timsort)": builtin_sort,
}


def sort_parcels(parcels):
    """Sort parcels by (priority, deadline, -fee) using Merge Sort."""
    return merge_sort(parcels, key=lambda p: p.sort_key)
