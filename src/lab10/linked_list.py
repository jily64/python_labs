from src.lab10.structures import stack_pop, stack_push


class Node:
    """
    Узел односвязного списка.

    Это просто запись из двух полей: значение и ссылка на следующий узел.
    Никаких методов, кроме конструктора, тут нет. Всё поведение живёт
    в функциях ll_* ниже.
    """

    def __init__(self, value, next=None):
        """
        Создаёт узел.

        next по умолчанию None, потому что новый узел чаще всего становится
        последним. Если его вставляют в начало, ссылку передают явно.
        """
        self.value = value
        self.next = next


def ll_from_list(values) -> Node | None:
    """
    Собирает односвязный список из обычного списка значений.

    Иду по values с конца и каждый новый узел цепляю перед предыдущим.
    Так получается O(n) и без отдельной возни с хвостом. Пустой список
    превращается в None, потому что пустой список это просто отсутствие головы.
    """
    head = None

    for value in reversed(list(values)):
        head = Node(value, head)

    return head


def ll_to_list(head) -> list:
    """
    Превращает список обратно в обычный list значений.

    Иду от головы к хвосту, пока не встречу None. Это O(n), потому что
    другого способа добраться до элементов нет.
    """
    values = []
    current = head

    while current is not None:
        values.append(current.value)
        current = current.next

    return values


def ll_length(head) -> int:
    """
    Считает количество узлов проходом от головы.

    Длину отдельно не храню, поэтому каждый раз это O(n). Зато структура
    проще и её нельзя рассинхронизировать с реальным содержимым.
    """
    length = 0
    current = head

    while current is not None:
        length += 1
        current = current.next

    return length


def ll_prepend(head, value) -> Node:
    """
    Добавляет значение в начало и возвращает новую голову.

    Это O(1): создаём узел, его next указывает на старую голову, и всё.
    Старая голова остаётся на месте, но теперь она вторая. Поэтому результат
    обязательно нужно присвоить: head = ll_prepend(head, value).
    """
    return Node(value, head)


def ll_append(head, value) -> Node:
    """
    Добавляет значение в конец и возвращает голову списка.

    Если список пустой, новая голова и есть новый узел. Иначе иду до
    последнего узла и цепляю новый за него. Это O(n), потому что хвост
    отдельно не хранится.
    """
    new_node = Node(value)

    if head is None:
        return new_node

    current = head
    while current.next is not None:
        current = current.next

    current.next = new_node
    return head


def ll_insert(head, idx: int, value) -> Node:
    """
    Вставляет значение по индексу idx и возвращает голову.

    idx может быть от 0 до длины списка включительно. Вставка в начало
    и в конец разрешена, всё остальное это IndexError. Иду до узла перед
    местом вставки, поэтому операция O(n). Сравните с ll_prepend, там O(1),
    потому что голова всегда под рукой.
    """
    if idx < 0:
        raise IndexError("index out of range")

    if idx == 0:
        return Node(value, head)

    previous = head
    for _ in range(idx - 1):
        if previous is None:
            raise IndexError("index out of range")
        previous = previous.next

    if previous is None:
        raise IndexError("index out of range")

    previous.next = Node(value, previous.next)
    return head


def ll_remove(head, value):
    """
    Удаляет первое вхождение value и возвращает новую голову.

    Если значение стоит в голове, голова меняется, поэтому результат нужно
    присвоить. Если такого значения нет, кидаю ValueError, как это делает
    list.remove. Так ошибка не проходит молча.
    """
    if head is None:
        raise ValueError(f"{value!r} not found in list")

    if head.value == value:
        return head.next

    previous = head
    current = head.next

    while current is not None:
        if current.value == value:
            previous.next = current.next
            return head
        previous = current
        current = current.next

    raise ValueError(f"{value!r} not found in list")


def ll_remove_at(head, idx: int):
    """
    Удаляет узел по индексу и возвращает новую голову.

    Добавил эту функцию дополнительно к ll_remove, потому что по ТЗ можно
    было выбрать любой вариант. Индекс от 0 до длины минус один, иначе
    IndexError. Удаление в голове O(1), в середине O(n) из-за прохода.
    """
    if idx < 0 or head is None:
        raise IndexError("index out of range")

    if idx == 0:
        return head.next

    previous = head
    current = head.next

    for _ in range(idx - 1):
        if current is None:
            raise IndexError("index out of range")
        previous = current
        current = current.next

    if current is None:
        raise IndexError("index out of range")

    previous.next = current.next
    return head


