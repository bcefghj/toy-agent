#!/usr/bin/env python3
"""
交互式命令行界面
运行后持续接受输入，无需每次重新输入命令
"""

import subprocess
import sys
import os


def print_banner():
    print("\n" + "=" * 60)
    print("🔍  多平台智能搜索  |  小红书 + GitHub + 牛客 + AI 总结")
    print("=" * 60)


def print_help():
    print("""
💡 使用说明:
  <问题>          直接输入问题进行搜索
  fast <问题>     快速模式（不抓取页面详情）
  n<数字> <问题>  指定每个平台的结果数，如 n5 React面试题
  help            查看帮助
  quit / exit     退出
""")


def parse_input(user_input):
    parts = user_input.strip().split(maxsplit=1)
    if not parts:
        return None, None, None

    cmd = parts[0].lower()

    if cmd in ("help", "帮助"):
        return "help", None, None
    if cmd in ("quit", "exit", "q", "退出"):
        return "quit", None, None
    if cmd == "fast" and len(parts) > 1:
        return "search", parts[1], {"num_results": "3", "fast": True}
    if cmd.startswith("n") and cmd[1:].isdigit() and len(parts) > 1:
        return "search", parts[1], {"num_results": cmd[1:], "fast": False}

    return "search", user_input.strip(), {"num_results": "3", "fast": False}


def run_search(question, opts):
    cmd = [sys.executable, "search.py", question, "-n", opts["num_results"]]
    if opts["fast"]:
        cmd.append("--no-fetch")
    subprocess.run(cmd, cwd=os.path.dirname(os.path.abspath(__file__)))


def main():
    print_banner()
    print_help()

    while True:
        try:
            user_input = input("请输入你的问题 > ").strip()
            if not user_input:
                continue

            action, question, opts = parse_input(user_input)

            if action == "help":
                print_help()
            elif action == "quit":
                print("\n👋 再见！\n")
                break
            elif action == "search":
                run_search(question, opts)
            else:
                print("❓ 无效命令，输入 help 查看帮助")

        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 再见！\n")
            break
        except Exception as e:
            print(f"❌ 出错: {e}")


if __name__ == "__main__":
    main()
