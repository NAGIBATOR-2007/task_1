import argparse
import getpass
import os
import shlex
import time
from datetime import datetime
from pathlib import Path
from src.vfs import VfsError, VfsNode, VirtualFileSystem

PROMPT = "VFS> "
MAX_CD_ARGS = 1
MAX_EXIT_ARGS = 0
MAX_NO_ARGS = 0
START_TIME = time.monotonic()


def parse_cli_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Эмулятор оболочки VFS")
    parser.add_argument(
        "--vfs",
        type=str,
        default=None,
        help="Путь к XML-файлу виртуальной файловой системы",
    )
    parser.add_argument(
        "--script",
        type=str,
        default=None,
        help="Путь к стартовому скрипту команд эмулятора",
    )
    return parser.parse_args()


def print_debug_config(vfs_path: str | None, script_path: str | None) -> None:
    print("=== Параметры запуска VFS ===")
    print(f"Путь к VFS: {vfs_path if vfs_path else 'не задан (пустая VFS)'}")
    print(f"Стартовый скрипт: {script_path if script_path else 'не задан'}")
    print("=============================")


def init_vfs(vfs_path: str | None) -> VirtualFileSystem | None:
    if not vfs_path:
        return VirtualFileSystem(VfsNode(name="/", is_dir=True))
    try:
        return VirtualFileSystem.from_xml_file(vfs_path)
    except VfsError as error:
        print(f"Ошибка загрузки VFS: {error}")
        return None


def parse_input(raw_line: str) -> tuple[str, list[str]]:
    expanded_line = os.path.expandvars(raw_line)
    tokens = shlex.split(expanded_line)
    if not tokens:
        return "", []
    return tokens[0], tokens[1:]


def handle_ls(args: list[str], vfs: VirtualFileSystem) -> None:
    show_long = "-l" in args or "-la" in args
    paths = [arg for arg in args if not arg.startswith("-")]
    target = paths[0] if paths else None
    try:
        items = vfs.list_dir(target)
        if show_long:
            for item in items:
                print(f"  {item}")
        else:
            print("  ".join(items))
    except VfsError as error:
        print(f"Ошибка ls: {error}")


def handle_cd(args: list[str], vfs: VirtualFileSystem) -> None:
    if len(args) > MAX_CD_ARGS:
        print("Ошибка: команда 'cd' принимает не более одного аргумента")
        return
    target = args[0] if args else "/"
    try:
        vfs.change_dir(target)
    except VfsError as error:
        print(f"Ошибка cd: {error}")


def handle_whoami(args: list[str]) -> None:
    if len(args) > MAX_NO_ARGS:
        print("Ошибка: команда 'whoami' не принимает аргументов")
        return
    print(getpass.getuser())


def handle_uptime(args: list[str]) -> None:
    if len(args) > MAX_NO_ARGS:
        print("Ошибка: команда 'uptime' не принимает аргументов")
        return
    elapsed = int(time.monotonic() - START_TIME)
    minutes, seconds = divmod(elapsed, 60)
    hours, minutes = divmod(minutes, 60)
    now_str = datetime.now().strftime("%H:%M:%S")
    print(f" {now_str} up {hours:02d}:{minutes:02d}:{seconds:02d}, 1 user")


def format_uniq_groups(
    lines: list[str], count_mode: bool, dup_only: bool, unique_only: bool
) -> list[str]:
    groups: list[tuple[str, int]] = []
    for line in lines:
        if groups and groups[-1][0] == line:
            groups[-1] = (line, groups[-1][1] + 1)
        else:
            groups.append((line, 1))
    output: list[str] = []
    for line, count in groups:
        if dup_only and count < 2:
            continue
        if unique_only and count > 1:
            continue
        prefix = f"{count:4d} " if count_mode else ""
        output.append(f"{prefix}{line}")
    return output


