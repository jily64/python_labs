import json
from json import JSONDecodeError
from pathlib import Path

from src.lab08.models import validate_student, student_from_dict

def students_to_json(students, path):
    path = Path(path)
    if not path.is_file():
        raise ValueError("Must be a file, not dir")
    
    with open(path, "w", encoding="utf-8") as f:
        json.dump(students, f, ensure_ascii=False, indent=2)
    
def students_from_json(path) -> list[dict]:
    path = Path(path)
    if not path.is_file():
        raise ValueError("Must be a file, not dir")

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    
    except JSONDecodeError:
        raise JSONDecodeError("Incorrect JSON syntax")
    except FileNotFoundError:
        raise FileNotFoundError("No file found")
    except Exception as e:
        raise e

    skipped = 0
    for i in data:
        try:
            validate_student(i) 
            fixed = student_from_dict(i)
        except:
            skipped += 1
            continue