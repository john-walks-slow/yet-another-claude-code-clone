from io import SEEK_SET

from .core import ToolExecutorResult, run_tool, tool, WORKING_DIR
from common.utils import wrap, wrap_exception


@tool()
def edit_file(
    file_path: str, search_text: str, replace_text: str
) -> ToolExecutorResult:
    """
    将文件中的第一个 search_text 替换为 replace_text。
    """
    with open(
        WORKING_DIR / file_path, encoding="utf-8", mode="r+", newline="\n"
    ) as file:
        content = file.read()
        found = content.find(search_text) > -1
        if not found:
            raise ValueError(f"Exact match of search_text not found.", True)
        file.seek(0, SEEK_SET)
        file.write(content.replace(search_text, replace_text))
        size = file.truncate()
        return {
            "content": wrap("result", f"New size: {size}."),
            "is_error": False,
        }
