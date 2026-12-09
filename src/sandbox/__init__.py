def greeting(name: str) -> str:
    return f"Hello, {name}!"


def farewell(name: str) -> str:
    return f"Goodbye, {name}!"


def shout(name: str) -> str:
    return f"{name.upper()}!"


def whisper(name: str) -> str:
    return f"{name.lower()}..."


def title_case(text: str) -> str:
    return " ".join(word.capitalize() for word in text.split(" "))
