"""Модуль реализует реляционную базу данных на массивах, хеш-таблице и AVL-дереве."""

import ctypes
from datetime import datetime
from Book import Book
from manual import Manual
from hash_table import HashTable
from avl_tree import AVLTree
from List import MyList
from massive import books_to_array, manuals_to_array

MAX_SIZE = 1000
BookArrayType = ctypes.py_object * MAX_SIZE
ManualArrayType = ctypes.py_object * MAX_SIZE


class RelationalDatabase:
    def __init__(self):
        self.book_arr = BookArrayType()
        self.manual_arr = ManualArrayType()
        for i in range(MAX_SIZE):
            self.book_arr[i] = None
            self.manual_arr[i] = None
        self.book_ht = HashTable()
        self.manual_tree = AVLTree[int]()
        self.manual_date_tree = AVLTree[datetime]()
        self.manual_status_tree = AVLTree[str]()
        self.first_empty_book = 0
        self.first_empty_manual = 0

    def load_books(self, filename: str):
        self.first_empty_book = books_to_array(filename, self.book_ht, self.book_arr, self.first_empty_book)

    def load_manuals(self, filename: str):
        self.first_empty_manual = manuals_to_array(filename, self.manual_tree, self.book_ht, self.manual_arr,
                                                     self.first_empty_manual, self.manual_date_tree, self.manual_status_tree)

    def add_book(self, book: Book) -> bool:
        if self.first_empty_book >= MAX_SIZE:
            return False
        inserted = self.book_ht.insert(book.isbn, self.first_empty_book)
        if inserted == -1:
            return False
        self.book_arr[self.first_empty_book] = book
        self.first_empty_book += 1
        return True

    def add_manual(self, manual: Manual) -> bool:
        if self.first_empty_manual >= MAX_SIZE:
            return False
        if manual.isbn not in self.book_ht:
            return False
        date_obj = manual.date
        if isinstance(date_obj, str):
            try:
                date_obj = datetime.strptime(date_obj, "%d.%m.%Y")
            except Exception:
                return False
        self.manual_tree.insert(manual.isbn, self.first_empty_manual)
        self.manual_date_tree.insert(date_obj, self.first_empty_manual)
        self.manual_status_tree.insert(manual.status, self.first_empty_manual)
        self.manual_arr[self.first_empty_manual] = manual
        self.first_empty_manual += 1
        return True

    def delete_book(self, isbn: int) -> bool:
        result = self.book_ht.search(isbn)
        item = result[0]
        if item is None:
            return False
        index = item.value

        self.book_ht.delete(isbn)

        self.first_empty_book -= 1
        moved_book = self.book_arr[self.first_empty_book]
        self.book_arr[self.first_empty_book] = None

        if index != self.first_empty_book:
            self.book_arr[index] = moved_book

            if moved_book is not None:
                self.book_ht.delete(moved_book.isbn)
                self.book_ht.insert(moved_book.isbn, index)
        else:
            self.book_arr[index] = None
        node = self.manual_tree.find(isbn)
        if node:
            for manual_index in node.values:
                self.remove_manual_index(manual_index)
            self.manual_tree.delete_node(isbn)

        return True

    def remove_manual_index(self, index: int):
        if index >= self.first_empty_manual or self.manual_arr[index] is None:
            return
        self.first_empty_manual -= 1
        self.manual_arr[index] = self.manual_arr[self.first_empty_manual]
        manual = self.manual_arr[index]
        if manual:
            self.manual_tree.delete_by_value_only(self.first_empty_manual)
            self.manual_date_tree.delete_by_value_only(self.first_empty_manual)
            self.manual_status_tree.delete_by_value_only(self.first_empty_manual)
            self.manual_tree.delete_by_value_only(index)
            self.manual_date_tree.delete_by_value_only(index)
            self.manual_status_tree.delete_by_value_only(index)
            self.manual_date_tree.insert(manual.date, index)
            self.manual_status_tree.insert(manual.status, index)
            self.manual_tree.insert(manual.isbn, index)
        self.manual_arr[self.first_empty_manual] = None

    def set_size_hash_table(self, capacity: int):
        self.book_ht.set_size(capacity)

    def delete_manual_by_value(self, target: Manual) -> bool:
        for i in range(self.first_empty_manual):
            manual = self.manual_arr[i]
            if manual is None:
                continue

            if (manual.isbn == target.isbn and
                    manual.invent_number == target.invent_number and
                    manual.status == target.status and
                    manual.date == target.date):

                self.manual_tree.delete_value(manual.isbn, i)
                self.manual_date_tree.delete_value(manual.date, i)
                self.manual_status_tree.delete_value(manual.status, i)

                self.first_empty_manual -= 1
                moved_manual: Manual = self.manual_arr[self.first_empty_manual]
                self.manual_arr[self.first_empty_manual] = None

                if i != self.first_empty_manual:
                    self.manual_arr[i] = moved_manual

                    if moved_manual is not None:
                        self.manual_tree.delete_value(moved_manual.isbn, self.first_empty_manual)
                        self.manual_tree.insert(moved_manual.isbn, i)
                        self.manual_date_tree.delete_value(moved_manual.date, self.first_empty_manual)
                        self.manual_date_tree.insert(moved_manual.date, i)
                        self.manual_status_tree.delete_value(moved_manual.status, self.first_empty_manual)
                        self.manual_status_tree.insert(moved_manual.status.strip().lower(), i)
                else:
                    self.manual_arr[i] = None

                return True

        return False

    def filter_books_by_title(self, target_title: str) -> MyList[Book]:
        result = MyList[Book]()
        for i in range(self.first_empty_book):
            book = self.book_arr[i]
            if book is not None and book.title == target_title:
                result.append(book)
        return result

    def filter_manual_by_date(self, date: datetime) -> MyList[Manual]:
        result = MyList[Manual]()
        if isinstance(date, str):
            try:
                date = datetime.strptime(date, "%d.%m.%Y")
            except Exception:
                return result
        node = self.manual_date_tree.find(date)
        if node:
            for index in node.values:
                manual = self.manual_arr[index]
                if manual:
                    result.append(manual)
        return result

    def filter_manual_by_status(self, status: str) -> MyList[Manual]:
        result = MyList[Manual]()
        status_key = status.strip().lower()
        node = self.manual_status_tree.find(status_key)
        if node:
            for index in node.values:
                manual = self.manual_arr[index]
                if manual:
                    result.append(manual)
        return result


    def generate_report(self) -> MyList[str]:
        result = MyList[str]()
        for i in range(self.first_empty_manual):
            manual = self.manual_arr[i]
            if manual is None:
                continue
            search_result = self.book_ht.search(manual.isbn)
            item = search_result[0]
            if item is None:
                continue
            book = self.book_arr[item.value]
            line = f"{book.isbn};{book.title};{book.author};" \
                   f"{manual.invent_number};{manual.status};{manual.date}"
            result.append(line)
        return result

    def _update_index_in_tree(self, tree, key, old_index, new_index):
        node = tree.find(key)
        if node:
            for j in range(len(node.values)):
                if node.values[j] == old_index:
                    node.values[j] = new_index
                    break
