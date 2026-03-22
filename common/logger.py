from enum import Enum
from typing import Iterable, List

from anthropic._utils import is_iterable
from anthropic.types import ContentBlock

from .env import env
from datetime import datetime
from .styled import styled, Color
from .env_types import LogLevel

LEVEL_COLORS: dict[LogLevel, Color] = {
    LogLevel.DEBUG: Color.PURPLE,
    LogLevel.INFO: Color.BLUE,
    LogLevel.WARN: Color.YELLOW,
    LogLevel.ERROR: Color.RED,
}


def log(level: LogLevel, content: str):
    if level.value >= env.LOG_LEVEL.value:
        level_color = LEVEL_COLORS[level]
        print(
            styled(f"[{datetime.now().strftime("%H:%M:%S")}]", fg=level_color)
            + styled(f"[{level.name[:1]}] ", fg=level_color)
            + styled(content, fg=level_color)
        )


def log_objects(obj: object | List[object]):
    objs: Iterable[object] = obj if isinstance(obj, List) else (obj,)
    for b in objs:
        log(LogLevel.DEBUG, f"{b}")


if __name__ == "__main__":
    log(LogLevel.INFO, "INFO")
    log(LogLevel.DEBUG, "DEBUG")
    log(LogLevel.WARN, "WARN")
    log(LogLevel.ERROR, "ERROR")
