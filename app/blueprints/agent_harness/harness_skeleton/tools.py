"""本案例提供给 Agent 使用的本地工具。"""

from datetime import datetime

from .tool_registry import ToolRegistry


def get_current_time() -> str:
    """返回运行机器当前时间。"""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def add(num1: float, num2: float) -> float:
    """把两个数字相加。"""
    return num1 + num2


def build_tool_registry() -> ToolRegistry:
    """创建工具注册表。"""
    registry = ToolRegistry()

    registry.register(
        name="get_current_time",
        function=get_current_time,
        description="获取当前系统时间，不需要参数。",
        parameters={
            "type": "object",
            "properties": {},
            "required": [],
        },
    )
    registry.register(
        name="add",
        function=add,
        description="计算两个数字的和。",
        parameters={
            "type": "object",
            "properties": {
                "num1": {"type": "number", "description": "第一个数字"},
                "num2": {"type": "number", "description": "第二个数字"},
            },
            "required": ["num1", "num2"],
        },
    )

    return registry
