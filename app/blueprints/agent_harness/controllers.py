"""Agent Harness 的 HTTP 接口。"""

from flask import jsonify, request

from . import bp
from . import services


@bp.route("/chat", methods=["POST"])
def chat():
    """接收一条用户消息，返回答案和 ReAct 轨迹。

    请求示例：{"message": "现在几点？另外 5322 加 3109 等于多少？"}
    """
    data = request.get_json(silent=True) or {}
    return jsonify(services.run_agent(data.get("message", "")))
