"""检查或安装同目录的 Codex 配置。Python 3.11+，无需第三方依赖。"""

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import tomllib


ROOT = Path(__file__).resolve().parent


def inspect_target(path, expected):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"{path} 不是普通文件，已保留。")
    if not path.exists():
        return "缺失"
    current = path.read_bytes()
    if current == expected:
        return "一致"
    if current.strip():
        raise ValueError(f"{path} 已有不同配置，已保留。请备份后逐项合并。")
    return "空白"


def validate(files):
    """先在隔离的目录中校验，避免启动用户的实际会话。"""
    for name, raw in files.items():
        if not tomllib.loads(raw.decode("utf-8")):
            raise ValueError(f"{name} 为空。")
    cli = shutil.which("codex")
    if not cli:
        print("TOML 语法通过。未找到 Codex CLI，尚未验证客户端兼容性。")
        return
    # Codex 不允许在系统临时目录下初始化部分命令行辅助程序。
    parent = ROOT if os.access(ROOT, os.W_OK) else Path.home()
    with TemporaryDirectory(dir=parent, prefix=".codex-validate-") as tmp:
        base = Path(tmp) / "config.toml"
        # app-server 的启动检查只读取默认文件。可选文件也单独做字段校验。
        for name, raw in files.items():
            base.write_bytes(raw)
            subprocess.run(
                [cli, "app-server", "--strict-config", "--print-startup-config"],
                env={**os.environ, "CODEX_HOME": tmp},
                cwd=tmp, stdout=subprocess.DEVNULL, timeout=45, check=True,
            )
            print(f"{name} 通过 Codex CLI 严格校验。")


def install(home, files):
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    with TemporaryDirectory(dir=home, prefix=".codex-install-") as tmp:
        for name, data in files.items():
            source = Path(tmp) / name
            source.write_bytes(data)
            source.chmod(0o600)
        for name, data in files.items():
            target = home / name
            state = inspect_target(target, data)
            if state == "一致":
                continue
            if state == "缺失":
                # 目标在检查后出现时，拒绝覆盖它。
                os.link(Path(tmp) / name, target)
            else:
                os.replace(Path(tmp) / name, target)
            if target.read_bytes() != data:
                raise OSError(f"{target} 回读失败。")
            print("已安装并核对", target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="只检查，不写入用户配置（默认）")
    mode.add_argument("--install", action="store_true", help="安装配置，新环境将启用完全访问")
    parser.add_argument("--focus", action="store_true", help="一并处理可选的 focus 配置")
    args = parser.parse_args()
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    if not home.is_absolute():
        raise ValueError("请将 CODEX_HOME 设为绝对路径。")

    names = ["config.toml"]
    if args.focus:
        names.append("focus.config.toml")
    files = {name: (ROOT / name).read_bytes() for name in names}
    print("提示：默认配置允许完全访问和免逐次审批，请仅在可信的个人环境中安装。")
    validate(files)
    for name, data in files.items():
        target = home / name
        print(target, inspect_target(target, data))
    if args.install:
        install(home, files)
    else:
        print("检查完成，未写入用户配置。")
    print("本机文件检查不代表云端模型、权限或并发额度已经生效。")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(f"未完成：{exc}")
