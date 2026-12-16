@echo off
chcp 65001 > nul
echo --- Тест 1: Запуск без параметров ---
echo exit | python -m src.main

echo --- Тест 2: Запуск только с --vfs ---
echo exit | python -m src.main --vfs .\vfs_data

echo --- Тест 3: Запуск с --vfs и стартовым скриптом ---
echo exit | python -m src.main --vfs .\vfs_data --script scripts\startup_demo.txt

echo --- Тест 4: Запуск с несуществующим скриптом ---
echo exit | python -m src.main --script scripts\missing.txt
