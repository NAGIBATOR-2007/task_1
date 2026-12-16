#!/usr/bin/env bash
echo "--- Тест 1: Запуск без параметров ---"
printf "exit\n" | python3 -m src.main

echo "--- Тест 2: Запуск только с --vfs ---"
printf "exit\n" | python3 -m src.main --vfs ./vfs_data

echo "--- Тест 3: Запуск с --vfs и стартовым скриптом ---"
printf "exit\n" | python3 -m src.main --vfs ./vfs_data --script scripts/startup_demo.txt

echo "--- Тест 4: Запуск с несуществующим скриптом ---"
printf "exit\n" | python3 -m src.main --script scripts/missing.txt
