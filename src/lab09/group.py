import csv
from pathlib import Path

from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student


HEADER = STUDENT_FIELDS


def ensure_storage(path):
    """
    Готовит CSV-хранилище к работе.

    Если файла ещё нет, создаёт все нужные папки и пишет одну строку-заголовок.
    Если файл есть, но он пустой, тоже дописывает заголовок, иначе читать его
    будет нечем. Путь, который указывает на папку, не подходит, кидаю ValueError.
    """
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


def load_students(path) -> list[dict]:
    """
    Читает весь CSV-файл и возвращает список словарей студента.

    Заголовок обязан быть ровно fio,birthdate,group,gpa. Если его нет, если
    порядок другой или есть лишняя колонка, кидаю ValueError. Каждую строку
    прогоняю через student_from_dict из ЛР08, поэтому gpa из строки станет
    float, а битая запись сразу упадёт с понятной ошибкой.
    """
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


def save_students(path, students) -> None:
    """
    Полностью перезаписывает CSV-файл переданным списком студентов.

    Перед записью каждую запись проверяю через validate_student, чтобы в файл
    не попал мусор. Заголовок пишу всегда, даже если список пустой. newline=""
    тут обязателен, иначе на Windows между строками появятся лишние пустые.
    """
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


def add_student(path, student) -> None:
    """
    Добавляет одного студента в конец файла.

    Сначала убеждаюсь, что хранилище вообще существует, потом валидирую запись
    и проверяю, нет ли уже студента с таким же ФИО. Дубликаты запрещены, поэтому
    повторная попытка добавить того же человека кидает ValueError. Схема
    стандартная: загрузил, дописал, сохранил.
    """
    ensure_storage(path)
    validate_student(student)

    students = load_students(path)

    for existing in students:
        if existing["fio"] == student["fio"]:
            raise ValueError(f"Student {student['fio']} already exists")

    students.append(dict(student))
    save_students(path, students)


def list_students(path, sort_by=None) -> list[dict]:
    """
    Возвращает всех студентов из файла.

    sort_by может быть None, "fio" или "gpa". Для None оставляю порядок как
    в файле, для остальных сортирую через sorted. Любое другое значение это
    ошибка, чтобы опечатка не превращалась молча в сортировку по умолчанию.
    """
    students = load_students(path)

    if sort_by is None:
        return students
    if sort_by == "fio":
        return sorted(students, key=lambda rec: rec["fio"])
    if sort_by == "gpa":
        return sorted(students, key=lambda rec: rec["gpa"])

    raise ValueError(f"Unknown sort field: {sort_by}")


def find_students(path, substr: str) -> list[dict]:
    """
    Ищет студентов по куску ФИО без учёта регистра.

    Просто проверяю, входит ли substr в fio после lower с обеих сторон.
    Пустая подстрока честно вернёт всех, это нормальное поведение строки.
    """
    students = load_students(path)
    needle = substr.lower()

    return [rec for rec in students if needle in rec["fio"].lower()]


def remove_student(path, fio: str) -> int:
    """
    Удаляет всех студентов с указанным ФИО и возвращает их количество.

    Сравнение точное, регистр важен. Если такого студента нет, файл зря не
    перезаписываю, просто возвращаю 0.
    """
    students = load_students(path)
    remaining = [rec for rec in students if rec["fio"] != fio]
    removed = len(students) - len(remaining)

    if removed:
        save_students(path, remaining)

    return removed


def update_student(path, fio: str, **fields) -> bool:
    """
    Обновляет поля первой записи с указанным ФИО.

    Неизвестный ключ в fields это всегда KeyError, даже если студента с таким
    ФИО в файле нет. Для gpa разрешаю передать строку, привожу её к float так
    же, как это делает student_from_dict. Итоговую запись валидирую целиком.
    Возвращаю True, если запись нашлась, и False, если нет.
    """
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


def stats(path) -> dict:
    """
    Собирает статистику по всем студентам из файла.

    В словаре лежат количество, минимальный, максимальный и средний gpa,
    разбивка по группам и топ-5 студентов по gpa. Для пустого файла min, max
    и avg равны None, потому что считать среднее по нулю записей бессмысленно.
    """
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
