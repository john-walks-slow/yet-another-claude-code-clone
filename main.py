from typing import Iterable, List

from anthropic import Anthropic
from anthropic.types import MessageParam, ToolResultBlockParam
from tools.core import TOOL_PARAMS, run_tool
from common import llm, styled
from common.utils import wrap
from common.logger import LogLevel, log, log_objects
from common.env import env
import strings

if __name__ == "__main__":
    history: List[MessageParam] = []
    # 是否需要停止等待用户输入
    require_user_input: bool = True
    # 自动进行的轮数
    auto_turn: int = 0
    print(styled.emphasis(strings.WELCOME))
    try:
        while True:
            if require_user_input:
                prompt = input("> ")
                if not prompt:
                    continue
                history.append({"role": "user", "content": prompt})
                auto_turn = 0
            require_user_input = True
            response = llm.create_messages(
                messages=history,
                tools=TOOL_PARAMS.values(),
                system=strings.SYSTEM_PROMPT,
            )
            history.append({"role": "assistant", "content": response.content})
            for block in response.content:
                log_objects(block)
                match block.type:
                    case "text":
                        print(styled.normal(block.text.strip()))
                        pass
                    case "thinking":
                        if env.SHOW_THINKING:
                            print(styled.thinking(block.thinking.strip()))
                        pass
                    case "tool_use":
                        res = run_tool(block.name, block.input)
                        toolResultBlock: ToolResultBlockParam = {
                            "tool_use_id": block.id,
                            "type": "tool_result",
                            "is_error": False,
                            **res,
                        }
                        log_objects(toolResultBlock)
                        history.append({"role": "user", "content": (toolResultBlock,)})
                        pass
            if response.stop_reason == "tool_use":
                require_user_input = False
            auto_turn += 1
            if auto_turn >= env.MAX_AUTO_TURN:
                history.append(
                    {
                        "role": "user",
                        "content": wrap(
                            "system", "Max auto turn exceeded. Waiting for user input."
                        ),
                    }
                )
                require_user_input = True
    except KeyboardInterrupt:
        print(styled.secondary(strings.FAREWELL))