def handle_uniq(args: list[str], vfs: VirtualFileSystem) -> None:
    flags = [arg for arg in args if arg.startswith("-")]
    paths = [arg for arg in args if not arg.startswith("-")]
    valid_flags = {"-c", "-d", "-u"}
    if any(flag not in valid_flags for flag in flags) or len(paths) != 1:
        print("Ошибка: использование uniq [-c|-d|-u] <файл>")
        return
    try:
        raw_text = vfs.read_file(paths[0])
        lines = raw_text.splitlines()
        result = format_uniq_groups(
            lines, "-c" in flags, "-d" in flags, "-u" in flags
        )
        for line in result:
            print(line)
    except VfsError as error:
        print(f"Ошибка uniq: {error}")


def handle_mkdir(args: list[str], vfs: VirtualFileSystem) -> None:
    flags = [arg for arg in args if arg.startswith("-")]
    paths = [arg for arg in args if not arg.startswith("-")]
    if any(flag != "-p" for flag in flags) or not paths:
        print("Ошибка: использование mkdir [-p] <директория...>")
        return
    parents = "-p" in flags
    for target in paths:
        try:
            vfs.make_dir(target, parents=parents)
        except VfsError as error:
            print(f"Ошибка mkdir: {error}")


def handle_touch(args: list[str], vfs: VirtualFileSystem) -> None:
    if not args or any(arg.startswith("-") for arg in args):
        print("Ошибка: использование touch <файл...>")
        return
    for target in args:
        try:
            vfs.touch_file(target)
        except VfsError as error:
            print(f"Ошибка touch: {error}")


def handle_exit(args: list[str]) -> bool:
    if len(args) > MAX_EXIT_ARGS:
        print("Ошибка: команда 'exit' не принимает аргументов")
        return True
    print("Завершение работы эмулятора.")
    return False


def dispatch_command(
    command: str, args: list[str], vfs: VirtualFileSystem
) -> bool:
    if command == "ls":
        handle_ls(args, vfs)
        return True
    if command == "cd":
        handle_cd(args, vfs)
        return True
    if command == "whoami":
        handle_whoami(args)
        return True
    if command == "uptime":
        handle_uptime(args)
        return True
    if command == "uniq":
        handle_uniq(args, vfs)
        return True
    if command == "mkdir":
        handle_mkdir(args, vfs)
        return True
    if command == "touch":
        handle_touch(args, vfs)
        return True
    if command == "exit":
        return handle_exit(args)
    print(f"Ошибка: неизвестная команда '{command}'")
    return True


def execute_line(raw_line: str, vfs: VirtualFileSystem) -> bool:
    try:
        command, args = parse_input(raw_line)
        if command:
            return dispatch_command(command, args, vfs)
    except ValueError as error:
        print(f"Ошибка синтаксиса: {error}")
    return True


def run_startup_script(script_path: str, vfs: VirtualFileSystem) -> bool:
    path = Path(script_path)
    if not path.is_file():
        print(f"Ошибка: стартовый скрипт '{script_path}' не найден")
        return True
    lines = path.read_text(encoding="utf-8").splitlines()
    for raw_line in lines:
        stripped = raw_line.strip()
        if not stripped:
            continue
        print(f"{vfs.get_pwd()} {PROMPT}{stripped}")
        if not execute_line(stripped, vfs):
            return False
    return True


def run_repl() -> None:
    cli_args = parse_cli_args()
    print_debug_config(cli_args.vfs, cli_args.script)
    vfs = init_vfs(cli_args.vfs)
    if vfs is None:
        return
    is_running = True
    if cli_args.script:
        is_running = run_startup_script(cli_args.script, vfs)
    while is_running:
        try:
            raw_line = input(f"{vfs.get_pwd()} {PROMPT}")
            is_running = execute_line(raw_line, vfs)
        except (EOFError, KeyboardInterrupt):
            print("\nЗавершение работы эмулятора.")
            break


if __name__ == "__main__":
    run_repl()
