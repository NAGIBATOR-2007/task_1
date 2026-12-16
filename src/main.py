import argparse
import os
import shlex
from pathlib import Path

PROMPT = "VFS> "
MAX_CD_ARGS = 1
MAX_EXIT_ARGS = 0


def parse_cli_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Эмулятор оболочки VFS")
    parser.add_argument(
        "--vfs",
        type=str,
        default=None,
        help="Путь к физическому расположению VFS",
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
    print(f"Путь к VFS: {vfs_path if vfs_path else 'не задан'}")
    print(f"Стартовый скрипт: {script_path if script_path else 'не задан'}")
    print("=============================")


def parse_input(raw_line: str) -> tuple[str, list[str]]:
    expanded_line = os.path.expandvars(raw_line)
    tokens = shlex.split(expanded_line)
    if not tokens:
        return "", []
    return tokens[0], tokens[1:]


def handle_ls(args: list[str]) -> None:
    print(f"Команда: ls, аргументы: {args}")


def handle_cd(args: list[str]) -> None:
    if len(args) > MAX_CD_ARGS:
        print("Ошибка: команда 'cd' принимает не более одного аргумента")
        return
    print(f"Команда: cd, аргументы: {args}")


def handle_exit(args: list[str]) -> bool:
    if len(args) > MAX_EXIT_ARGS:
        print("Ошибка: команда 'exit' не принимает аргументов")
        return True
    print("Завершение работы эмулятора.")
    return False


def dispatch_command(command: str, args: list[str]) -> bool:
    if command == "ls":
        handle_ls(args)
        return True
    if command == "cd":
        handle_cd(args)
        return True
    if command == "exit":
        return handle_exit(args)
    print(f"Ошибка: неизвестная команда '{command}'")
    return True


def execute_line(raw_line: str) -> bool:
    try:
        command, args = parse_input(raw_line)
        if command:
            return dispatch_command(command, args)
    except ValueError as error:
        print(f"Ошибка синтаксиса: {error}")
    return True


def run_startup_script(script_path: str) -> bool:
    path = Path(script_path)
    if not path.is_file():
        print(f"Ошибка: стартовый скрипт '{script_path}' не найден")
        return True
    lines = path.read_text(encoding="utf-8").splitlines()
    for raw_line in lines:
        stripped = raw_line.strip()
        if not stripped:
            continue
        print(f"{PROMPT}{stripped}")
        if not execute_line(stripped):
            return False
    return True


def run_repl() -> None:
    cli_args = parse_cli_args()
    print_debug_config(cli_args.vfs, cli_args.script)
    is_running = True
    if cli_args.script:
        is_running = run_startup_script(cli_args.script)
    while is_running:
        try:
            raw_line = input(PROMPT)
            is_running = execute_line(raw_line)
        except (EOFError, KeyboardInterrupt):
            print("\nЗавершение работы эмулятора.")
            break


if __name__ == "__main__":
    run_repl()
