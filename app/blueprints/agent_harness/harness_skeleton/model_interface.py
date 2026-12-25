"""模型适配器需要遵守的最小接口。"""

from typing import Protocol

from openai.types.chat import (
    ChatCompletionAssistantMessageParam,
    ChatCompletionMessageParam,
    ChatCompletionToolParam,
)


class ChatModel(Protocol):
    """AgentHarness 只要求模型能接收消息和工具，并返回一条消息。

    这样 ReAct 循环不需要知道具体使用哪家模型 SDK。
    """

    def chat(
        self,
        messages: list[ChatCompletionMessageParam],
        tools: list[ChatCompletionToolParam],
    ) -> ChatCompletionAssistantMessageParam: ...
