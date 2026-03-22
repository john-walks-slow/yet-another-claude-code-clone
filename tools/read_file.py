from .core import ToolExecutorResult, run_tool, tool, WORKING_DIR
from common.utils import wrap_exception, wrap


@tool()
def read_file(
    file_path: str, start_line: int = 0, max_lines: int = 500
) -> ToolExecutorResult:
    """
    读取文件内容。
    """
    with open(WORKING_DIR / file_path, encoding="utf-8", mode="r", newline="\n") as f:
        content = f.read()
        content = content.split("\n")
        return {
            "content": "\n".join(content[start_line : start_line + max_lines]),
            "is_error": False,
        }
