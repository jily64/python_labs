import json
from json import JSONDecodeError
from pathlib import Path

from src.lab08.models import student_from_dict, student_to_dict

def students_to_json(students, path):
    path = Path(path)
    if path.is_dir():
        raise ValueError("Must be a file, not dir")

    data = [student_to_dict(s) for s in students]

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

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

