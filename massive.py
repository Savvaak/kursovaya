import ctypes
from Book import Book
from manual import Manual
from List import MyList
from parser import parse
from hash_table import HashTable
from avl_tree import AVLTree
from datetime import datetime

MAX_SIZE = 1000
ArrayType = ctypes.py_object * MAX_SIZE


def books_to_array(filename: str, hash_table: HashTable, array: ctypes.Array = None, first_empty=0) -> int:
    try:
        rf = open(filename, encoding="utf-8")
    except FileNotFoundError:
        print(f"File '{filename}' not found.")
        return first_empty

    with rf:
        if array is None:
            array = ArrayType()
            for i in range(MAX_SIZE):
                array[i] = None
        for idx, line in enumerate(rf):
            if first_empty >= MAX_SIZE:
                print("Maximum size of array has been reached")
                break
            lst: MyList[str] = parse(line.strip(), ';')
            if len(lst) != 3:
                print(f"Skipped line {idx}: {line.strip()} — Incorrect input")
                continue
            isbn_str, title, author = lst
            try:
                isbn = int(isbn_str)
                book = Book(isbn=isbn, title=title, author=author)
            except (ValueError, TypeError) as e:
                print(f"Skipped line {idx}: {line} — {e}", lst)
                continue
            try:
                inserted = hash_table.insert(book.isbn, first_empty)
                if inserted != -1:
                    array[first_empty] = book
                    first_empty += 1
            except Exception as e:
                print(f"Failed insert: {e}")
                break
    return first_empty


def manuals_to_array(
        filename: str,
        avl_tree: AVLTree,
        hash_table: HashTable,
        array: ctypes.Array = None,
        first_empty=0,
        date_tree: AVLTree = None,
        status_tree: AVLTree = None
    ) -> int:
    try:
        rf = open(filename, encoding="utf-8")
    except FileNotFoundError:
        print(f"File '{filename}' not found.")
        return first_empty

    with rf:
        if array is None:
            array = ArrayType()
            for i in range(MAX_SIZE):
                array[i] = None
        for idx, line in enumerate(rf):
            if first_empty >= MAX_SIZE:
                print("Maximum size of array has been reached")
                break
            lst: MyList[str] = parse(line.strip(), ';')
            if len(lst) != 4:
                print(f"Skipped line {idx}: {line.strip()} — Incorrect input")
                continue
            isbn_str, invent_number_str, status, date_str = lst
            try:
                isbn = int(isbn_str)
                invent_number = int(invent_number_str)
                date_obj = datetime.strptime(date_str, "%d.%m.%Y")
                manual = Manual(isbn, invent_number, status, date_obj)
            except (ValueError, TypeError) as e:
                print(f"Skipped line {idx}: {line.strip()} — {e}")
                continue
            if isbn not in hash_table:
                print(f"Skipped line {idx}: {line.strip()} — not in Book directory")
                continue
            avl_tree.insert(isbn, first_empty)
            if date_tree is not None:
                date_tree.insert(date_obj, first_empty)
            if status_tree is not None:
                status_tree.insert(status.strip().lower(), first_empty)
            array[first_empty] = manual
            first_empty += 1
    return first_empty


