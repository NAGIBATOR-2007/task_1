import os
import shlex

PROMPT = "VFS> "
MAX_CD_ARGS = 1
MAX_EXIT_ARGS = 0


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


def run_repl() -> None:
    is_running = True
    while is_running:
        try:
            raw_line = input(PROMPT)
            command, args = parse_input(raw_line)
            if command:
                is_running = dispatch_command(command, args)
        except ValueError as error:
            print(f"Ошибка синтаксиса: {error}")
        except (EOFError, KeyboardInterrupt):
            print("\nЗавершение работы эмулятора.")
            break


if __name__ == "__main__":
    run_repl()
