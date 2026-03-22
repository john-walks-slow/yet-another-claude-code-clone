from enum import Enum

from dotenv import load_dotenv
from dataclasses import dataclass
from typing import Literal, Optional, TypedDict, get_args, get_origin, get_type_hints
from .env_types import LogLevel
from .shell_configs import get_subprocess_default_shell, ShellConfigKey
import platform

import os


@dataclass
class AppEnv:
    ANTHROPIC_BASE_URL: str
    ANTHROPIC_API_KEY: str
    ANTHROPIC_MODEL: str
    LOG_LEVEL: LogLevel
    SHOW_THINKING: bool
    MAX_AUTO_TURN: int
    DEFAULT_SHELL: ShellConfigKey


def init_env():
    load_dotenv()
    app_env = AppEnv(
        LOG_LEVEL=LogLevel.INFO,
        ANTHROPIC_API_KEY="",
        ANTHROPIC_BASE_URL="",
        ANTHROPIC_MODEL="",
        SHOW_THINKING=False,
        MAX_AUTO_TURN=10,
        DEFAULT_SHELL=get_subprocess_default_shell(),
    )
    for k, t in get_type_hints(AppEnv).items():
        if k not in os.environ:
            continue
        untyped_value: str = os.environ[k].strip()
        typed_value = None
        if t is str:
            typed_value = untyped_value
        elif t is bool:
            if untyped_value.lower() == "true":
                typed_value = True
            if untyped_value.lower() == "false":
                typed_value = False
        elif isinstance(t, type) and issubclass(t, Enum):
            untyped_value = untyped_value.upper()
            if hasattr(t, untyped_value):
                typed_value = getattr(LogLevel, untyped_value)
        elif get_origin(t) is Literal:
            literal_values = get_args(t)
            if untyped_value in literal_values:
                typed_value = untyped_value
        if typed_value is not None:
            setattr(app_env, k, typed_value)
    return app_env


env = init_env()
if env.LOG_LEVEL is LogLevel.DEBUG:
    print(env)
