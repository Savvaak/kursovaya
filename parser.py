from ListForParser import MyList


def parse(string: str, sep: str = ' ') -> MyList[str]:
    if not isinstance(string, str):
        raise TypeError(f"Expected str, got {type(string).__name__}")
    if not isinstance(sep, str):
        raise TypeError(f"Expected str, got {type(sep).__name__}")
    if sep == "":
        raise ValueError("Separator must not be empty")

    components: MyList[str] = MyList[str]()
    start_i: int = 0
    sep_len: int = len(sep)
    while True:
        index: int = string.find(sep, start_i)
        if index == -1:
            components.append(string[start_i:])
            break
        components.append(string[start_i:index])
        start_i = index + sep_len

    return components
