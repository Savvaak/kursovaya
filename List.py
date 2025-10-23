from typing import Optional, Iterator, Generic, TypeVar, get_args

T = TypeVar('T')

class Node(Generic[T]):
    def __init__(self, data: T) -> None:
        self.data: T = data
        self.next: Optional[Node[T]] = None

    def __repr__(self) -> str:
        return f"Node({self.data!r})"

class MyList(Generic[T]):
    def __init__(self) -> None:
        orig = getattr(self, "__orig_class__", None)
        if orig is not None:
            self._type = get_args(orig)
        else:
            self._type = None
        self.head: Optional[Node[T]] = None
        self._size: int = 0

    def __len__(self) -> int:
        return self._size

    def _assert_type(self, item):
        if self._type is None:
            self._type = type(item)
        if not isinstance(item, self._type):
            raise TypeError(f"Expected {self._type.__name__}, got {type(item).__name__}")

    def append(self, item: T) -> int:
        self._assert_type(item)
        new_node = Node(item)
        if self.head is None:
            self.head = new_node
            new_node.next = new_node
            self._size += 1
            return 0

        if item > self.head.data:
            tail = self.head
            while tail.next is not self.head:
                tail = tail.next
            tail.next = new_node
            new_node.next = self.head
            self.head = new_node
            self._size += 1
            return 0

        prev = self.head
        current = self.head.next
        idx = 1
        while current is not self.head and current.data >= item:
            prev = current
            current = current.next
            idx += 1
        prev.next = new_node
        new_node.next = current
        self._size += 1
        return idx

    def remove(self, item: T) -> T:
        if self.head is None:
            raise ValueError(f"{item!r} not in list")
        prev = None
        current = self.head
        for _ in range(self._size):
            if current.data == item:
                removed = current.data
                if prev is None:
                    if self._size == 1:
                        self.head = None
                    else:
                        tail = self.head
                        while tail.next is not self.head:
                            tail = tail.next
                        self.head = current.next
                        tail.next = self.head
                else:
                    prev.next = current.next
                self._size -= 1
                return removed
            prev = current
            current = current.next
        raise ValueError(f"{item!r} not in list")

    def pop(self, index: int = -1) -> T:
        if self._size == 0:
            raise IndexError("pop from empty list")
        if index < 0:
            index += self._size
        if index < 0 or index >= self._size:
            raise IndexError("Index out of range")
        prev = None
        current = self.head
        for _ in range(index):
            prev = current
            current = current.next
        result = current.data
        if prev is None:
            if self._size == 1:
                self.head = None
            else:
                tail = self.head
                while tail.next is not self.head:
                    tail = tail.next
                self.head = current.next
                tail.next = self.head
        else:
            prev.next = current.next
        self._size -= 1
        return result

    @staticmethod
    def from_string(string: str, sep: str = ' ') -> "MyList[str]":
        from parser import parse
        new_list: MyList[str] = parse(string, sep)
        return new_list

    def __getitem__(self, index: int) -> T:
        if self._size == 0:
            raise IndexError("list is empty")
        if index < 0:
            index += self._size
        if index < 0 or index >= self._size:
            raise IndexError("Index out of range")
        current = self.head
        for _ in range(index):
            current = current.next
        return current.data

    def __contains__(self, item: T) -> bool:
        for v in self:
            if v == item:
                return True
        return False

    def __iter__(self) -> Iterator[T]:
        if self.head is None:
            return
        current = self.head
        for _ in range(self._size):
            yield current.data
            current = current.next

    def __repr__(self) -> str:
        result: str = "MyList(["
        current: Optional[Node[T]] = self.head
        first: bool = True
        for _ in range(self._size):
            if not first:
                result += ", "
            result += repr(current.data)
            first = False
            current = current.next
        result += "])"
        return result

    def __str__(self) -> str:
        result: str = "["
        current: Optional[Node[T]] = self.head
        first: bool = True
        for _ in range(self._size):
            if not first:
                result += ", "
            result += str(current.data)
            first = False
            current = current.next
        result += "]"
        return result

    def __setitem__(self, index: int, value: T) -> None:
        if self._size == 0:
            raise IndexError("list is empty")
        if index < 0:
            index += self._size
        if index < 0 or index >= self._size:
            raise IndexError("Index out of range")
        self._assert_type(value)
        current: Node[T] = self.head
        for _ in range(index):
            current = current.next
        current.data = value
