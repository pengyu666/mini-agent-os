# Mini Agent OS v0.1

从零基础搭建的第一个 AI 对话助手（终端版 + Gradio 网页版）。

## 功能亮点

- **多轮上下文对话**：使用 `messages` 列表（列表套字典）维护完整聊天历史
- **流式打字机输出**：开启 `stream=True`，回复逐字实时打印
- **耗时与 Token 统计**：每轮结束显示 `[耗时 | 输入Token | 输出Token]`（接口不返回时按字符数估算并标注）
- **异常处理（安全气囊）**：使用 `try / except` 捕获 `401`、`404`、超时等错误，友好提示且不闪退，自动撤回失败消息
- **人设切换与斜杠指令**：内置 3 个角色（`耐心学习教练`、`毒舌代码审稿人`、`英语口语搭子`），支持 `/role`、`/clear`、`/exit`
- **内核与外壳分离**：`web_app.py` 直接复用 `hello_agent.py` 的 `ROLES` 和 `chat`，无需修改终端版代码
- **密钥安全**：通过 `python-dotenv` 从 `.env` 读取配置，并使用 `.gitignore` 防止上传泄露

## 项目结构

```text
mini-agent-os/
├── hello_agent.py   # 核心逻辑 + 终端版对话
├── web_app.py       # Gradio 网页版外壳
├── .env.example     # 环境变量配置模板
└── .gitignore       # Git 上传忽略名单（包含 .env）
```

## 快速开始

### 1. 安装依赖

```powershell
pip install openai python-dotenv gradio
```

### 2. 配置环境变量

将 `.env.example` 复制一份并重命名为 `.env`，填入你的真实信息：

```dotenv
OPENAI_API_KEY=your_api_key_here
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4o-mini
```

> 请勿将 `.env` 提交或上传到公开仓库。

### 3. 运行终端版

```powershell
python hello_agent.py
```

对话内支持指令：
- `/role`：切换人设（并清空旧对话）
- `/clear`：清空当前聊天记录（保留当前人设）
- `/exit`（或 `quit`）：退出程序

### 4. 运行网页版

```powershell
python web_app.py
```

启动后在浏览器打开终端打印的本地地址（通常是 `http://127.0.0.1:7860`）。
