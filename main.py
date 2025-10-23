import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

from List import MyList
from Book import Book
from manual import Manual
from database import RelationalDatabase
from datetime import datetime

db = RelationalDatabase()

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Информация об экземплярах")
        self.geometry("1200x700")

        self.book_title_filter = ""
        self.manual_status_filter = ""
        self.manual_date_filter = None

        self.found_books = None
        self.found_manuals = None
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Добавить книги", command=self.load_books)
        file_menu.add_command(label="Добавить экземпляры", command=self.load_manuals)
        file_menu.add_separator()
        file_menu.add_command(label="Сохранить книги", command=self.save_books)
        file_menu.add_command(label="Сохранить экземпляры", command=self.save_manuals)
        menubar.add_cascade(label="Файл", menu=file_menu)

        book_menu = tk.Menu(menubar, tearoff=0)
        book_menu.add_command(label="Добавить", command=self.add_book)
        book_menu.add_command(label="Удалить", command=self.delete_book)
        menubar.add_cascade(label="Книга", menu=book_menu)

        manual_menu = tk.Menu(menubar, tearoff=0)
        manual_menu.add_command(label="Добавить", command=self.add_manual)
        manual_menu.add_command(label="Удалить", command=self.delete_manual)
        menubar.add_cascade(label="Экземпляры", menu=manual_menu)

        report_menu = tk.Menu(menubar, tearoff=0)
        report_menu.add_command(label="Сформировать отчет", command=self.show_report_window)
        menubar.add_cascade(label="Отчет", menu=report_menu)

        debug_menu = tk.Menu(menubar, tearoff=0)
        debug_menu.add_command(label="Отладка", command=self.show_debug_window)
        menubar.add_cascade(label="Отладка", menu=debug_menu)

        about_menu = tk.Menu(menubar, tearoff=0)
        about_menu.add_command(label="О программе", command=self.show_about)
        menubar.add_cascade(label="О программе", menu=about_menu)

        self.config(menu=menubar)

        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        top_frame = tk.Frame(self)
        top_frame.grid(row=0, column=0, sticky="nsew")
        top_frame.grid_rowconfigure(0, weight=1)
        top_frame.grid_columnconfigure(0, weight=1)

        self.book_table = ttk.Treeview(top_frame, columns=("ISBN", "Название", "Автор"), show="headings")
        for col in ("ISBN", "Название", "Автор"):
            self.book_table.heading(col, text=col)
            self.book_table.column(col, anchor="center", width=250)
        self.book_table.grid(row=0, column=0, sticky="nsew")

        filt_frame1 = tk.Frame(top_frame)
        filt_frame1.grid(row=1, column=0, sticky="ew", pady=2)
        tk.Label(filt_frame1, text="Фильтр по названию:").pack(side=tk.LEFT)
        self.filter_title_entry = tk.Entry(filt_frame1, width=20)
        self.filter_title_entry.pack(side=tk.LEFT, padx=3)
        tk.Button(filt_frame1, text="Применить", command=self.apply_book_filter).pack(side=tk.LEFT, padx=3)
        tk.Button(filt_frame1, text="Сброс", command=self.clear_book_filter).pack(side=tk.LEFT, padx=3)
        tk.Button(filt_frame1, text="Сброс поиска", command=self.clear_search).pack(side=tk.LEFT, padx=3)

        bottom_frame = tk.Frame(self)
        bottom_frame.grid(row=1, column=0, sticky="nsew")
        bottom_frame.grid_rowconfigure(0, weight=1)
        bottom_frame.grid_columnconfigure(0, weight=1)

        self.manual_table = ttk.Treeview(bottom_frame, columns=("ISBN", "Инв. номер", "Статус", "Дата"),
                                         show="headings")
        for col in ("ISBN", "Инв. номер", "Статус", "Дата"):
            self.manual_table.heading(col, text=col)
            self.manual_table.column(col, anchor="center", width=200)
        self.manual_table.grid(row=0, column=0, sticky="nsew")

        filt_frame2 = tk.Frame(bottom_frame)
        filt_frame2.grid(row=1, column=0, sticky="ew", pady=2)
        tk.Label(filt_frame2, text="Фильтр по статусу:").pack(side=tk.LEFT)
        self.filter_status_entry = tk.Entry(filt_frame2, width=15)
        self.filter_status_entry.pack(side=tk.LEFT, padx=3)
        tk.Label(filt_frame2, text="Дата (ДД.ММ.ГГГГ):").pack(side=tk.LEFT, padx=(15, 0))
        self.filter_date_entry = tk.Entry(filt_frame2, width=12)
        self.filter_date_entry.pack(side=tk.LEFT, padx=3)
        tk.Button(filt_frame2, text="Применить", command=self.apply_manual_filter).pack(side=tk.LEFT, padx=3)
        tk.Button(filt_frame2, text="Сброс", command=self.clear_manual_filter).pack(side=tk.LEFT, padx=3)
        tk.Button(filt_frame2, text="Поиск по ISBN", command=self.search_all_by_isbn).pack(side=tk.LEFT, padx=3)
        tk.Button(filt_frame2, text="Сброс поиска", command=self.clear_search).pack(side=tk.LEFT, padx=3)

        self.refresh_tables()

    def refresh_tables(self):
        for table in (self.book_table, self.manual_table):
            for row in table.get_children():
                table.delete(row)

        show_books = self.found_books if self.found_books is not None else MyList()
        if self.found_books is None:
            for i in range(db.first_empty_book):
                book = db.book_arr[i]
                if book is not None:
                    show_books.append(book)
        for i in range(len(show_books)):
            book = show_books[i]
            self.book_table.insert("", tk.END, values=(book.isbn, book.title, book.author))

        show_manuals = self.found_manuals if self.found_manuals is not None else MyList()
        if self.found_manuals is None:
            for i in range(db.first_empty_manual):
                manual = db.manual_arr[i]
                if manual is not None:
                    show_manuals.append(manual)
        for i in range(len(show_manuals)):
            manual = show_manuals[i]
            if hasattr(manual.date, "strftime"):
                date_str = manual.date.strftime("%d.%m.%Y")
            else:
                date_str = str(manual.date)
            self.manual_table.insert(
                "", tk.END,
                values=(manual.isbn, manual.invent_number, manual.status, date_str)
            )

    def load_books(self):
        path = filedialog.askopenfilename(title="Файл с книгами")
        if path:
            db.load_books(path)
            self.refresh_tables()

    def load_manuals(self):
        path = filedialog.askopenfilename(title="Файл с экземплярами")
        if path:
            db.load_manuals(path)
            self.refresh_tables()

    def save_books(self):
        path = filedialog.asksaveasfilename(title="Сохранить книги")
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    for i in range(db.first_empty_book):
                        book = db.book_arr[i]
                        if book:
                            f.write(f"{book.isbn};{book.title};{book.author}\n")
                messagebox.showinfo("Успех", "Книги сохранены")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def save_manuals(self):
        path = filedialog.asksaveasfilename(title="Сохранить экземпляры")
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    for i in range(db.first_empty_manual):
                        manual = db.manual_arr[i]
                        if manual:
                            f.write(f"{manual.isbn};{manual.invent_number};{manual.status};{manual.date}\n")
                messagebox.showinfo("Успех", "Экземпляры сохранены")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def add_book(self):
        try:
            isbn = int(simpledialog.askstring("Добавить книгу", "ISBN (13 цифр, начинается с 978):"))
            title = simpledialog.askstring("Добавить книгу", "Название:")
            author = simpledialog.askstring("Добавить книгу", "Автор:")
            book = Book(isbn=isbn, title=title, author=author)
            if db.add_book(book):
                self.refresh_tables()
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить книгу (дубликат или массив полон)")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def delete_book(self):
        sel = self.book_table.focus()
        if not sel:
            messagebox.showerror("Ошибка", "Выберите книгу для удаления")
            return
        values = self.book_table.item(sel)["values"]
        isbn = int(values[0])
        if db.delete_book(isbn):
            self.refresh_tables()
        else:
            messagebox.showerror("Ошибка", "Книга не найдена")

    def find_book(self):
        isbn = simpledialog.askstring("Поиск книги", "ISBN:")
        if isbn:
            try:
                isbn = int(isbn)
                found = None
                for i in range(db.first_empty_book):
                    book = db.book_arr[i]
                    if book and book.isbn == isbn:
                        found = book
                        break
                if found:
                    messagebox.showinfo("Результат", f"Найдена книга:\n{found}")
                else:
                    messagebox.showinfo("Результат", "Книга не найдена")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def add_manual(self):
        try:
            isbn = int(simpledialog.askstring("Добавить экземпляр", "ISBN книги (13 цифр):"))
            inv = int(simpledialog.askstring("Добавить экземпляр", "Инвентарный номер:"))
            status = simpledialog.askstring("Добавить экземпляр", "Статус (В наличии, Нет в наличии, Зарезервирован):").strip().lower()
            date_str = simpledialog.askstring("Добавить экземпляр", "Дата (ДД.ММ.ГГГГ):")
            dt = datetime.strptime(date_str, "%d.%m.%Y")
            manual = Manual(isbn=isbn, invent_number=inv, status=status, date=dt)
            if db.add_manual(manual):
                self.refresh_tables()
            else:
                messagebox.showerror("Ошибка", "Не удалось добавить экземпляр (нет книги с этим ISBN или массив полон)")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def delete_manual(self):
        sel = self.manual_table.focus()
        if not sel:
            messagebox.showerror("Ошибка", "Выберите экземпляр для удаления")
            return
        values = self.manual_table.item(sel)["values"]
        isbn = int(values[0])
        invent_number = int(values[1])
        status = values[2]
        date = values[3]
        from datetime import datetime
        dt = datetime.strptime(date, "%d.%m.%Y")
        manual = Manual(isbn=isbn, invent_number=invent_number, status=status, date=dt)
        if db.delete_manual_by_value(manual):
            self.refresh_tables()
        else:
            messagebox.showerror("Ошибка", "Экземпляр не найден")

    def find_manual(self):
        inv = simpledialog.askstring("Поиск экземпляра", "Инвентарный номер:")
        if inv:
            try:
                inv = int(inv)
                found = None
                for i in range(db.first_empty_manual):
                    manual = db.manual_arr[i]
                    if manual and manual.invent_number == inv:
                        found = manual
                        break
                if found:
                    messagebox.showinfo("Результат", f"Найден экземпляр:\n{found}")
                else:
                    messagebox.showinfo("Результат", "Экземпляр не найден")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))


    def apply_book_filter(self):
        self.book_title_filter = self.filter_title_entry.get().strip()
        if self.book_title_filter:
            self.found_books = db.filter_books_by_title(self.book_title_filter)
        else:
            self.found_books = None
        self.refresh_tables()

    def clear_book_filter(self):
        self.book_title_filter = ""
        self.filter_title_entry.delete(0, tk.END)
        self.found_books = None
        self.refresh_tables()

    def apply_manual_filter(self):
        status_filter = self.filter_status_entry.get().strip()
        date_text = self.filter_date_entry.get().strip()
        self.manual_date_filter = None
        self.found_manuals = None

        if date_text:
            try:
                self.manual_date_filter = datetime.strptime(date_text, "%d.%m.%Y")
            except Exception:
                messagebox.showerror("Ошибка", "Некорректная дата!")
                return
        result = None

        if status_filter and self.manual_date_filter:
            filtered = db.filter_manual_by_status(status_filter)
            result = MyList()
            for i in range(len(filtered)):
                manual = filtered[i]
                mdate = manual.date
                if isinstance(mdate, str):
                    try:
                        mdate_dt = datetime.strptime(mdate, "%d.%m.%Y")
                    except:
                        continue
                else:
                    mdate_dt = mdate
                if mdate_dt.date() == self.manual_date_filter.date():
                    result.append(manual)
            self.found_manuals = result

        elif status_filter:
            self.found_manuals = db.filter_manual_by_status(status_filter)


        elif self.manual_date_filter:
            result = MyList()
            date_to_find = self.manual_date_filter
            if isinstance(date_to_find, str):
                try:
                    date_to_find = datetime.strptime(date_to_find, "%d.%m.%Y")
                except Exception:
                    self.found_manuals = MyList()
                    self.refresh_tables()
                    return
            node = db.manual_date_tree.find(date_to_find)
            if node:
                for idx in node.values:
                    manual = db.manual_arr[idx]
                    result.append(manual)
            self.found_manuals = result

        self.refresh_tables()

    def clear_manual_filter(self):
        self.manual_status_filter = ""
        self.manual_date_filter = None
        self.filter_status_entry.delete(0, tk.END)
        self.filter_date_entry.delete(0, tk.END)
        self.found_manuals = None
        self.refresh_tables()

    def clear_search(self):
        self.found_books = None
        self.found_manuals = None
        self.refresh_tables()

    def show_report_window(self):
        win = tk.Toplevel(self)
        win.title("Отчет по справочникам")
        win.geometry("900x500")

        report_table = ttk.Treeview(
            win,
            columns=("ISBN", "Название", "Автор", "Инвентарный номер", "Статус", "Дата"),
            show="headings"
        )
        for col in ("ISBN", "Название", "Автор", "Инвентарный номер", "Статус", "Дата"):
            report_table.heading(col, text=col)
            report_table.column(col, anchor="center", width=130)
        report_table.pack(fill="both", expand=True, padx=10, pady=10)

        visible_manuals = self.found_manuals if self.found_manuals is not None else MyList()
        if self.found_manuals is None:
            for i in range(db.first_empty_manual):
                manual = db.manual_arr[i]
                if manual is not None:
                    visible_manuals.append(manual)

        report_lines = MyList()
        for i in range(len(visible_manuals)):
            manual = visible_manuals[i]
            found = None
            for j in range(db.first_empty_book):
                b = db.book_arr[j]
                if b and b.isbn == manual.isbn:
                    found = b
                    break
            if not found:
                continue
            if hasattr(manual.date, "strftime"):
                date_str = manual.date.strftime("%d.%m.%Y")
            else:
                date_str = str(manual.date)
            row = (
                found.isbn, found.title, found.author,
                manual.invent_number, manual.status, date_str
            )
            report_table.insert("", tk.END, values=row)
            report_line = f"{found.isbn};{found.title};{found.author};{manual.invent_number};{manual.status};{date_str}"
            report_lines.append(report_line)

        if len(report_lines):
            from tkinter import filedialog
            save_path = filedialog.asksaveasfilename(
                title="Сохранить отчет",
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            if save_path:
                with open(save_path, "w", encoding="utf-8") as f:
                    for i in range(len(report_lines)):
                        f.write(report_lines[i] + "\n")

        btn_frame = tk.Frame(win)
        btn_frame.pack(fill="x", padx=10, pady=5)
        tk.Button(btn_frame, text="Закрыть", command=win.destroy).pack(side="right")

    def show_debug_window(self):
        win = tk.Toplevel(self)
        win.title("Отладка структур данных")
        win.geometry("600x700+1250+50")

        text = tk.Text(win, wrap="word", font=("Consolas", 10))
        text.pack(fill="both", expand=True, padx=10, pady=10)

        text.insert("end", "[HashTable Books] (ключ = ISBN → индекс в массиве):\n")
        if hasattr(db, 'book_ht'):
            text.insert("end", f"{db.book_ht}\n\n")
        else:
            text.insert("end", "<нет хеш-таблицы>\n\n")

        text.insert("end", "[AVL Tree Manuals] (ключ = ISBN → индексы экземпляров):\n")
        manual_tree = getattr(db, 'manual_tree', None)
        if manual_tree and hasattr(manual_tree, '__repr__'):
            tree_str = repr(manual_tree)
            if not tree_str.strip():
                text.insert("end", "<дерево пустое>\n")
            else:
                text.insert("end", f"{tree_str}\n")
        else:
            text.insert("end", "<нет дерева или метода __repr__>\n")

        text.insert("end", "[AVL Tree Date] (ключ = дата → индексы экземпляров):\n")
        manual_date_tree = getattr(db, 'manual_date_tree', None)
        if manual_date_tree and hasattr(manual_date_tree, '__repr__'):
            tree_str = repr(manual_date_tree)
            if not tree_str.strip():
                text.insert("end", "<дерево пустое>\n")
            else:
                text.insert("end", f"{tree_str}\n")
        else:
            text.insert("end", "<нет дерева или метода __repr__>\n")

        text.config(state="disabled")

    def search_all_by_isbn(self):
        isbn_str = simpledialog.askstring("Поиск по ISBN", "Введите ISBN (13 цифр):")
        if not isbn_str:
            return
        try:
            isbn = int(isbn_str)
        except Exception:
            messagebox.showerror("Ошибка", "Некорректный ISBN")
            return

        result_book = db.book_ht.search(isbn)
        item = result_book[0]
        steps_book = result_book[1] if len(result_book) > 1 else "?"
        found_books = MyList()
        if item is not None:
            book = db.book_arr[item.value]
            found_books.append(book)

        node = db.manual_tree.root
        steps_manual = 0
        found_node = None
        while node:
            steps_manual += 1
            if isbn < node.key:
                node = node.left
            elif isbn > node.key:
                node = node.right
            else:
                found_node = node
                break

        found_manuals = MyList()
        if found_node:
            for idx in found_node.values:
                man = db.manual_arr[idx]
                found_manuals.append(man)

        msg = f"[Книги]\n"
        msg += f"ISBN: {isbn}\nШагов поиска: {steps_book}\nНайдено книг: {len(found_books)}"
        if len(found_books):
            msg += f"\n\n{found_books[0]}"
        else:
            msg += "\nКнига не найдена."

        msg += f"\n\n[Экземпляры]\n"
        msg += f"Шагов поиска: {steps_manual}\nНайдено экземпляров: {len(found_manuals)}"
        if len(found_manuals):
            for i in range(len(found_manuals)):
                msg += f"\n\n{found_manuals[i]}"
        else:
            msg += "\nЭкземпляры не найдены."

        self.found_books = found_books if len(found_books) else None
        self.found_manuals = found_manuals if len(found_manuals) else None
        self.refresh_tables()
        messagebox.showinfo("Результат поиска по ISBN", msg)

    def show_about(self):
        messagebox.showinfo(
            "О программе",
            "Система данных учета книг и экземпляров.\n"
        )

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    try:
        size = simpledialog.askinteger("Размер ХТ", "Введите начальный размер хеш-таблицы:\n"
                                                    "по умолчанию 16", minvalue=4, maxvalue=1000)
        if size:
            db.set_size_hash_table(size)
        root.destroy()
        app = App()
        app.mainloop()
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))
        root.destroy()
