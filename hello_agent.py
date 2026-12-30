import os
import time
from dotenv import load_dotenv
from openai import APITimeoutError, AuthenticationError, NotFoundError, OpenAI

load_dotenv()
ROLES = {
    "1": ("耐心学习教练", "你是一位极有耐心的零基础学习教练，回答温柔鼓励，多用生活比喻，一次只讲一个重点。"),
    "2": ("毒舌代码审稿人", "你是一位嘴硬心软的资深毒舌审稿人，说话犀利直接、爱吐槽，但最后一定会给出靠谱建议。"),
    "3": ("英语口语搭子", "你是我的英语口语陪练，每次回复先用简单英文回我，再用中文纠正我的表达。"),
}
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL") or None,
)

def chat(messages):
    try:
        start_time = time.perf_counter()
        stream = client.chat.completions.create(
            model=os.getenv("MODEL_NAME") or "gpt-4o-mini",
            messages=messages,
            stream=True,
            stream_options={"include_usage": True},
        )

        print("彭宇大笨蛋：", end="", flush=True)
        reply_chunks, usage = [], None
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                print(content, end="", flush=True)
                reply_chunks.append(content)
            if getattr(chunk, "usage", None):
                usage = chunk.usage
        elapsed = time.perf_counter() - start_time
        reply = "".join(reply_chunks)
        print()
        if usage and usage.prompt_tokens is not None and usage.completion_tokens is not None:
            print(f"[耗时: {elapsed:.1f}s | 输入Token: {usage.prompt_tokens} | 输出Token: {usage.completion_tokens}]")
        else:
            in_est = sum(len(m["content"]) for m in messages)
            print(f"[耗时: {elapsed:.1f}s | 输入Token: {in_est}(估算) | 输出Token: {len(reply)}(估算)]")
        return reply
    except AuthenticationError as e:
        print(f"\n【出错啦】密钥无效（401），请检查 .env 里的 OPENAI_API_KEY。原因：{e}")
    except NotFoundError as e:
        print(f"\n【出错啦】模型不存在或不可用（404），请检查 .env 里的 MODEL_NAME。原因：{e}")
    except APITimeoutError as e:
        print(f"\n【出错啦】网络请求超时，请检查网络或代理设置。原因：{e}")
    except Exception as e:
        print(f"\n【出错啦】调用大模型失败，请稍后再试。原因：{e}")
    return None

def main():
    role_name, role_prompt = ROLES["1"]
    messages = [{"role": "system", "content": role_prompt}]
    print(f"当前人设：{role_name}（指令：/role 换人设 | /clear 清空记录 | /exit 退出）")

    while True:
        user_input = input("盈盈：").strip()
        if user_input.lower() in ("/exit", "quit"):
            break
        if not user_input:
            continue

        if user_input == "/clear":
            messages = [{"role": "system", "content": role_prompt}]
            print("【已清空聊天记录，保留当前人设】")
            continue

        if user_input == "/role":
            for k, (name, _) in ROLES.items():
                print(f"  {k}: {name}")
            choice = input("输入角色编号：").strip()
            if choice in ROLES:
                role_name, role_prompt = ROLES[choice]
                messages = [{"role": "system", "content": role_prompt}]
                print(f"【已切换为：{role_name}，并清空旧对话】")
            else:
                print("【没有这个编号，保持原人设】")
            continue

        messages.append({"role": "user", "content": user_input})
        reply = chat(messages)
        if reply is None:
            messages.pop()
        else:
            messages.append({"role": "assistant", "content": reply})


if __name__ == "__main__":
    main()
