import ctypes

class Date:
    DAYS_IN_MONTH = (ctypes.c_int * 12)(
        31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31
    )

    def __init__(self, date_str: str) -> None:
        if not isinstance(date_str, str):
            raise TypeError(f"date_str must be str, not {type(date_str).__name__}")

        parts = date_str.strip().split('.')
        if len(parts) != 3:
            raise ValueError("Date must be in format 'DD.MM.YYYY'")

        day_str, month_str, year_str = parts
        self._check_valid_year(year_str)
        year = int(year_str)
        self._check_valid_month(month_str)
        month = int(month_str)
        self._check_valid_day_for_month(day_str, month, year)
        day = int(day_str)

        self.day = day
        self.month = month
        self.year = year

    def __repr__(self) -> str:
        return f"{self.day:02d}.{self.month:02d}.{self.year}"

    def __eq__(self, other: "Date") -> bool:
        return (
            isinstance(other, Date)
            and self.day == other.day
            and self.month == other.month
            and self.year == other.year
        )

    def __lt__(self, other: "Date") -> bool:
        if not isinstance(other, Date):
            raise TypeError(f"Cannot compare Date and {type(other).__name__}")

        if self.year != other.year:
            return self.year < other.year
        if self.month != other.month:
            return self.month < other.month
        return self.day < other.day

    @staticmethod
    def _check_valid_year(s: str) -> None:
        try:
            year = int(s)
        except ValueError:
            raise ValueError(f"Invalid year format: {s!r}")
        if not (1 <= year <= 9999):
            raise ValueError(f"Year must be between 1 and 9999, got {year}")

    @staticmethod
    def _check_valid_month(s: str) -> None:
        try:
            m = int(s)
        except ValueError:
            raise ValueError(f"Invalid month format: {s!r}")
        if not (1 <= m <= 12):
            raise ValueError(f"Month must be between 1 and 12, got {m}")

    @classmethod
    def _check_valid_day_for_month(cls, day_str: str, month: int, year: int) -> None:
        try:
            day = int(day_str)
        except ValueError:
            raise ValueError(f"Invalid day format: {day_str!r}")
        if month == 2 and cls._is_leap_year(year):
            max_day = 29
        else:
            max_day = cls.DAYS_IN_MONTH[month - 1]
        if not (1 <= day <= max_day):
            raise ValueError(f"Day {day} is out of range for month {month} and year {year}")

    @staticmethod
    def _is_leap_year(year: int) -> bool:
        return (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0)