def ll_reverse(head):
    """
    Разворачивает список на месте и возвращает новую голову.

    Держу три ссылки: prev, current и nxt. На каждом шаге запоминаю следующий
    узел, разворачиваю current.next назад и сдвигаю prev с current вперёд.
    Новый список не создаю, просто меняю ссылки. Это O(n) по времени и O(1)
    по дополнительной памяти.
    """
    previous = None
    current = head

    while current is not None:
        nxt = current.next
        current.next = previous
        previous = current
        current = nxt

    return previous


def ll_repr(head) -> str:
    """
    Делает читаемое строковое представление списка.

    Формат такой же, как в ТЗ: [1] -> [2] -> [3] -> None. Для пустого списка
    просто None. Значения привожу к str, чтобы числа и строки выглядели
    единообразно.
    """
    parts = []
    current = head

    while current is not None:
        parts.append(f"[{current.value}]")
        current = current.next

    if not parts:
        return "None"

    return " -> ".join(parts) + " -> None"


def ll_middle(head):
    """
    Находит средний узел за один проход.

    Запускаю два указателя. Медленный идёт на один узел, быстрый на два.
    Когда быстрый дойдёт до конца, медленный будет в середине. Для чётной
    длины возвращаю второй из двух средних узлов. Пустой список даёт None.
    """
    slow = head
    fast = head

    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next

    return slow


def ll_has_cycle(head) -> bool:
    """
    Проверяет, есть ли в списке цикл, алгоритмом Флойда.

    Медленный указатель идёт на один шаг, быстрый на два. Если цикл есть,
    быстрый рано или поздно догонит медленного и они встретятся. Множество
    посещённых узлов не нужно, поэтому дополнительная память O(1).
    """
    slow = head
    fast = head

    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next

        if slow is fast:
            return True

    return False


class DoublyNode:
    """
    Узел двусвязного списка.

    Отличается от Node ссылкой prev. Тоже только конструктор, всё поведение
    в функциях dll_*.
    """

    def __init__(self, value, prev=None, next=None):
        """
        Создаёт узел с ссылками в обе стороны.

        По умолчанию обе ссылки None, потому что одиночный узел ни с чем
        не соединён.
        """
        self.value = value
        self.prev = prev
        self.next = next


def dll_from_list(values) -> DoublyNode | None:
    """
    Собирает двусвязный список из обычного списка.

    Иду слева направо и держу хвост. Новый узел получает prev равным хвосту,
    а хвост получает next на новый узел. На выходе отдаю голову. Пустой
    список даёт None.
    """
    head = None
    tail = None

    for value in values:
        node = DoublyNode(value, prev=tail)

        if tail is None:
            head = node
        else:
            tail.next = node

        tail = node

    return head


def dll_append(head, value) -> DoublyNode:
    """
    Добавляет значение в конец двусвязного списка.

    Хвост отдельно не храню, поэтому иду до последнего узла. Новый узел
    получает prev на старый хвост, а старый хвост next на новый узел.
    Для пустого списка новая голова и есть новый узел. Это O(n).
    """
    new_node = DoublyNode(value)

    if head is None:
        return new_node

    current = head
    while current.next is not None:
        current = current.next

    current.next = new_node
    new_node.prev = current
    return head


def dll_repr(head) -> str:
    """
    Делает строковое представление двусвязного списка.

    Формат из ТЗ: None <- [A] <-> [B] <-> [C] -> None. Стрелки в обе стороны
    показывают, что узлы связаны и вперёд, и назад. Для пустого списка
    возвращаю None.
    """
    parts = []
    current = head

    while current is not None:
        parts.append(f"[{current.value}]")
        current = current.next

    if not parts:
        return "None"

    return "None <- " + " <-> ".join(parts) + " -> None"


def rpn(expr: str) -> float:
    """
    Считает выражение в обратной польской записи.

    Иду по токенам. Число кладу в стек. На операторе снимаю два верхних
    значения, применяю операцию и кладу результат обратно. В конце в стеке
    должен остаться ровно один элемент, это и есть ответ. Деление на ноль
    превращаю в ValueError с понятным текстом.
    """
    st = []

    for token in expr.split():
        if token in ("+", "-", "*", "/"):
            if len(st) < 2:
                raise ValueError("not enough operands")

            b = stack_pop(st)
            a = stack_pop(st)

            if token == "+":
                stack_push(st, a + b)
            elif token == "-":
                stack_push(st, a - b)
            elif token == "*":
                stack_push(st, a * b)
            else:
                if b == 0:
                    raise ValueError("division by zero")
                stack_push(st, a / b)
        else:
            try:
                stack_push(st, float(token))
            except ValueError:
                raise ValueError(f"unknown token: {token}") from None

    if len(st) != 1:
        raise ValueError("expression must leave exactly one value")

    return stack_pop(st)
