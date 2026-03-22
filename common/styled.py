from enum import Enum
from functools import partial
from typing import NotRequired, TypedDict


class Color(Enum):
    BLACK = 30
    RED = 31
    GREEN = 32
    YELLOW = 33
    BLUE = 34
    PURPLE = 35
    TEAL = 36
    WHITE = 37
    BRIGHT_BLACK = 90
    BRIGHT_RED = 91
    BRIGHT_GREEN = 92
    BRIGHT_YELLOW = 93
    BRIGHT_BLUE = 94
    BRIGHT_PURPLE = 95
    BRIGHT_TEAL = 96
    BRIGHT_WHITE = 97


class Style(Enum):
    BOLD = 1
    ITALIC = 3
    UNDERLINE = 4
    FLICKER = 5
    INVERT = 7
    HIDDEN = 8
    STRIKETHROUGH = 9


def styled(
    text: str,
    fg: Color | None = None,
    bg: Color | None = None,
    styles: list[Style] = [],
):
    codes = [str(style.value) for style in styles]
    if fg:
        codes.append(str(fg.value))
    if bg:
        codes.append(str(10 + bg.value))
    return f"\033[{';'.join(codes)}m{text}\033[0m" if len(codes) > 0 else text


normal = partial(styled)
thinking = partial(styled, fg=Color.BRIGHT_BLACK, styles=[Style.ITALIC])
link = partial(styled, fg=Color.BLUE, styles=[Style.UNDERLINE])
success = partial(styled, fg=Color.GREEN, styles=[Style.BOLD])
error = partial(styled, fg=Color.RED, styles=[Style.BOLD])
dim = partial(styled, fg=Color.BRIGHT_BLACK)
emphasis = partial(styled, fg=Color.BRIGHT_TEAL)
secondary = partial(styled, fg=Color.BRIGHT_BLUE)
special = partial(styled, fg=Color.BRIGHT_PURPLE)

if __name__ == "__main__":
    print(normal("normal"))
    print(thinking("thinking"))
    print(link("link"))
    print(success("success"))
    print(error("error"))
