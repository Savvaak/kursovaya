import ctypes
from typing import Optional


class Item:
    def __init__(self, key: Optional[int] = None, value: Optional[int] = None, status: int = 0) -> None:
        self.key: Optional[int] = key
        self.value: Optional[int] = value
        self.status: int = status

    def __repr__(self) -> str:
        return f"Item(key={self.key}, value={self.value}, status={self.status})"


class HashTable:
    INITIAL_CAPACITY: int = 16

    def __init__(self, load_factor: float = 0.75) -> None:
        self.capacity: int = self.INITIAL_CAPACITY
        self.size: int = 0
        self.threshold: float = load_factor
        ArrayType = ctypes.py_object * self.capacity
        self._elements: ctypes.Array = ArrayType()
        for i in range(self.capacity):
            self._elements[i] = Item(status=0)

    @staticmethod
    def _assert_int(var: int) -> None:
        if not isinstance(var, int):
            raise TypeError(f"Expected int, got {type(var).__name__}")

    def hash(self, key: int) -> int:
        k = key
        sum = 0
        while (k):
            sum += k % 10
            k //= 10
        return sum % self.capacity

    def probe(self, h0: int, i: int) -> int:
        return (h0 + i) % self.capacity

    def set_size(self, capacity: int):
        if capacity < self.size:
            raise ("There will be too little space left in the table. "
                   f"Capacity must be >= {self.size}")
        self._resize(capacity)


    def _resize(self, new_capacity: int) -> None:
        old_e = self._elements
        old_c = self.capacity
        self.capacity = new_capacity
        ArrayType = ctypes.py_object * self.capacity
        self._elements: ctypes.Array = ArrayType()
        for i in range(self.capacity):
            self._elements[i] = Item(status=0)
        self.size = 0
        for i in range(old_c):
            slot: Item = old_e[i]
            if slot.status == 1:
                self.insert(slot.key, slot.value)

    def insert(self, key: int, value: int) -> int:
        self._assert_int(key)
        self._assert_int(value)
        item = Item(key, value)
        if self.size / self.capacity > self.threshold:
            self._resize(self.capacity * 2)
        key = item.key
        h0 = self.hash(key)
        first_tombstone: Optional[int] = None
        for i in range(self.capacity):
            idx = self.probe(h0, i)
            slot: Item = self._elements[idx]
            if slot.status == 1:
                if slot.key == key:
                    return -1
            elif slot.status == 2 and first_tombstone is None:
                first_tombstone = idx
            elif slot.status == 0:
                insert_idx = first_tombstone if first_tombstone is not None else idx
                item.status = 1
                self._elements[insert_idx] = item
                self.size += 1
                return insert_idx
        if first_tombstone is not None:
            item.status = 1
            self._elements[first_tombstone] = item
            self.size += 1
            return first_tombstone
        raise Exception("Hash table is full")

    def search(self, key: int) -> ctypes.Array:
        self._assert_int(key)
        h0 = self.hash(key)
        steps: int = 0
        found: Optional[Item] = None
        for i in range(self.capacity):
            steps += 1
            idx = self.probe(h0, i)
            slot: Item = self._elements[idx]
            if slot.status == 0:
                break
            if slot.status == 1 and slot.key == key:
                found = slot
                break
        ResultType = ctypes.py_object * 2
        result: ctypes.Array = ResultType()
        result[0] = found
        result[1] = steps
        return result

    def delete(self, key: int) -> bool:
        self._assert_int(key)
        h0 = self.hash(key)
        for i in range(self.capacity):
            idx = self.probe(h0, i)
            slot: Item = self._elements[idx]
            if slot.status == 0:
                return False
            if slot.status == 1 and slot.key == key:
                slot.status = 2
                self.size -= 1
                return True
        return False

    def __contains__(self, key: int):
        if self.search(key)[0] is not None:
            return True
        return False

    def __repr__(self) -> str:
        slots_str = ""
        for i in range(self.capacity):
            slot: Item = self._elements[i]
            slots_str += (f"\n[hash1:{self.hash(slot.key) if slot is not None else None},"
                          f" hash2:{i if slot.key is not None else None},"
                          f" key={slot.key}, value={slot.value}, status={slot.status}]")
        return (f"HashTable(capacity={self.capacity}, size={self.size}, slots="
                f"{slots_str}"
                f"\n)")