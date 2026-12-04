# ЛР08

# models.py

Запись Student это обычный словарь с четырьмя ключами. Их набор лежит в константе
STUDENT_FIELDS, и на неё опираются все функции. Классов тут нет, только словари
и функции.

Правила полей такие. fio и group это непустые строки. birthdate это строка формата
YYYY-MM-DD, дата должна существовать и не быть в будущем. gpa это число от 0 до 5,
int разрешён и приводится к float, а bool числом не считается. Любая ошибка
кидается как ValueError, чтобы было видно, какое поле и почему не подошло.

```py
STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")
```

## make_student

Собирает запись и проверяет каждое поле. Дату разбирает date.fromisoformat,
поэтому 2003-02-30 не проходит: по формату похоже на дату, а такой даты нет.
gpa сразу приводится к float.

```py
def make_student(fio, birthdate, group, gpa) -> dict:
    if not isinstance(fio, str):
        raise ValueError("incorrect fio type")
    if not fio.strip():
        raise ValueError("incorrect fio data")

    if not isinstance(group, str):
        raise ValueError("incorrect group type")
    if not group.strip():
        raise ValueError("incorrect group data")

    if not isinstance(birthdate, str):
        raise ValueError("incorrect birthdate type")
    try:
        parsed_date = date.fromisoformat(birthdate)
    except ValueError:
        raise ValueError("incorrect birthdate data type")
    if parsed_date > date.today():
        raise ValueError("birthdate cant be in future")

    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("incorrect gpa type")
    gpa = float(gpa)
    if not (0 <= gpa <= 5):
        raise ValueError("gpa must be between 0 and 5")

    return {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa}
```

### Пример запуска

```py
from src.lab08.models import make_student

student = make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 4)
print(student)
# {'fio': 'Иванов Иван Иванович', 'birthdate': '2007-05-14', 'group': 'БИВТ-26-6-1', 'gpa': 4.0}

make_student("Иванов Иван Иванович", "2003-02-30", "БИВТ-26-6-1", 4.3)
# ValueError: incorrect birthdate data type

make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 7)
# ValueError: gpa must be between 0 and 5
```

## validate_student

Проверяет готовый словарь. Сначала смотрю набор ключей: ровно STUDENT_FIELDS,
ничего лишнего и ничего пропущенного. Потом каждое значение по тем же правилам,
что и в make_student. Проверку ключей делаю первой, иначе обращение к
rec["fio"] по сломанному словарю падает с KeyError вместо нормальной ошибки.

```py
def validate_student(rec) -> None:
    if not isinstance(rec, dict):
        raise ValueError("rec must be dict")
    if set(STUDENT_FIELDS) != set(rec):
        raise ValueError("unmatching fields")

    if not isinstance(rec["fio"], str):
        raise ValueError("incorrect fio type")
    if not rec["fio"].strip():
        raise ValueError("incorrect fio data")

    if not isinstance(rec["group"], str):
        raise ValueError("incorrect group type")
    if not rec["group"].strip():
        raise ValueError("incorrect group data")

    try:
        parsed_date = date.fromisoformat(rec["birthdate"])
    except ValueError:
        raise ValueError("incorrect birthdate data type")
    if parsed_date > date.today():
        raise ValueError("birthdate cant be in future")

    if isinstance(rec["gpa"], bool) or not isinstance(rec["gpa"], (int, float)):
        raise ValueError("incorrect gpa type")
    if not (0 <= rec["gpa"] <= 5):
        raise ValueError("gpa must be between 0 and 5")
```

## student_age

Считает полных лет на дату today, по умолчанию сегодня. Вычитание годов само по
себе не работает, потому что день рождения мог ещё не настать. Поэтому вычитаю
ещё единицу, если пара (месяц, день) today меньше, чем у рождения.

```py
def student_age(rec, today=None) -> int:
    validate_student(rec)
    if today is None:
        today = date.today()

    birthdate = date.fromisoformat(rec["birthdate"])

    return today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))
```

### Пример запуска

```py
from datetime import date

print(student_age(student, date(2026, 5, 13)))  # 18
print(student_age(student, date(2026, 5, 14)))  # 19
```

## format_student

Делает красивый вывод: фамилия целиком, потом инициалы через точку, группа
заглавными буквами, возраст и gpa с двумя знаками. fio_string_unwrapper это
хелпер ещё из второй лабы, он режет фио на слова и поднимает первую букву.

```py
def format_student(rec) -> str:
    validate_student(rec)

    unwrapped_fio = fio_string_unwrapper(rec["fio"])
    if len(unwrapped_fio) == 1:
        final_fio = unwrapped_fio[0]
    else:
        final_fio = (
            unwrapped_fio[0]
            + " "
            + ".".join([unwrapped_fio[i][0] for i in range(1, len(unwrapped_fio))])
            + "."
        )

    group = rec["group"].strip().upper()
    age = student_age(rec)
    gpa = rec["gpa"]

    return f"{final_fio} ({group}), {age} лет, GPA {gpa:.2f}"
```

### Пример запуска

```py
print(format_student(student))  # Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.00
```

## student_to_dict

Возвращает копию записи, а не ту же самую ссылку. Перед копированием
провалидирую, чтобы в сериализацию не ушла битая запись.

```py
def student_to_dict(rec) -> dict:
    if not isinstance(rec, dict):
        raise ValueError("rec must be dict")

    validate_student(rec)
    return dict(rec)
```

