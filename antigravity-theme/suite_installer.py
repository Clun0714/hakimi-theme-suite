"""All-in-one installer / uninstaller for Antigravity Multi-Theme Suite (Star-Orbit + Golden Hour).

Invoked by 一键全部安装.bat and 一键全部卸载.bat so cmd.exe never trips on UTF-8/LF parsing.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run_py(script: Path, args: list[str]) -> int:
    cmd = [sys.executable, "-u", str(script), *args]
    return subprocess.call(cmd)


def kill_proc(image_name: str) -> None:
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/F", "/IM", image_name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )


def sync_hakimi_meme() -> None:
    src = ROOT / "hakimi-meme"
    if not (src / "plugin.json").is_file():
        return
    dst = Path.home() / ".gemini" / "config" / "plugins" / "hakimi-meme"
    dst.mkdir(parents=True, exist_ok=True)
    skip_dirs = {"data", "__pycache__", ".git"}
    skip_files = {"install.bat", "Thumbs.db", ".DS_Store"}
    copied = 0
    for p in src.rglob("*"):
        rel = p.relative_to(src)
        if any(part in skip_dirs for part in rel.parts):
            continue
        if p.is_file():
            if p.name in skip_files:
                continue
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
            copied += 1
    print(f"已同步表情包插件（{copied} 个文件）到：{dst}")


def do_install(explicit_path: str | None) -> int:
    print("============================================================")
    print("  ✦ Antigravity 哈基米星轨美化套装 — 一键全部安装 / 更新修复")
    print("============================================================")
    print("[1/3] 正在关闭 Antigravity 以释放 app.asar 文件锁...")
    kill_proc("Antigravity.exe")
    time.sleep(1.5)

    extra = [explicit_path] if explicit_path else []

    print("\n[2/3] 正在安装星轨动态皮肤与对话文件右键增强...")
    rc = run_py(ROOT / "hakimi_theme_patch.py", ["install", *extra])
    if rc != 0:
        print("\n[提示] 若未能自动找到 Antigravity 安装目录：")
        print("       直接把 Antigravity.exe 或 resources\\app.asar 拖到 一键全部安装.bat 上松手即可！")
        return rc

    print("\n[3/3] 正在同步表情包插件并安装 136x136 缩小补丁...")
    sync_hakimi_meme()
    css_py = ROOT / "hakimi-meme" / "scripts" / "desktop_css.py"
    if css_py.is_file():
        rc2 = run_py(css_py, ["install", *extra])
        if rc2 != 0:
            print("[警告] 表情包缩小补丁安装未完成，可稍后单独重试。")

    print("\n✨ 全部安装完成！现在重新打开 Antigravity 即可享受完整星轨套装！")
    return 0


def do_uninstall(explicit_path: str | None) -> int:
    print("============================================================")
    print("  ✧ Antigravity 哈基米星轨美化套装 — 一键全部无损卸载")
    print("============================================================")
    print("[1/2] 正在关闭 Antigravity...")
    kill_proc("Antigravity.exe")
    time.sleep(1.5)

    extra = [explicit_path] if explicit_path else []
    print("\n[2/2] 正在 100% 无损还原皮肤补丁与表情包样式补丁...")
    run_py(ROOT / "hakimi_theme_patch.py", ["uninstall", *extra])
    css_py = ROOT / "hakimi-meme" / "scripts" / "desktop_css.py"
    if css_py.is_file():
        run_py(css_py, ["uninstall", *extra])

    print("\n✨ 已全部无损卸载并还原为原版 Antigravity！")
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        print("Usage: python suite_installer.py [install|uninstall] [optional_antigravity_path]")
        return 0
    action = sys.argv[1].lower() if len(sys.argv) > 1 else "install"
    explicit = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2].strip() else None
    if action not in ("install", "uninstall"):
        explicit = sys.argv[1]
        action = "install"
    return do_install(explicit) if action == "install" else do_uninstall(explicit)


if __name__ == "__main__":
    sys.exit(main())
