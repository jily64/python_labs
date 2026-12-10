# ЛР09

# Содержание
1. [group.py](#grouppy)
    - [ensure_storage](#ensure_storage)
    - [load_students](#load_students)
    - [save_students](#save_students)
    - [add_student](#add_student)
    - [list_students](#list_students)
    - [find_students](#find_students)
    - [remove_student](#remove_student)
    - [update_student](#update_student)
    - [stats](#stats)
2. [cli_students.py](#cli_studentspy)
    - [Сценарий работы](#сценарий-работы)
3. [__init__.py](#__init__py)
4. [data/lab09/students.csv](#datalab09studentscsv)
5. [images/lab09](#imageslab09)
6. [P.S.](#ps)

# group.py
Код тут: [ТЫК](group.py)

CSV-файл тут работает как маленькая база данных. Классов нет, есть только
функции, и путь к файлу всегда идёт первым аргументом. Одна и та же схема у
всех изменяющих операций: загрузить весь файл в список словарей, поменять
список в памяти и перезаписать файл целиком. CSV не умеет менять одну строку
на месте, поэтому по-другому и не получится.

Запись студента и её проверка взяты из ЛР08. В CSV всё лежит строками, поэтому
при чтении каждая строка проходит через `student_from_dict`, и `gpa` из строки
становится `float`. На запись `add_student` и `update_student` проверяют запись
через `validate_student`, чтобы в файл не попал мусор.

```py
HEADER = STUDENT_FIELDS
```

## ensure_storage
Создаёт файл с заголовком, если его ещё нет. Заодно делает все недостающие
папки. Если файл уже есть, но он пустой, заголовок тоже дописывается, иначе
читать его будет нечем.

```py
def ensure_storage(path):
    path = Path(path)

    if path.exists():
        if not path.is_file():
            raise ValueError("Path must be a file")
        if path.stat().st_size == 0:
            save_students(path, [])
        return

    if not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)

    save_students(path, [])
```

### Пример запуска
```py
from src.lab09.group import ensure_storage

ensure_storage("data/lab09/students.csv")
# если файла не было, внутри теперь лежит одна строка fio,birthdate,group,gpa
```

## load_students
Читает весь файл через `csv.DictReader`. Заголовок должен быть ровно
`fio,birthdate,group,gpa`. Если заголовка нет, порядок другой или появилась
лишняя колонка, кидаю `ValueError`. Каждую строку отдаю в `student_from_dict`,
а номер строки добавляю в текст ошибки, чтобы было видно, где именно косяк.

```py
def load_students(path) -> list[dict]:
    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not path.is_file():
        raise ValueError("Path must be a file")

    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)

        if reader.fieldnames is None:
            raise ValueError("CSV must have a header")
        if tuple(reader.fieldnames) != HEADER:
            raise ValueError(f"CSV header must be {','.join(HEADER)}")

        students = []
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"CSV row {line_number} has extra columns")
            try:
                students.append(student_from_dict(row))
            except ValueError as e:
                raise ValueError(f"CSV row {line_number}: {e}") from None

    return students
```

### Пример запуска
```py
from src.lab09.group import load_students

students = load_students("data/lab09/students.csv")
print(students[0])
# {'fio': 'Иванов Иван', 'birthdate': '2007-10-10', 'group': 'БИВТ-26-6-1', 'gpa': 4.3}
```

## save_students
Перезаписывает файл целиком через `csv.DictWriter`. Заголовок пишется всегда,
даже если студентов ноль. Перед записью прогоняю каждую запись через
`validate_student`. `newline=""` обязателен, иначе на Windows между строками
появятся лишние пустые строки.

```py
def save_students(path, students) -> None:
    path = Path(path)

    if path.exists() and not path.is_file():
        raise ValueError("Path must be a file")

    if not path.parent.exists():
        path.parent.mkdir(parents=True, exist_ok=True)

    for student in students:
        validate_student(student)

    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=HEADER)
        writer.writeheader()
        writer.writerows(students)
```

### Пример запуска
```py
from src.lab09.group import save_students

save_students("data/lab09/students.csv", [])
# в файле остаётся только заголовок
```

## add_student
Добавляет одного студента. Сначала создаёт хранилище, если его нет, потом
валидирует запись. Ещё проверяю дубликаты: если студент с таким же ФИО уже
есть, кидаю `ValueError`. Это как раз дополнительное задание со звёздочкой.

```py
def add_student(path, student) -> None:
    ensure_storage(path)
    validate_student(student)

    students = load_students(path)

    for existing in students:
        if existing["fio"] == student["fio"]:
            raise ValueError(f"Student {student['fio']} already exists")

    students.append(dict(student))
    save_students(path, students)
```

### Пример запуска
```py
from src.lab08.models import make_student
from src.lab09.group import add_student

student = make_student("Фёдоров Фёдор", "2007-03-03", "БИВТ-26-6-2", 4.1)
add_student("data/lab09/students.csv", student)

add_student("data/lab09/students.csv", student)
# ValueError: Student Фёдоров Фёдор already exists
```

## list_students
Возвращает всех студентов. `sort_by` может быть `None`, `"fio"` или `"gpa"`.
Для `None` порядок остаётся как в файле, для остальных работает `sorted`.
Неизвестное значение это `ValueError`, чтобы опечатка не превращалась молча
в сортировку по умолчанию.

```py
def list_students(path, sort_by=None) -> list[dict]:
    students = load_students(path)

    if sort_by is None:
        return students
    if sort_by == "fio":
        return sorted(students, key=lambda rec: rec["fio"])
    if sort_by == "gpa":
        return sorted(students, key=lambda rec: rec["gpa"])

    raise ValueError(f"Unknown sort field: {sort_by}")
```

### Пример запуска
```py
from src.lab09.group import list_students

print([s["gpa"] for s in list_students("data/lab09/students.csv", "gpa")])
# [4.0, 4.1, 4.3, 4.5, 4.8]
```

## find_students
Ищет по куску ФИО без учёта регистра. Привожу обе строки к `lower` и проверяю
вхождение. Пустая подстрока честно вернёт всех.

```py
def find_students(path, substr: str) -> list[dict]:
    students = load_students(path)
    needle = substr.lower()

    return [rec for rec in students if needle in rec["fio"].lower()]
```

### Пример запуска
```py
from src.lab09.group import find_students

print([s["fio"] for s in find_students("data/lab09/students.csv", "иван")])
# ['Иванов Иван']
```

## remove_student
Удаляет всех студентов с указанным ФИО и возвращает количество удалённых.
Сравнение точное, регистр важен. Если никого не нашли, файл зря не
перезаписывается, возвращается `0`.

```py
def remove_student(path, fio: str) -> int:
    students = load_students(path)
    remaining = [rec for rec in students if rec["fio"] != fio]
    removed = len(students) - len(remaining)

    if removed:
        save_students(path, remaining)

    return removed
```

### Пример запуска
```py
from src.lab09.group import remove_student

print(remove_student("data/lab09/students.csv", "Кузнецов Кузьма"))  # 1
print(remove_student("data/lab09/students.csv", "Кузнецов Кузьма"))  # 0
```

## update_student
Обновляет поля первой записи с указанным ФИО. Неизвестный ключ это всегда
`KeyError`, даже если такого студента в файле нет. Для `gpa` разрешаю передать
строку и привожу её к `float`, как это делает `student_from_dict`. Итоговую
запись проверяю целиком. Возвращаю `True`, если запись нашлась, и `False`,
если нет.

```py
def update_student(path, fio: str, **fields) -> bool:
    unknown = set(fields) - set(HEADER)
    if unknown:
        raise KeyError(next(iter(unknown)))

    students = load_students(path)

    for index, rec in enumerate(students):
        if rec["fio"] != fio:
            continue

        updated = dict(rec)
        for key, value in fields.items():
            if key == "gpa" and not isinstance(value, bool):
                try:
                    value = float(value)
                except (TypeError, ValueError):
                    raise ValueError("incorrect gpa type") from None
            updated[key] = value

        validate_student(updated)
        students[index] = updated
        save_students(path, students)

        return True

    return False
```

### Пример запуска
```py
from src.lab09.group import update_student

print(update_student("data/lab09/students.csv", "Петров Пётр", gpa=4.0))  # True
print(update_student("data/lab09/students.csv", "Нет Такого", gpa=4.0))   # False
```

## stats
Дополнительное задание. Собирает статистику: количество студентов, min, max
и средний `gpa`, разбивку по группам и топ-5 по `gpa`. Для пустого файла
`min_gpa`, `max_gpa` и `avg_gpa` равны `None`, потому что среднее по нулю
записей считать бессмысленно.

```py
def stats(path) -> dict:
    students = load_students(path)

    if not students:
        return {
            "count": 0,
            "min_gpa": None,
            "max_gpa": None,
            "avg_gpa": None,
            "groups": {},
            "top_5_students": [],
        }

    gpas = [rec["gpa"] for rec in students]

    groups = {}
    for rec in students:
        group = rec["group"]
        groups[group] = groups.get(group, 0) + 1

    top = sorted(students, key=lambda rec: rec["gpa"], reverse=True)[:5]

    return {
        "count": len(students),
        "min_gpa": min(gpas),
        "max_gpa": max(gpas),
        "avg_gpa": sum(gpas) / len(gpas),
        "groups": groups,
        "top_5_students": [{"fio": rec["fio"], "gpa": rec["gpa"]} for rec in top],
    }
```

### Пример запуска
```py
from src.lab09.group import stats

print(stats("data/lab09/students.csv"))
# {'count': 5, 'min_gpa': 4.0, 'max_gpa': 4.8, 'avg_gpa': 4.34,
#  'groups': {'БИВТ-26-6-1': 3, 'БИВТ-26-6-2': 2},
#  'top_5_students': [{'fio': 'Сидорова Анна', 'gpa': 4.8}, ...]}
```


# cli_students.py
Код тут: [ТЫК](cli_students.py)

CLI на `argparse` с подкомандами `add`, `list`, `find`, `remove`, `update` и
`stats` из дополнительного задания. Путь к хранилищу задаётся через `--db`,
по умолчанию это `data/lab09/students.csv`. `--db` можно писать как до
подкоманды, так и после неё.

Запуск:

```text
python -m src.lab09.cli_students list --sort gpa
```

Внутри все команды просто собирают аргументы и зовут функции из `group.py`.
Список печатается через `format_student` из ЛР08, по одной записи на строку.
Ошибки валидации, отсутствие файла и неизвестные поля ловятся в `main`,
печатаются в `stderr` и дают код возврата `1`.

## Сценарий работы
Ниже шесть команд подряд на одном и том же файле. Начальное состояние
`data/lab09/students.csv` было таким:

```csv
fio,birthdate,group,gpa
Иванов Иван,2007-10-10,БИВТ-26-6-1,4.3
Петров Пётр,2006-05-20,БИВТ-26-6-2,3.8
Сидорова Анна,2007-01-15,БИВТ-26-6-1,4.8
Кузнецов Кузьма,2005-11-02,БИВТ-26-6-2,3.2
Смирнов Олег,2006-09-20,БИВТ-26-6-1,4.5
```

```text
$ python -m src.lab09.cli_students list --sort gpa
Кузнецов К. (БИВТ-26-6-2), 21 лет, GPA 3.20
Петров П. (БИВТ-26-6-2), 20 лет, GPA 3.80
Иванов И. (БИВТ-26-6-1), 19 лет, GPA 4.30
Смирнов О. (БИВТ-26-6-1), 20 лет, GPA 4.50
Сидорова А. (БИВТ-26-6-1), 19 лет, GPA 4.80
```

```text
$ python -m src.lab09.cli_students find --q иван
Иванов И. (БИВТ-26-6-1), 19 лет, GPA 4.30
```

```text
$ python -m src.lab09.cli_students update --fio "Петров Пётр" --gpa 4.0
Updated: Петров Пётр
```

```text
$ python -m src.lab09.cli_students add --fio "Фёдоров Фёдор" --birthdate 2007-03-03 --group БИВТ-26-6-2 --gpa 4.1
Added: Фёдоров Ф. (БИВТ-26-6-2), 19 лет, GPA 4.10
```

```text
$ python -m src.lab09.cli_students remove --fio "Кузнецов Кузьма"
Removed 1 students
```

```text
$ python -m src.lab09.cli_students stats
Students: 5
GPA: min 4.00, max 4.80, avg 4.34
Groups:
  БИВТ-26-6-1: 3
  БИВТ-26-6-2: 2
Top 5:
  1. Сидорова Анна (4.80)
  2. Смирнов Олег (4.50)
  3. Иванов Иван (4.30)
  4. Фёдоров Фёдор (4.10)
  5. Петров Пётр (4.00)
```

### Ошибка валидации
```text
$ python -m src.lab09.cli_students add --fio "Тестов Тест" --birthdate 2007-03-03 --group БИВТ-26-6-2 --gpa 7
Error: gpa must be between 0 and 5
```

Код возврата при этом равен `1`, сообщение уходит в `stderr`.

### Дубликат
```text
$ python -m src.lab09.cli_students add --fio "Фёдоров Фёдор" --birthdate 2007-03-03 --group БИВТ-26-6-2 --gpa 4.1
Error: Student Фёдоров Фёдор already exists
```


# __init__.py
Делает `lab09` пакетом и реэкспортирует функции из `group.py`. Благодаря этому
можно писать `from src.lab09 import load_students`, а не тянуть длинный путь
до конкретного модуля. Список `__all__` явно перечисляет, что торчит наружу.

```py
from src.lab09.group import (
    add_student,
    ensure_storage,
    find_students,
    list_students,
    load_students,
    remove_student,
    save_students,
    stats,
    update_student,
)

__all__ = [
    "add_student",
    "ensure_storage",
    "find_students",
    "list_students",
    "load_students",
    "remove_student",
    "save_students",
    "stats",
    "update_student",
]
```


# data/lab09/students.csv
Файл хранилища. После сценария выше он выглядит так:

```csv
fio,birthdate,group,gpa
Иванов Иван,2007-10-10,БИВТ-26-6-1,4.3
Петров Пётр,2006-05-20,БИВТ-26-6-2,4.0
Сидорова Анна,2007-01-15,БИВТ-26-6-1,4.8
Смирнов Олег,2006-09-20,БИВТ-26-6-1,4.5
Фёдоров Фёдор,2007-03-03,БИВТ-26-6-2,4.1
```


# images/lab09
Папка под скриншоты уже создана. Сюда лягут add, list, find, update, remove,
stats и ошибка с неверным `gpa`.


# P.S.
Скриншоты сниму сам. Классов в коде нет, только функции, у которых путь
к файлу всегда первый аргумент. Внутри `group.py` нет обхода валидации:
все записи проходят через проверки из ЛР08.
