from datetime import datetime
from List import MyList
class Manual:

    ALLOWED_ROOM_TYPES = MyList[str].from_string(
        "В наличии,Нет в наличии,Зарезервирован", ','
    )

    def __init__(self, isbn: int = 0, invent_number: int = 0, status: str = None, date: datetime = None):
        self.validate_isbn(isbn)
        self.validate_invent_number(invent_number)
        self.validate_status(status, self.ALLOWED_ROOM_TYPES)
        self.isbn = isbn
        self.invent_number = invent_number
        self.status = status
        self.date = date

    def __repr__(self) -> str:
            return(
                f"Manual(ISBN={self.isbn}, inventory number={self.invent_number}, status={self.status}, date={self.date})"
            )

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
    def validate_invent_number(inv: int) -> None:
        if not isinstance(inv, int):
            raise TypeError(f"The inventory number must be a whole number {type(inv).__name__}")
        if inv <= 0:
            raise ValueError("The inventory number must be a positive number")

    @staticmethod
    def validate_status(status: str, allowed: MyList[str])->None:
        if not isinstance(status, str):
            raise TypeError(f"The status should be a string, received {type(status).__name__}")
        if status is None or status.strip() == "":
            raise ValueError("The status cannot be empty")
        if status not in allowed:
            raise ValueError(f"room_type must be in {allowed!r}, not {status}")

    def __lt__(self, other: 'Manual') -> bool:
        if self.isbn < other.isbn:
            return True
        elif self.isbn == other.isbn and self.status < other.status:
            return True
        elif (self.isbn == other.isbn and self.status == other.status and self.invent_number < other.invent_number):
            return True
        elif (self.isbn == other.isbn and self.status == other.status and self.invent_number == other.invent_number and self.date < other.date):
            return True
        else:
            return False

    def __eq__(self, other: 'Manual') -> bool:
        if self.isbn == other.isbn and self.status == other.status and self.invent_number == other.invent_number and self.date == other.date:
            return True
        else:
            return False

    def __le__(self, other: 'Manual'):
        if self < other or self == other:
            return True
        else:
            return False