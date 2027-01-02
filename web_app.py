import os
import gradio as gr
from dotenv import load_dotenv
from openai import OpenAI
from agent_loop import TOOLS_SCHEMA, run_agent

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL") or None,
)
MODEL_NAME = os.getenv("MODEL_NAME") or "gpt-4o-mini"


def format_trace(trace):
    if not trace:
        return "本轮没有调用工具（AI 直接回答）。"
    lines = [
        "| 步骤 | 工具名 | 参数 | 状态 | 耗时 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for item in trace:
        args_text = str(item["args"]).replace("|", "\\|")
        lines.append(
            f"| Step {item['step']} | `{item['tool']}` | `{args_text}` | {item['status']} | {item['cost_ms']}ms |"
        )
    return "\n".join(lines)


def send_message(user_text, history):
    user_text = (user_text or "").strip()
    if not user_text:
        return "", history, history, "暂无执行记录。"

    try:
        reply, trace = run_agent(client, MODEL_NAME, user_text, TOOLS_SCHEMA)
        trace_md = format_trace(trace)
    except Exception as e:
        reply = f"【出错啦】调用大模型失败，请检查 .env 或网络后重试。原因：{e}"
        trace_md = "本轮调用出错，未完成。"

    new_history = history + [
        {"role": "user", "content": user_text},
        {"role": "assistant", "content": reply},
    ]
    return "", new_history, new_history, trace_md


def clear_chat():
    return [], [], "暂无执行记录。"


with gr.Blocks(title="Mini Agent OS v0.2") as demo:
    gr.Markdown("# Mini Agent OS v0.2")
    gr.Markdown("原生工具调用循环 · 4 个本地安全工具（限定 `workspace/`）· 报错自愈 · 步骤轨迹")
    with gr.Accordion("查看 AI 执行步骤与工具轨迹", open=False):
        trace_panel = gr.Markdown("暂无执行记录。")
    chatbot = gr.Chatbot(label="对话窗口", height=380)
    history_state = gr.State([])
    with gr.Row():
        msg = gr.Textbox(
            placeholder="试试：帮我看看 workspace 有什么文件，读一下 todo.txt，把计划整理写进 plan.md",
            show_label=False,
            scale=5,
        )
        send_btn = gr.Button("发送", variant="primary", scale=1)
        clear_btn = gr.Button("清空对话", scale=1)

    msg.submit(send_message, [msg, history_state], [msg, chatbot, history_state, trace_panel])
    send_btn.click(send_message, [msg, history_state], [msg, chatbot, history_state, trace_panel])
    clear_btn.click(clear_chat, outputs=[chatbot, history_state, trace_panel])


if __name__ == "__main__":
    demo.launch()
