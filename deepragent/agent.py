from openai import OpenAI
from .llm import get_client, MODEL
from .tools import TOOL_DEFINITIONS, execute_tool

SYSTEM_PROMPT = """你是一个智能助手，可以调用工具来帮助用户完成任务。
如果用户询问知识库中的内容，请告知用户先通过检索功能获取相关信息。
对于简单的工具调用，直接使用可用工具完成。"""


def run_agent(user_input: str, context: str = "") -> str:
    client = get_client()
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]
    if context:
        messages.append({
            "role": "system",
            "content": f"以下是检索到的相关文档内容：\n{context}",
        })
    messages.append({"role": "user", "content": user_input})

    max_turns = 5
    for _ in range(max_turns):
        resp = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOL_DEFINITIONS,
        )
        msg = resp.choices[0].message

        if not msg.tool_calls:
            return msg.content or ""

        messages.append(msg)
        for tc in msg.tool_calls:
            import json
            name = tc.function.name
            args = json.loads(tc.function.arguments) if tc.function.arguments else {}
            result = execute_tool(name, args)
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result,
            })

    return "已达最大工具调用轮次。"
