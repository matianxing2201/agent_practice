"""把 OpenAI 兼容接口包装成 Harness 使用的模型接口。"""

from typing import cast

from openai import OpenAI
from openai.types.chat import (
    ChatCompletionAssistantMessageParam,
    ChatCompletionMessageParam,
    ChatCompletionToolParam,
)

from ..config import HarnessConfig


class ModelAdapter:
    """模型适配器：负责发请求，并把模型消息转换成普通字典。"""

    def __init__(self, config: HarnessConfig):
        # 模型地址、密钥和名称都来自 agent_harness/.env。
        self.client = OpenAI(
            base_url=config.base_url,
            api_key=config.api_key,
        )
        self.model_name = config.model_name

    def chat(
        self,
        messages: list[ChatCompletionMessageParam],
        tools: list[ChatCompletionToolParam],
    ) -> ChatCompletionAssistantMessageParam:
        """向模型发送一轮消息，返回 assistant 的消息内容。"""
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            tools=tools,
            temperature=0.2,
        )

        # 只把 message 转成字典，后面的 Harness 就不用了解 SDK 对象。
        # SDK 返回的是响应模型；转成请求消息 TypedDict，供下一轮对话继续使用。
        return cast(
            ChatCompletionAssistantMessageParam,
            response.choices[0].message.model_dump(exclude_none=True),
        )
