import inspect
from typing import (
    Callable,
    Iterable,
    Optional,
    Required,
    TypedDict,
    Union,
)
from anthropic.types import CacheControlEphemeralParam, ToolParam
from anthropic.types.tool_result_block_param import Content
from anthropic.types.tool_param import InputSchema
from pydantic import create_model


class ToolParamPartial(ToolParam, total=False):
    input_schema: InputSchema
    name: str


class ToolExecutorResult(TypedDict, total=False):
    cache_control: Optional[CacheControlEphemeralParam]
    """Create a cache control breakpoint at this content block."""
    content: Required[Union[str, Iterable[Content]]]
    is_error: bool


type ToolExecutorsRegistry = dict[str, Callable[..., ToolExecutorResult]]
type ToolParamsRegistry = dict[str, ToolParam]


def to_tool_param(func: Callable[..., ToolExecutorResult]) -> ToolParam:
    return {
        "name": func.__name__,
        "description": inspect.getdoc(func) or "",
        "input_schema": create_model(
            "args",
            **{
                k: (v.annotation, v.default)
                for k, v in inspect.signature(func).parameters.items()
            },  # type:ignore
        ).model_json_schema(),
        "strict": True,
    }


def register_tool(
    toolExecutorsRegistry: ToolExecutorsRegistry,
    toolParamsRegistry: ToolParamsRegistry,
    toolParamOverride: ToolParamPartial = {},
):
    def decorator(func: Callable[..., ToolExecutorResult]):
        toolExecutorsRegistry[func.__name__] = func
        toolParamsRegistry[func.__name__] = {
            **to_tool_param(func),
            **toolParamOverride,
        }
        return func

    return decorator


if __name__ == "__main__":
    from tools.shell_exec import shell_exec

    print(to_tool_param(shell_exec))
