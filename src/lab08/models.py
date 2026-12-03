
from datetime import datetime

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")

def make_student(fio, birthdate, group, gpa) -> dict:
    """
    Очевидно, что можно юзать pydantic
    """

    # checkers
    # fio
    if not isinstance(fio, str):
        raise TypeError("incorrect fio type")
    if not fio.strip():
        raise ValueError("incorrect fio data")

    # group
    if not isinstance(group, str):
        raise TypeError("incorrect group type")
    if not group.strip():
        raise ValueError("incorrect group data")
    
    # birthdate
    date = None
    if not isinstance(birthdate, str):
        raise TypeError("incorrect birthdate type")
    try:
        date = datetime.fromisoformat(birthdate)
    except:
        raise ValueError("incorrect birthdate data type")
    if date != None:
        if date > datetime.now():
            raise ValueError("birthdate cant be in future")

    # gpa
    if not (isinstance(gpa, int) or isinstance(gpa, float)):
        raise TypeError("incorrect gpa type")
    if not (0 <= gpa <= 10):
        raise ValueError("gpa must be between 0 and 10")

    return {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa}
    
    
def validate_student(rec) -> None:
    # checkers
    # data
    if not isinstance(rec, dict):
        raise TypeError("rec must be dict")

    # fio
    if not isinstance(fio, str):
        raise TypeError("incorrect fio type")
    if not fio.strip():
        raise ValueError("incorrect fio data")

    # group
    if not isinstance(group, str):
        raise TypeError("incorrect group type")
    if not group.strip():
        raise ValueError("incorrect group data")
    
    # birthdate
    date = None
    if not isinstance(birthdate, str):
        raise TypeError("incorrect birthdate type")
    try:
        date = datetime.fromisoformat(birthdate)
    except:
        raise ValueError("incorrect birthdate data type")
    if date != None:
        if date > datetime.now():
            raise ValueError("birthdate cant be in future")

    # gpa
    if not (isinstance(gpa, int) or isinstance(gpa, float)):
        raise TypeError("incorrect gpa type")
    if not (0 <= gpa <= 10):
        raise ValueError("gpa must be between 0 and 10")
    
    if set(STUDENT_FIELDS) != set(rec):
        raise KeyError("unmatching fields")


def student_age(rec, today=None) -> int:
    validate_student(rec)
    if today == None:
        today = datetime.today()

    birthdate = datetime.fromisoformat(rec["birthdate"])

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
    final_fio = (
        unwrapped_fio[0]
        + " "
        + ". ".join([unwrapped_fio[i][0] for i in range(1, len(unwrapped_fio))])
        + "."
    )

    return f"{final_fio} ({rec["group"].strip().upper()}), {student_age(rec)}, GPA {rec[2]:.2f}"


def student_to_dict(rec) -> dict:
    if not isinstance(rec, dict):
        raise TypeError("rec must be dict")
    return dict(rec)


def student_from_dict(d) -> dict:
    if not isinstance(d, dict):
        raise TypeError("d must be dict")

    rec = {}
    for i in STUDENT_FIELDS:
        if d.get(i, None) == None:
            raise KeyError(f"Cant find field {i} in data")
        rec[i] = d[i]
    
    validate_student(rec)
    rec["gpa"] = float(rec["gpa"])
    
    return rec