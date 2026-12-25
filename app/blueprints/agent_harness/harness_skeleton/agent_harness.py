"""ReAct 主循环：让模型和本地工具按步骤协作。"""

import json

from openai.types.chat import (
    ChatCompletionAssistantMessageParam,
    ChatCompletionMessageFunctionToolCallParam,
    ChatCompletionMessageParam,
    ChatCompletionSystemMessageParam,
    ChatCompletionToolMessageParam,
    ChatCompletionUserMessageParam,
)

from .model_interface import ChatModel
from .tool_registry import ToolRegistry
from .tracer import Tracer


class AgentHarness:
    """管理消息、模型调用、工具执行和循环结束条件。"""

    def __init__(
        self,
        model: ChatModel,
        tools: ToolRegistry,
        tracer: Tracer,
        max_steps: int = 5,
    ):
        # 依赖由外面传进来，方便分别替换模型、工具和轨迹记录器。
        self.model = model
        self.tools = tools
        self.tracer = tracer
        self.max_steps = max_steps
        self.messages: list[ChatCompletionMessageParam] = [
            ChatCompletionSystemMessageParam(
                role="system",
                content="你是一个会使用工具的智能体。需要计算或查询时先调用工具，再根据工具结果回答用户。",
            ),
        ]

    def run(self, user_input: str) -> str:
        """运行 ReAct 循环，直到模型回答或达到最大轮数。"""
        self.messages.append(
            ChatCompletionUserMessageParam(role="user", content=user_input)
        )
        self.tracer.record("user_input", {"text": user_input})

        for step in range(1, self.max_steps + 1):
            # 思考：模型根据对话和工具说明，选择回答或请求工具。
            assistant_message: ChatCompletionAssistantMessageParam = self.model.chat(
                messages=self.messages,
                tools=self.tools.get_tool_list(),
            )
            self.tracer.record(
                "model_response",
                {"step": step, "message": assistant_message},
            )

            tool_calls = assistant_message.get("tool_calls", [])

            # 没有工具调用，说明模型已经准备好直接回答。
            if not tool_calls:
                self.messages.append(assistant_message)
                content = assistant_message.get("content")
                return content if isinstance(content, str) else ""

            # 先保存模型发出的工具调用消息，下一轮 API 请求需要完整对话。
            self.messages.append(assistant_message)

            for tool_call in tool_calls:
                # SDK 类型还允许其他 tool call；当前案例只注册 function 工具。
                if tool_call["type"] != "function":
                    continue

                function_tool_call: ChatCompletionMessageFunctionToolCallParam = tool_call
                function = function_tool_call["function"]
                tool_name = function["name"]
                arguments = json.loads(function["arguments"] or "{}")

                # 行动：Harness 根据名称找到 Python 函数并执行。
                result = self.tools.run(tool_name, arguments)
                self.tracer.record(
                    "tool_execute",
                    {"tool": tool_name, "arguments": arguments, "result": result},
                )

                # 观察：把执行结果作为 tool 消息放回对话。
                # tool_call_id 用来告诉模型，这条结果对应哪一次调用。
                self.messages.append(
                    ChatCompletionToolMessageParam(
                        role="tool",
                        tool_call_id=function_tool_call["id"],
                        content=json.dumps(result, ensure_ascii=False),
                    )
                )

        return f"达到最大循环次数 {self.max_steps}，还没有得到最终回答。"
