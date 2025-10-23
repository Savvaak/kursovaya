class Book:
    def __init__(self, isbn: int = 0, title: str = "", author: str = "", ):
        self.validate_isbn(isbn)
        self.validate_title(title)
        self.validate_author(author)
        self.isbn = isbn
        self.title = title
        self.author = author

    def __repr__(self):
        return f"Book(ISBN={self.isbn}, title={self.title}, author={self.author})"

    @staticmethod
    def validate_isbn(isbn: int) -> None:
        if not isinstance(isbn, int):
            raise TypeError(f"The ISBN must be an integer, received {type(isbn).__name__}")
        if isbn <= 0:
            raise ValueError("The ISBN must be a positive number")
        str_isbn = str(isbn)
        if len(str_isbn) != 13 or not str_isbn.isdigit() or not str_isbn.startswith("978"):
            raise ValueError("The ISBN was entered incorrectly")
    @staticmethod
    def validate_title(title: str) -> None:
        if not isinstance(title, str):
            raise TypeError(f"The name must be a string, received {type(title).__name__}")
        if title is None or title.strip() == "":
            raise ValueError("The title of the book cannot be empty")

    @staticmethod
    def validate_author(author: str) -> None:
        if not isinstance(author, str):
            raise TypeError(f"The author's name must be a string. {type(author).__name__}")
        if author is None or author.strip() == "":
            raise ValueError("The author's name cannot be empty")

    def __lt__(self, other: 'Book') -> bool:
        if self.isbn < other.isbn:
            return True
        elif self.isbn == other.isbn and self.title < self.title:
            return True
        elif self.isbn == other.isbn and self.title == other.title and self.author < self.author:
            return True
        else:
            return False

    def __eq__(self, other: 'Book') -> bool:
        if self.isbn == other.isbn and self.title == other.title and self.author == other.author:
            return True
        else:
            return False

    def __le__(self, other: 'Book'):
        if self < other or self == other:
            return True
        else:
            return False