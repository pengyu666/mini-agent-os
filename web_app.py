import gradio as gr
from hello_agent import ROLES, chat

ROLE_MAP = {name: prompt for name, prompt in ROLES.values()}
DEFAULT_ROLE = next(iter(ROLE_MAP))


def send_message(user_text, role_name, history):
    user_text = (user_text or "").strip()
    if not user_text:
        return "", history, history

    system_prompt = ROLE_MAP[role_name]
    messages = [{"role": "system", "content": system_prompt}] + history + [
        {"role": "user", "content": user_text}
    ]
    reply = chat(messages)

    new_history = history + [{"role": "user", "content": user_text}]
    if reply is None:
        new_history.append({"role": "assistant", "content": "【出错啦】调用失败，请看终端提示并检查 .env 或网络。"})
    else:
        new_history.append({"role": "assistant", "content": reply})

    return "", new_history, new_history


def clear_chat():
    return [], []


with gr.Blocks(title="Mini Agent OS v0.1") as demo:
    gr.Markdown("# Mini Agent OS v0.1")
    role_dropdown = gr.Dropdown(
        choices=list(ROLE_MAP.keys()),
        value=DEFAULT_ROLE,
        label="选择人设",
    )
    chatbot = gr.Chatbot(label="对话窗口", height=420)
    history_state = gr.State([])
    with gr.Row():
        msg = gr.Textbox(placeholder="输入消息，按回车发送...", show_label=False, scale=5)
        send_btn = gr.Button("发送", variant="primary", scale=1)
        clear_btn = gr.Button("清空对话", scale=1)

    msg.submit(send_message, [msg, role_dropdown, history_state], [msg, chatbot, history_state])
    send_btn.click(send_message, [msg, role_dropdown, history_state], [msg, chatbot, history_state])
    clear_btn.click(clear_chat, outputs=[chatbot, history_state])
    role_dropdown.change(clear_chat, outputs=[chatbot, history_state])


if __name__ == "__main__":
    demo.launch()
