from functools import partial
import os
from pathlib import Path
from typing import Callable

from anthropic.types import ToolParam
from common.tool_decorator import ToolExecutorResult, ToolParamPartial, register_tool
from common.utils import dict_repr_short, wrap_exception
from common import styled

WORKING_DIR = Path(os.getcwd())

TOOL_PARAMS: dict[str, ToolParam] = {}
TOOL_EXECUTORS: dict[str, Callable[..., ToolExecutorResult]] = {}


def tool(override: ToolParamPartial = {}):
    return register_tool(
        toolParamsRegistry=TOOL_PARAMS,
        toolExecutorsRegistry=TOOL_EXECUTORS,
        toolParamOverride=override,
    )


def run_tool(id: str, args: dict[str, object]) -> ToolExecutorResult:
    try:
        if id not in TOOL_EXECUTORS:
            raise ValueError(f"Tool {id} not found.", True)
        print(styled.dim(f"Executing: {id} ({dict_repr_short(args)})"))
        res = TOOL_EXECUTORS[id](**args)
        print(styled.success(f"{res['content']}"))
        return res
    except Exception as e:
        print(styled.error(f"{e}"))
        return {
            "is_error": True,
            "content": wrap_exception(e),
        }
