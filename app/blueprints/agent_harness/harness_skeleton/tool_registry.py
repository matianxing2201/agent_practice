"""工具注册表：集中保存工具说明和对应的 Python 函数。"""

from typing import Any, Callable

from openai.types.chat import ChatCompletionToolParam
from openai.types.shared_params import FunctionParameters


class ToolRegistry:
    """注册工具、提供给模型的工具说明，并在本地执行工具。"""

    def __init__(self):
        # key 是模型看到的工具名称，value 保存描述、参数和实际函数。
        self._tools: dict[str, dict[str, Any]] = {}

    def register(
        self,
        name: str,
        function: Callable[..., Any],
        description: str,
        parameters: FunctionParameters,
    ) -> None:
        """把一个 Python 函数登记成模型可以请求调用的工具。"""
        self._tools[name] = {
            "function": function,
            "description": description,
            "parameters": parameters,
        }

    def get_tool_list(self) -> list[ChatCompletionToolParam]:
        """生成模型 API 所需的 function calling 工具描述。"""
        tool_list: list[ChatCompletionToolParam] = []

        for name, tool in self._tools.items():
            tool_list.append(
                {
                    "type": "function",
                    "function": {
                        "name": name,
                        "description": tool["description"],
                        # API 字段名是 parameters，里面放 JSON Schema。
                        "parameters": tool["parameters"],
                    },
                }
            )

        return tool_list

    def run(self, name: str, arguments: dict[str, Any]) -> Any:
        """按名称找到本地函数并执行，返回执行结果。"""
        tool = self._tools.get(name)
        if tool is None:
            return {"error": f"没有注册名为 {name} 的工具"}

        try:
            return tool["function"](**arguments)
        except Exception as error:
            # 工具异常作为结果交回模型，让模型有机会解释或继续处理。
            return {"error": str(error)}
