# Лабораторная работа № 4 — Поиск пути в лабиринте
Сайдов Д.Е., ИУК6-31, вариант 15. DLRU; 25 × 20; seed 121389; 0,05.

## 1. Подготовка (Windows, командная строка CMD)
Распакуйте ZIP. Откройте папку r4-maze в Проводнике, в адресной строке введите cmd и нажмите Enter.
Выполните:
    chcp 65001
    python --version
    python -m pip install -r requirements.txt
При наличии только Windows Python Launcher вместо python используйте py -3 во всех командах.
Для базового поиска библиотеки не нужны; Pillow — изображения, matplotlib — графики.

## 2. Один публичный тест
    python solution.py tests\public\01.in answer.txt
    type answer.txt
    type tests\public\01.out
    fc answer.txt tests\public\01.out
DFS/BFS указывают длину пути в ходах, число просмотренных клеток и строку направлений.
fc сравнивает файлы посимвольно/построчно; verify.py сравнивает токены как по методичке.
При недостижимом выходе формат DFS NO <число>, BFS NO <число>.
Ошибка входа: ERROR <номер строки> <код>.

## 3. Все тесты
    python verify.py tests
    python self_test.py
Ожидаемый результат: 20 публичных + 3 больших эталонных, 9 robustness без падения,
итого 32/32; дополнительные проверки ALL LOCAL TESTS PASSED.
Чтобы проверить ошибку отдельно:
    python solution.py tests\public\13.in answer.txt
    type answer.txt

Официальный check.py находится В КОРНЕ исходного репозитория, которого не было в архиве.
Скопируйте solution.py и solution.json в оригинальную папку r4-maze; сохраните официальные тесты.
Из корня репозитория (не из r4-maze) выполните:
    python check.py r4-maze
    python check.py r4-maze --public --tests r4-maze/tests/large-public
Если официальный скрипт требует команду python3, измените run в solution.json на доступную команду
Python. В поставленной версии run = "python solution.py".

## 4. Демонстрационный вход (не официальный персональный)
    python solution.py personal_demo.in answer.txt --draw maze.png
    type answer.txt
    start "" maze.png
    python solution.py personal_demo.in answer.txt --weighted weighted.txt --costs results\costs.txt
    type weighted.txt
После получения официального personal.in положите его в r4-maze:
    python solution.py personal.in personal.out --draw personal.png
    python experiments.py --personal personal.in
    type personal.out
ОБЯЗАТЕЛЬНО пересчитайте индивидуальный раздел отчёта. personal_demo.in сгенерирован самостоятельно:
25 строк × 20 столбцов, случайный DFS, seed 121389; 0,05 интерпретировано как вероятность открытия
дополнительной подходящей стены. Это допущение, не официальный генератор.

## 5. Чистые замеры
    python bench.py
    python bench.py --control
    start "" results\benchmark\benchmark.png
    start "" results\control\benchmark.png
bench.py импортирует dfs и bfs из solution.py. Каждый лабиринт читается отдельно ДО измерений.
1 прогрев; 7 повторов, таймер только вокруг функции алгоритма (включая его инициализацию и
восстановление пути). Запуск Python, чтение, печать, генерация, освобождение результата и
построение графиков вне измерения. Код алгоритмов не дублируется.
benchmark.csv содержит медиану, минимум, максимум, нормировку, просмотренные клетки.
benchmark.json содержит 7 исходных замеров для каждого алгоритма.
--control: отдельный полный обход области с изолированным выходом.
--no-plot: без графика (если matplotlib не установлен).
Для сохранения замеров на собственном ПК отдельно:
    python bench.py --output results\windows_benchmark
    python bench.py --control --output results\windows_control
В отчёте настоящие замеры в Linux-среде; замените числа/графики при замере на своём ПК.

## 6. Дополнительные эксперименты
    python experiments.py
    python solution.py stress_Saidov_V15.in stress.out
    type stress.out
experiments.py — генерация демонстрационного входа, Дейкстра/A*, глубина стека/очереди,
предел рекурсии. Не проводит измерения времени. stress_Saidov_V15.in — коридор 1500 клеток;
выявляет ограничение рекурсивного DFS с обычным лимитом 1000. Чужая программа не проверялась.

## 7. Файлы
solution.py — решение; solution.json — конфигурация; bench.py — чистые замеры;
experiments.py — прочие эксперименты; verify.py, self_test.py — проверка;
bench/, tests/, io-format.md, task.md, lab.json — официальные материалы;
results/ — реальные логи, изображения, CSV/JSON. ODT и PDF — отчёт по образцу лабораторной 2.
