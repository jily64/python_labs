import timeit
from collections import deque
from pathlib import Path

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend
from src.lib.tables import create_table


REPO_ROOT = Path(__file__).resolve().parents[2]
BENCH_CSV = REPO_ROOT / "data" / "lab10" / "bench.csv"

HEADER = ("operation", "n", "list", "deque/ll", "times")
SIZES = (10_000, 100_000)
REPEAT = 3


def _queue_list(n: int) -> float:
    """
    Замеряет n удалений из начала обычного списка.

    Каждый раз строю список заново, потому что после n удалений он пустой
    и повторять замер на нём уже нельзя. Для стабильности делаю несколько
    прогонов и беру лучший, шум от планировщика так почти не мешает.
    """
    lst = list(range(n))
    return timeit.timeit(lambda: lst.pop(0), number=n)


def _queue_deque(n: int) -> float:
    """
    Замеряет n удалений из начала deque.

    Логика та же, что и со списком: свежая структура на каждый прогон.
    """
    dq = deque(range(n))
    return timeit.timeit(lambda: dq.popleft(), number=n)


def bench_queue(n: int) -> tuple[float, float]:
    """
    Сравнивает удаление из начала у list и у deque.

    Оба замера включают ровно n операций, поэтому время можно честно делить
    друг на друга. Беру минимум из нескольких попыток: первый запуск часто
    чуть медленнее из-за прогрева интерпретатора.
    """
    t_list = min(_queue_list(n) for _ in range(REPEAT))
    t_deque = min(_queue_deque(n) for _ in range(REPEAT))

    return t_list, t_deque


def _list_insert_front(n: int) -> list:
    """
    Вставляет n элементов в начало обычного списка.

    Начинаю с пустого списка и каждый раз вставляю в позицию 0. Именно
    эту операцию ТЗ просит замерить, потому что она сдвигает все элементы
    вправо и стоит O(n) на каждую вставку.
    """
    data = []

    for value in range(n):
        data.insert(0, value)

    return data


def _ll_prepend_n(n: int) -> object:
    """
    Вставляет n элементов в начало связного списка.

    Каждый раз обновляю голову через ll_prepend. Новый узел просто смотрит
    на старую голову, сдвигать ничего не нужно, поэтому каждая вставка O(1).
    """
    head = None

    for value in range(n):
        head = ll_prepend(head, value)

    return head


def bench_prepend(n: int) -> tuple[float, float]:
    """
    Сравнивает вставку в начало у list и у связного списка.

    Оба варианта стартуют с пустой структуры и делают n вставок. Время
    включает сам цикл, но он одинаковый, поэтому на сравнение не влияет.
    Как и в очереди, беру минимум из нескольких прогонов, чтобы убрать шум.
    """
    t_list = min(
        timeit.repeat(lambda: _list_insert_front(n), number=1, repeat=REPEAT)
    )
    t_ll = min(timeit.repeat(lambda: _ll_prepend_n(n), number=1, repeat=REPEAT))

    return t_list, t_ll


def make_rows() -> list[tuple]:
    """
    Прогоняет оба бенчмарка на всех размерах и собирает строки таблицы.

    Для каждой строки считаю, во сколько раз list медленнее второго варианта.
    Если list вдруг окажется быстрее, число всё равно будет меньше единицы,
    и это сразу будет видно.
    """
    rows = []

    for n in SIZES:
        t_list, t_deque = bench_queue(n)
        rows.append(
            (
                "queue pop",
                n,
                round(t_list, 6),
                round(t_deque, 6),
                round(t_list / t_deque, 1),
            )
        )

        t_list, t_ll = bench_prepend(n)
        rows.append(
            (
                "prepend",
                n,
                round(t_list, 6),
                round(t_ll, 6),
                round(t_list / t_ll, 1),
            )
        )

    return rows


if __name__ == "__main__":
    rows = make_rows()

    print(create_table(HEADER, rows))
    write_csv(rows, BENCH_CSV, header=HEADER)
    print(f"CSV saved: {BENCH_CSV}")
