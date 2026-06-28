"""
Indexed binary min-heap with decrease-key support.

Standard library heapq has no decrease-key, so Dijkstra/A* implementations
built on it leak stale entries. This heap tracks each item's position in an
index map, so priorities can be lowered in O(log n) without duplicates.
"""


class IndexedHeap:
    def __init__(self):
        self._heap = []          # list of (priority, item)
        self._pos = {}           # item -> index in self._heap

    def __len__(self):
        return len(self._heap)

    def __contains__(self, item):
        return item in self._pos

    def push(self, item, priority):
        if item in self._pos:
            self.decrease_key(item, priority)
            return
        self._heap.append((priority, item))
        i = len(self._heap) - 1
        self._pos[item] = i
        self._sift_up(i)

    def pop(self):
        if not self._heap:
            raise IndexError("pop from empty heap")
        top_p, top_item = self._heap[0]
        last = self._heap.pop()
        del self._pos[top_item]
        if self._heap:
            self._heap[0] = last
            self._pos[last[1]] = 0
            self._sift_down(0)
        return top_item, top_p

    def decrease_key(self, item, priority):
        i = self._pos[item]
        if priority < self._heap[i][0]:
            self._heap[i] = (priority, item)
            self._sift_up(i)

    def _sift_up(self, i):
        heap, pos = self._heap, self._pos
        item = heap[i]
        while i > 0:
            parent = (i - 1) >> 1
            if heap[parent][0] <= item[0]:
                break
            heap[i] = heap[parent]
            pos[heap[i][1]] = i
            i = parent
        heap[i] = item
        pos[item[1]] = i

    def _sift_down(self, i):
        heap, pos = self._heap, self._pos
        n = len(heap)
        item = heap[i]
        while True:
            left = 2 * i + 1
            right = left + 1
            smallest = i
            best = item[0]
            if left < n and heap[left][0] < best:
                smallest = left
                best = heap[left][0]
            if right < n and heap[right][0] < best:
                smallest = right
            if smallest == i:
                break
            heap[i] = heap[smallest]
            pos[heap[i][1]] = i
            i = smallest
        heap[i] = item
        pos[item[1]] = i
