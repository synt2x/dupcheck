# dupcheck

[![CI](https://github.com/synt2x/dupcheck/actions/workflows/ci.yml/badge.svg)](https://github.com/synt2x/dupcheck/actions/workflows/ci.yml)

[English](README.md) · **Русский**

🔎 Маленькая CLI-утилита, которая проверяет, есть ли в файле точная строка. Никаких шаблонов grep, регулярных выражений и сети — только `yes` или `no` и понятный код возврата.

## 🚀 Установка

Нужен Python 3.10+, зависимостей нет.

```bash
pipx install git+https://github.com/synt2x/dupcheck.git
dupcheck --help
```

Или запускайте один скрипт напрямую:

```bash
chmod +x dupcheck.py
./dupcheck.py --help
```

## 🧪 Примеры

```bash
# Есть ли "node_modules" в .gitignore?
dupcheck .gitignore node_modules

# Проверка списка имён без учёта регистра
dupcheck names.txt bob --ignore-case

# Игнорировать пробелы вокруг строки
dupcheck hosts.txt "  127.0.0.1  " --trim

# Прочитать искомую строку из stdin
printf 'src/main.py\n' | dupcheck tracked-files.txt

# Прочитать сам файл из stdin
cat tracked-files.txt | dupcheck - src/main.py
```

Вывод — одно слово: `yes`, если строка есть, и `no`, если её нет.

### Коды возврата

| Код | Значение |
| --- | --- |
| `0` | строка найдена |
| `1` | строка не найдена |
| `2` | ошибка аргументов, файл отсутствует или не читается |
| `3` | файл (или stdin) не является корректным UTF-8 |

Ошибки печатаются в stderr. Для отсутствующего файла утилита не печатает `no`, а завершается с кодом `2`.

## ⚙️ Поведение

- Файл читается как UTF-8 и сравнивается построчно.
- UTF-8 BOM в начале файла игнорируется.
- Поддерживаются окончания строк CRLF и LF.
- `--trim` обрезает пробелы с обеих сторон у каждой строки файла и у `LINE`.
- `--ignore-case` сравнивает без учёта регистра.
- `FILE` может быть `-`, тогда файл читается из stdin. Если `LINE` не задан, он читается из stdin. Оба источника одновременно из stdin получить нельзя.

## 🧰 Разработка

```bash
python -m pytest -q
make test
```

Тесты покрывают основной сценарий, пустой файл, одну строку, дубликаты, CRLF, BOM, обрезку пробелов и все коды возврата.

## 📄 Лицензия

MIT
