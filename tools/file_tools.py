import os

WORKSPACE = "workspace"  # 把所有文件操作锁在这个安全练习文件夹里


def list_files():
    """列出 workspace 里的所有文件名"""
    return os.listdir(WORKSPACE)


def read_file(filename):
    """读取 workspace 里指定文件的内容"""
    path = os.path.join(WORKSPACE, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write_file(filename, content):
    """把文字写入 workspace 里的指定文件"""
    path = os.path.join(WORKSPACE, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    return f"已成功写入 {filename}（共 {len(content)} 字）"


def search_text(keyword):
    """第 4 个新工具：在 workspace 所有 txt/md 文件里搜包含关键词的行"""
    hits = []
    for fname in list_files():
        if fname.endswith((".txt", ".md")):
            content = read_file(fname)
            for line in content.splitlines():
                if keyword in line:
                    hits.append(f"{fname}: {line}")
    return "\n".join(hits) if hits else f"未找到包含「{keyword}」的内容"


if __name__ == "__main__":
    print("文件列表:", list_files())
    print("读取内容:", read_file("todo.txt"))
    print("写入测试:", write_file("hello.txt", "第 2 周开工！"))
