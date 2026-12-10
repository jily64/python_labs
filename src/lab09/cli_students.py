import argparse
import sys

from src.lab08.models import format_student, make_student
from src.lab09.group import (
    add_student,
    find_students,
    list_students,
    remove_student,
    stats,
    update_student,
)


DEFAULT_DB = "data/lab09/students.csv"


def build_parser() -> argparse.ArgumentParser:
    """
    Собирает парсер со всеми подкомандами.

    --db висит на основном парсере, поэтому его можно указать до подкоманды.
    В каждой подкоманде он тоже есть, но с default=SUPPRESS, чтобы не затирать
    значение, если путь передали в начале строки.
    """
    parser = argparse.ArgumentParser(description="Хранилище студентов на CSV")
    parser.add_argument("--db", default=DEFAULT_DB, help="путь к CSV-файлу")

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="добавить студента")
    add_parser.add_argument("--db", default=argparse.SUPPRESS, help="путь к CSV-файлу")
    add_parser.add_argument("--fio", required=True, help="ФИО студента")
    add_parser.add_argument("--birthdate", required=True, help="дата рождения YYYY-MM-DD")
    add_parser.add_argument("--group", required=True, help="номер группы")
    add_parser.add_argument("--gpa", required=True, type=float, help="средний балл от 0 до 5")

    list_parser = subparsers.add_parser("list", help="вывести всех студентов")
    list_parser.add_argument("--db", default=argparse.SUPPRESS, help="путь к CSV-файлу")
    list_parser.add_argument("--sort", choices=("fio", "gpa"), help="сортировка")

    find_parser = subparsers.add_parser("find", help="найти по куску ФИО")
    find_parser.add_argument("--db", default=argparse.SUPPRESS, help="путь к CSV-файлу")
    find_parser.add_argument("--q", required=True, help="подстрока для поиска")

    remove_parser = subparsers.add_parser("remove", help="удалить по ФИО")
    remove_parser.add_argument("--db", default=argparse.SUPPRESS, help="путь к CSV-файлу")
    remove_parser.add_argument("--fio", required=True, help="ФИО студента")

    update_parser = subparsers.add_parser("update", help="обновить запись")
    update_parser.add_argument("--db", default=argparse.SUPPRESS, help="путь к CSV-файлу")
    update_parser.add_argument("--fio", required=True, help="ФИО студента")
    update_parser.add_argument("--gpa", type=float, help="новый средний балл")
    update_parser.add_argument("--group", help="новая группа")
    update_parser.add_argument("--birthdate", help="новая дата рождения")

    stats_parser = subparsers.add_parser("stats", help="статистика по студентам")
    stats_parser.add_argument("--db", default=argparse.SUPPRESS, help="путь к CSV-файлу")

    return parser


def print_stats(data: dict) -> None:
    """
    Печатает статистику обычными строками, без таблиц.

    Для пустого хранилища min, max и avg приходят как None, поэтому проверяю
    их отдельно и не пытаюсь форматировать как float.
    """
    print(f"Students: {data['count']}")

    if data["count"]:
        print(
            "GPA: "
            f"min {data['min_gpa']:.2f}, "
            f"max {data['max_gpa']:.2f}, "
            f"avg {data['avg_gpa']:.2f}"
        )
    else:
        print("GPA: no data")

    print("Groups:")
    for group, count in sorted(data["groups"].items()):
        print(f"  {group}: {count}")

    print("Top 5:")
    for index, student in enumerate(data["top_5_students"], start=1):
        print(f"  {index}. {student['fio']} ({student['gpa']:.2f})")


def main(argv=None) -> int:
    """
    Точка входа CLI. Возвращает код выхода, а не кидает SystemExit сам.

    Все ошибки валидации, отсутствие файла и неизвестные поля ловлю здесь
    и печатаю понятный текст в stderr с кодом 1. Остальные исключения пусть
    летят дальше, чтобы реальный баг не выглядел как ошибка пользователя.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "add":
            student = make_student(args.fio, args.birthdate, args.group, args.gpa)
            add_student(args.db, student)
            print(f"Added: {format_student(student)}")

        elif args.command == "list":
            for student in list_students(args.db, args.sort):
                print(format_student(student))

        elif args.command == "find":
            found = find_students(args.db, args.q)
            if found:
                for student in found:
                    print(format_student(student))
            else:
                print("Nothing found")

        elif args.command == "remove":
            removed = remove_student(args.db, args.fio)
            print(f"Removed {removed} students")

        elif args.command == "update":
            fields = {}
            if args.gpa is not None:
                fields["gpa"] = args.gpa
            if args.group is not None:
                fields["group"] = args.group
            if args.birthdate is not None:
                fields["birthdate"] = args.birthdate

            if update_student(args.db, args.fio, **fields):
                print(f"Updated: {args.fio}")
            else:
                print(f"Student not found: {args.fio}", file=sys.stderr)
                return 1

        elif args.command == "stats":
            print_stats(stats(args.db))

    except (ValueError, KeyError, OSError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
