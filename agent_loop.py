import json
import os
import time
from dotenv import load_dotenv
from openai import OpenAI
from tools.file_tools import list_files, read_file, search_text, write_file

load_dotenv()

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "列出 workspace 文件夹里的所有文件名",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取 workspace 里的指定文本文件",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "文件名，如 todo.txt"}
                },
                "required": ["filename"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "把文字写入 workspace 里的指定文件",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {"type": "string", "description": "文件名，如 plan.md"},
                    "content": {"type": "string", "description": "要写入的完整文本内容"},
                },
                "required": ["filename", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_text",
            "description": "在 workspace 所有 txt/md 文件里搜索包含关键词的行",
            "parameters": {
                "type": "object",
                "properties": {
                    "keyword": {"type": "string", "description": "要搜索的关键词，如 Python"}
                },
                "required": ["keyword"],
            },
        },
    },
]

TOOL_REGISTRY = {
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
    "search_text": search_text,
}


def safe_execute(name, args):
    """安全执行器：查登记表分发工具，出错绝不闪退并把中文提示喂回给 AI"""
    func = TOOL_REGISTRY.get(name)
    if func is None:
        return f"错误：找不到名为 {name} 的工具，可用：{' / '.join(TOOL_REGISTRY.keys())}"
    try:
        return func(**args)
    except FileNotFoundError:
        return f"错误：找不到文件 {args.get('filename')}。请先调用 list_files 查看真实文件名！"
    except Exception as e:
        return f"工具执行失败（{type(e).__name__}）：{e}。请检查参数后重试。"


def run_with_trace(name, args, step_no):
    """在 safe_execute 外面套一层计时与记录小账本"""
    start = time.time()
    output = safe_execute(name, args)
    cost_ms = round((time.time() - start) * 1000, 1)
    status = "ERR" if str(output).startswith("错误") or str(output).startswith("工具执行失败") else "OK"
    record = {
        "step": step_no,
        "tool": name,
        "args": args,
        "status": status,
        "cost_ms": cost_ms,
        "preview": str(output)[:60],
    }
    print(f"[Step {step_no}] 工具={name} | 参数={args} | 状态={status} | 耗时={cost_ms}ms")
    return output, record


def run_agent(client, model_name, user_query, tools_schema, max_steps=8):
    messages = [
        {"role": "system", "content": "你是严谨的本地助手，查文件请调工具，不要瞎猜。"},
        {"role": "user", "content": user_query},
    ]
    trace = []
    for step in range(1, max_steps + 1):
        resp = client.chat.completions.create(
            model=model_name,
            messages=messages,
            tools=tools_schema,
        )
        msg = resp.choices[0].message
        messages.append(msg)  # 1. 把回复/点菜条记进历史
        if not msg.tool_calls:  # 2. 没点菜 -> 干完活，直接答！
            return msg.content, trace
        for call in msg.tool_calls:  # 3. 逐个执行大模型点的工具
            name = call.function.name
            args = json.loads(call.function.arguments or "{}")
            result, record = run_with_trace(name, args, step)
            trace.append(record)
            messages.append(
                {"role": "tool", "tool_call_id": call.id, "content": str(result)}
            )
    return "已达到最大步数上限（8 步），为防死循环已自动停止。", trace


if __name__ == "__main__":
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL") or None,
    )
    model_name = os.getenv("MODEL_NAME") or "gpt-4o-mini"
    query = input("你：").strip()
    if query:
        answer, _ = run_agent(client, model_name, query, TOOLS_SCHEMA)
        print("AI：", answer)
