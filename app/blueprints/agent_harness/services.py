"""把模型、工具、Harness 和轨迹记录器组装起来。"""

from .config import config
from .harness_skeleton import AgentHarness, ModelAdapter, Tracer, build_tool_registry


def run_agent(user_input: str) -> dict:
    """运行一轮 Agent，并返回答案与可读的运行轨迹。"""
    # 每次请求都创建新的对话和轨迹，避免不同用户的消息混在一起。
    tracer = Tracer()
    agent = AgentHarness(
        model=ModelAdapter(config),
        tools=build_tool_registry(),
        tracer=tracer,
        max_steps=config.max_steps,
    )

    answer = agent.run(user_input)
    tracer.save(config.trace_path)

    return {
        "answer": answer,
        "trace": tracer.events,
    }
