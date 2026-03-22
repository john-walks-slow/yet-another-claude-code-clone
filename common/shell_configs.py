import platform
from typing import Literal, TypedDict


class ShellConfig(TypedDict):
    executable: str
    args: list[str]


ShellConfigKey = Literal[
    "powershell",
    "pwsh",
    "cmd",
    "bash",
    "sh",
]

SHELL_CONFIGS: dict[ShellConfigKey, ShellConfig] = {
    "powershell": {"executable": "powershell.exe", "args": ["-NoProfile", "-Command"]},
    "pwsh": {"executable": "pwsh.exe", "args": ["-NoProfile", "-Command"]},
    "cmd": {"executable": "cmd.exe", "args": ["/c"]},
    "bash": {"executable": "/bin/bash", "args": ["--noprofile", "--norc", "-c"]},
    "sh": {"executable": "/bin/sh", "args": ["-f", "-c"]},
}


def get_subprocess_default_shell() -> ShellConfigKey:
    if platform.system() == "Windows":
        return "powershell"
    else:
        return "bash"
