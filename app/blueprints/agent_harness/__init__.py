"""Agent Harness 学习主题：把 ReAct 循环接入 Flask。"""

from flask import Blueprint

# 本专题的接口统一使用 /agent-harness 开头。
bp = Blueprint("agent_harness", __name__, url_prefix="/agent-harness")

# 导入控制器后，/chat 路由会注册到上面的 bp。
from . import controllers  # noqa: E402,F401
