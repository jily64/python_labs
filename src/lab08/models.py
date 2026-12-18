
from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")

def make_student(fio, birthdate, group, gpa) -> dict:
    """
    Очевидно, что можно юзать pydantic
    """

    # checkers
    # fio
    # if not isinstance(fio, str):
    #     raise ValueError("incorrect fio type")
    # if not fio.strip():
    #     raise ValueError("incorrect fio data")

    # # group
    # if not isinstance(group, str):
    #     raise ValueError("incorrect group type")
    # if not group.strip():
    #     raise ValueError("incorrect group data")
    
    # # birthdate
    # if not isinstance(birthdate, str):
    #     raise ValueError("incorrect birthdate type")
    # try:
    #     parsed_date = date.fromisoformat(birthdate)
    # except ValueError:
    #     raise ValueError("incorrect birthdate data type")
    # if parsed_date > date.today():
    #     raise ValueError("birthdate cant be in future")

    # # gpa
    # if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
    #     raise ValueError("incorrect gpa type")
    # gpa = float(gpa)
    # if not (0 <= gpa <= 5):
    #     raise ValueError("gpa must be between 0 and 5")

    return {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa}
    
    
def validate_student(rec) -> None:
    # checkers
    # data
    if not isinstance(rec, dict):
        raise ValueError("rec must be dict")
    if set(STUDENT_FIELDS) != set(rec):
        raise ValueError("unmatching fields")

    # fio
    if not isinstance(rec["fio"], str):
        raise ValueError("incorrect fio type")
    if not rec["fio"].strip():
        raise ValueError("incorrect fio data")

    # group
    if not isinstance(rec["group"], str):
        raise ValueError("incorrect group type")
    if not rec["group"].strip():
        raise ValueError("incorrect group data")

    # birthdate
    if not isinstance(rec["birthdate"], str):
        raise ValueError("incorrect birthdate type")
    try:
        parsed_date = date.fromisoformat(rec["birthdate"])
    except ValueError:
        raise ValueError("incorrect birthdate data type")
    if parsed_date > date.today():
        raise ValueError("birthdate cant be in future")

    # gpa
    if isinstance(rec["gpa"], bool) or not isinstance(rec["gpa"], (int, float)):
        raise ValueError("incorrect gpa type")
    if not (0 <= rec["gpa"] <= 5):
        raise ValueError("gpa must be between 0 and 5")


def student_age(rec, today=None) -> int:
    validate_student(rec)
    if today is None:
        today = date.today()

    birthdate = date.fromisoformat(rec["birthdate"])

    return today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))


def format_student(rec) -> str:
    validate_student(rec)

    def fio_string_unwrapper(fio: str) -> list[str]:
        """
        Просто превращает строку с фио в адекватный вид и возвращает ее раздеренной на слова.
        
        Скопированно с 2 лабы
        """

        return [i[0].upper() + i[1:] for i in fio.split()]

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


def student_to_dict(rec) -> dict:
    if not isinstance(rec, dict):
        raise ValueError("rec must be dict")

    validate_student(rec)
    return dict(rec)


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