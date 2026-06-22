TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "获取当前日期和时间",
        },
    },
    {
        "type": "function",
        "function": {
            "name": "summarize_text",
            "description": "对一段文本进行总结",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {
                        "type": "string",
                        "description": "需要总结的文本",
                    },
                },
                "required": ["text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "translate_text",
            "description": "将文本翻译成指定语言",
            "parameters": {
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "需要翻译的文本"},
                    "target_language": {
                        "type": "string",
                        "description": "目标语言，如中文、英文、日文等",
                    },
                },
                "required": ["text", "target_language"],
            },
        },
    },
]


def execute_tool(name: str, args: dict) -> str:
    if name == "get_current_time":
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    if name == "summarize_text":
        text = args["text"]
        return f"[需要调用 LLM 总结] {text[:100]}..."
    if name == "translate_text":
        text = args["text"]
        target = args["target_language"]
        return f"[需要调用 LLM 翻译为 {target}] {text[:100]}..."
    return f"未知工具: {name}"
