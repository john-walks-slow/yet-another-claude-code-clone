from inspect import getargs
import os
import subprocess
import time
from typing import List, Literal, TypedDict, get_args

from pydantic import Field
from common.tool_decorator import ToolExecutorResult
from common.env import env
from common.shell_configs import SHELL_CONFIGS
from .core import run_tool, tool, WORKING_DIR
from common.utils import wrap_exception, wrap

TaskStatus = Literal["uncompleted", "wip", "completed"]

task_status_repr: dict[TaskStatus, str] = {
    "uncompleted": "[ ]",
    "wip": "[*]",
    "completed": "[x]",
}


class Task(TypedDict):
    task: str
    status: TaskStatus


TASKS: dict[str, Task] = {}


def tasks_repr():
    task_items = [*TASKS.items()]
    task_items.sort(key=lambda task: 1000 if task[1]["status"] == "completed" else 0)
    return "\n".join(str({i: task}) for i, task in task_items)


def tasks_repr_human():
    task_items = [*TASKS.items()]
    task_items.sort(key=lambda task: 1000 if task[1]["status"] == "completed" else 0)
    return "\n".join(
        f"{task_status_repr[task['status']]} {task['task']}" for i, task in task_items
    )


@tool()
def create_task(
    task: Task,
) -> ToolExecutorResult:
    """
    添加任务。
    NOTE: 主动使用任务列表工具记录待办事项能帮助你保持目标清晰。你的任务列表会自动添加到你的消息上下文中。
    """
    global TASKS
    new_id = "task_" + str(len(TASKS))
    TASKS[new_id] = task
    return {"content": wrap("result", f"New task created. (id: {new_id})")}


@tool()
def update_task(
    id: str,
    updated_task: Task,
) -> ToolExecutorResult:
    """
    更新单个任务。
    """
    global TASKS
    if id not in TASKS:
        return {
            "is_error": True,
            "content": wrap_exception(ValueError("Invalid task id.", True)),
        }
    TASKS[id] = updated_task
    return {"content": wrap("result", f"Update succeeded.")}


@tool()
def update_tasks(
    tasks: list[Task],
    overwrite: bool = Field(default=True, description="是否允许覆写当前任务列表"),
) -> ToolExecutorResult:
    """
    更新任务列表。
    """
    global TASKS
    if overwrite is False and len(TASKS) > 0:
        raise ValueError("Overwrite not allowed.", True)
    TASKS = {"task_" + str(i): v for i, v in enumerate(tasks)}
    return {"content": wrap("result", f"New tasks size: {len(tasks)}.")}


# @tool()
# def read_tasks() -> ToolExecutorResult:
#     """
#     读取任务列表。
#     """
#     return {"content": wrap("tasks", str(TASKS))}


if __name__ == "__main__":
    print(run_tool("create_task", {"task": {"task": "task1", "status": "uncompleted"}}))
    print(run_tool("create_task", {"task": {"task": "task2", "status": "uncompleted"}}))
    print(tasks_repr())
    print(
        run_tool(
            "update_task",
            {"id": 0, "updated_task": {"task": "task1 updated", "status": "wip"}},
        )
    )
    print(tasks_repr())
    print(
        run_tool(
            "update_tasks",
            {
                "tasks": [
                    {"task": "new task1", "status": "completed"},
                    {"task": "new task2", "status": "uncompleted"},
                ]
            },
        )
    )
    print(tasks_repr_human())