### Пример запуска

```py
copy = student_to_dict(student)
print(copy is student)   # False
copy["gpa"] = 5.0
print(student["gpa"])    # 4.0, исходная не тронута
```

## student_from_dict

Десериализация. Берёт из словаря ровно нужные ключи, приводит gpa к float и
провалидирует. Приведение делаю до валидации, чтобы строка "4.3" тоже
прошла: из CSV и из JSON число может прийти строкой. Лишние ключи просто
выбрасываются.

```py
def student_from_dict(d) -> dict:
    if not isinstance(d, dict):
        raise ValueError("d must be dict")

    rec = {}
    for i in STUDENT_FIELDS:
        if d.get(i, None) is None:
            raise ValueError(f"Cant find field {i} in data")
        rec[i] = d[i]

    if isinstance(rec["gpa"], bool):
        raise ValueError("incorrect gpa type")
    try:
        rec["gpa"] = float(rec["gpa"])
    except (TypeError, ValueError):
        raise ValueError("incorrect gpa type")

    validate_student(rec)

    return rec
```

### Пример запуска

```py
d = {"fio": "Иванов Иван Иванович", "birthdate": "2007-05-14", "group": "БИВТ-26-6-1", "gpa": "4.3"}
print(student_from_dict(d)["gpa"])  # 4.3, уже float

student_from_dict({"fio": "Иванов Иван Иванович", "birthdate": "2007-05-14", "gpa": 4.3})
# ValueError: Cant find field group in data
```


# serialize.py

## students_to_json

Сохраняет список записей в JSON: массив объектов, ensure_ascii=False, indent=2.
Каждую запись прогоняю через student_to_dict, поэтому битая запись не запишется,
а упадёт с ValueError. Проверяю только на директорию, новый файл создаётся без
проблем.

```py
def students_to_json(students, path):
    path = Path(path)
    if path.is_dir():
        raise ValueError("Must be a file, not dir")

    data = [student_to_dict(s) for s in students]

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
```

## students_from_json

Читает JSON-массив и каждую запись прогоняет через student_from_dict. Корень
должен быть массивом, иначе ValueError.

Политика обработки битых записей у меня skip. Битые записи пропускаются, в
конце печатается, сколько пропущено и по какой причине каждая. Возвращается
список из хороших записей. Ловлю только ValueError, TypeError и KeyError, то
есть ошибки валидации. Другие исключения не глотаются, чтобы реальный баг не
выглядел как битая запись.

```py
def students_from_json(path) -> list[dict]:
    path = Path(path)
    if path.is_dir():
        raise ValueError("Must be a file, not dir")

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except JSONDecodeError:
        raise ValueError("Incorrect JSON syntax") from None
    except FileNotFoundError:
        raise FileNotFoundError("No file found")

    if not isinstance(data, list):
        raise ValueError("JSON must be an array")

    skipped = 0
    errors = []
    students = []
    for index, i in enumerate(data):
        try:
            students.append(student_from_dict(i))
        except (ValueError, TypeError, KeyError) as e:
            skipped += 1
            errors.append(f"record {index + 1}: {e}")

    if skipped:
        print(f"Skipped {skipped} records")
        for error in errors:
            print(error)

    return students
```


# Данные

Лежат в data/lab08 в корне репозитория. Там students_input.json с правильными
записями, students_output.json с результатом сериализации и students_bad.json
с битыми записями для демонстрации skip политики.

## students_input.json

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-05-14",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Петров Пётр Петрович",
    "birthdate": "2006-11-02",
    "group": "БИВТ-26-6-2",
    "gpa": 4
  }
]
```

## students_output.json

Результат чтения input через students_from_json и записи через students_to_json.
gpa во второй записи стал 4.0, потому что student_from_dict приводит его к float.

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-05-14",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Петров Пётр Петрович",
    "birthdate": "2006-11-02",
    "group": "БИВТ-26-6-2",
    "gpa": 4.0
  }
]
```

## students_bad.json

Там четыре записи: одна нормальная и три битых. Несуществующая дата
2003-02-30, gpa больше 5 и запись без поля group.

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-05-14",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Сидоров Сидор Сидорович",
    "birthdate": "2003-02-30",
    "group": "БИВТ-26-6-1",
    "gpa": 4.0
  },
  {
    "fio": "Кузнецов Кузьма Кузьмич",
    "birthdate": "2006-09-20",
    "group": "БИВТ-26-6-2",
    "gpa": 7
  },
  {
    "fio": "Смирнова Анна Сергеевна",
    "birthdate": "2007-01-15",
    "gpa": 4.5
  }
]
```

### Пример запуска на bad файле

```text
>>> students_from_json("data/lab08/students_bad.json")
Skipped 3 records
record 2: incorrect birthdate data type
record 3: gpa must be between 0 and 5
record 4: Cant find field group in data
[{'fio': 'Иванов Иван Иванович', 'birthdate': '2007-05-14', 'group': 'БИВТ-26-6-1', 'gpa': 4.3}]
```

```text
>>> students_from_json("data/lab08/students_input.json")
[{'fio': 'Иванов Иван Иванович', 'birthdate': '2007-05-14', 'group': 'БИВТ-26-6-1', 'gpa': 4.3},
 {'fio': 'Петров Пётр Петрович', 'birthdate': '2006-11-02', 'group': 'БИВТ-26-6-2', 'gpa': 4.0}]
```


# P.S.

Да да нет нет да будет свет да будет свет