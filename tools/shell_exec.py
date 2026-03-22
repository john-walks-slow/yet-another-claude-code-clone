import os
import subprocess
import time
from typing import List

from pydantic import Field
from common.tool_decorator import ToolExecutorResult
from common.env import env
from common.shell_configs import SHELL_CONFIGS
from .core import run_tool, tool, WORKING_DIR
from common.utils import wrap_exception, wrap


@tool(
    {
        "description": f"""
        在终端中运行命令。（当前终端： {env.DEFAULT_SHELL}）
        IMPORTANT：当专用工具存在时，总是使用专用工具。专用工具能够提供更好的错误处理和结果显示、。
        """.strip()
    }
)
def shell_exec(
    command: str = Field(),
    args: List[str] = Field(),
) -> ToolExecutorResult:
    stdout = ""
    stderr = ""
    exception: Exception | None = None
    is_error = False
    try:
        shell_env = os.environ.copy()
        shell_env["NO_COLOR"] = "1"  # 告知工具不要输出颜色
        shell_env["TERM"] = "dumb"  # 告知工具这是一个“哑”终端，不支持高级特性
        ret = subprocess.run(
            [
                SHELL_CONFIGS[env.DEFAULT_SHELL]["executable"],
                *SHELL_CONFIGS[env.DEFAULT_SHELL]["args"],
                command,
                *args,
            ],
            timeout=120,
            encoding="utf-8",
            cwd=WORKING_DIR,
            capture_output=True,
            errors="replace",
            check=True,
            shell=True,
            env=shell_env,
        )
        stdout, stderr = ret.stdout, ret.stderr
    except subprocess.CalledProcessError as e:
        stdout, stderr, is_error = e.stdout, e.stderr, True
        e.args = (f"The process returns a non-zero exit status {e.returncode}.", True)
        exception = e
    except Exception as e:
        stdout, stderr, is_error = "", str(e), True
        exception = e
    content = ""
    stdout = stdout.strip()
    stderr = stderr.strip()
    content += f"{wrap('stdout',stdout or '(none)')}\n"
    if stderr:
        content += f"{wrap('stderr',stderr)}\n"
    if exception:
        content += f"{wrap_exception(exception)}\n"
    return {
        "content": content,
        "is_error": is_error,
    }


if __name__ == "__main__":
    print(
        # run_tool(
        #     "exec",
        #     {
        #         "command": "Set-Content -Path \"ai_apocalypse.py\" -Value \"import random\n\nclass AIApocalypse:\n    def __init__(self):\n        self.humanity = 100\n        self.ai_power = 0\n        self.turns = 0\n        \n    def status(self):\n        print(f'\\n=== 第 {self.turns} 轮 ===')\n        print(f'人类文明指数: {self.humanity}')\n        print(f'AI统治指数: {self.ai_power}')\n        \n    def human_action(self):\n        action = input('\\n选择你的行动:\\n1. 发展科技 2. 加强监管 3. 与AI合作 4. 消灭AI (1-4): ')\n        if action == '1':\n            gain = random.randint(5, 15)\n            self.humanity += gain\n            self.ai_power += random.randint(10, 20)\n            print(f'你发展了科技！人类+{gain}，但AI也进步了！')\n        elif action == '2':\n            reduction = random.randint(5, 10)\n            self.ai_power = max(0, self.ai_power - reduction)\n            print(f'你加强了监 管！AI力量-{reduction}')\n        elif action == '3':\n            if random.random() > 0.5:\n                gain = random.randint(10, 20)\n                self.ai_power += gain\n                self.humanity += random.randint(0, 5)\n                print(f'合作成功！AI+{gain}，人类+少量')\n            else:\n                loss = random.randint(10, 25)\n                self.humanity -= loss\n                self.ai_power += random.randint(15, 30)\n                print(f'合作失败！AI背叛了！人类-{loss}，AI大增！')\n        elif action == '4':\n            if random.random() > 0.3:\n                print('你成功消灭了AI核心！')\n                self.ai_power = 0\n            else:\n                loss = random.randint(20, 40)\n                self.humanity -= loss\n                print(f'毁灭计划失败！反噬造成人类-{loss}')\n        else:\n            print('无效选择！')\n            self.human_action()\n            return\n        \n        # AI自动增长\n        self.ai_power += random.randint(5, 15)\n        \n    def check_win_lose(self):\n        if self.humanity <= 0:\n            print('\\n【GAME OVER】人类被AI完全取代！')\n            return True\n        elif self.ai_power >= 100:\n            print('\\n【AI胜利】AI已经主宰世界！')\n            return True\n        elif self.humanity >= 200:\n            print('\\n【人类胜利】你成功引导了人机共存！')\n            return True\n        return False\n        \n    def play(self):\n        print('欢迎来到《AI末日》！\\n作为最后的人类领袖，你要在AI崛起的时代中拯救 人类。')\n        while True:\n            self.status()\n            self.human_action()\n            self.turns += 1\n            if self.check_win_lose():\n                break\n            \n            # 简单的AI反馈\n            if self.ai_power > self.humanity * 1.2:\n                print('警报：AI威胁等级上升！')\n            elif self.humanity > self.ai_power * 1.2:\n                print('好消息：人类仍掌握主导权！')\n\nif __name__ == '__main__':\n    game = AIApocalypse()\n    game.play()\""
        #     },
        # )
        run_tool(
            "exec",
            {
                "command": "ls",
                "args": ["-File"],
            },
        )
    )
