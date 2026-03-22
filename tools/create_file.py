from .core import ToolExecutorResult, run_tool, tool, WORKING_DIR
from common.utils import wrap_exception, wrap
from pydantic import Field


@tool()
def create_file(
    file_path: str,
    content: str,
    overwrite: bool = Field(False, description="是否允许覆盖写现有文件"),
) -> ToolExecutorResult:
    """
    使用 content 内容创建文件。
    """
    with open(
        WORKING_DIR / file_path,
        mode="w" if overwrite else "x",
        encoding="utf-8",
        newline="\n",
    ) as file:
        size = file.write(content)
        return {"content": wrap("result", f"New size: {size}.")}
