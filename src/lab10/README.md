# ЛР10

# Содержание
1. [Теория](#теория)
2. [structures.py](#structurespy)
    - [Стек](#стек)
    - [Очередь](#очередь)
    - [is_balanced](#is_balanced)
3. [linked_list.py](#linked_listpy)
    - [Node](#node)
    - [ll_from_list](#ll_from_list)
    - [ll_to_list](#ll_to_list)
    - [ll_length](#ll_length)
    - [ll_prepend](#ll_prepend)
    - [ll_append](#ll_append)
    - [ll_insert](#ll_insert)
    - [ll_remove](#ll_remove)
    - [ll_remove_at](#ll_remove_at)
    - [ll_reverse](#ll_reverse)
    - [ll_repr](#ll_repr)
    - [Дополнительное задание](#дополнительное-задание)
4. [bench.py](#benchpy)
5. [Таблица бенчмарка](#таблица-бенчмарка)
6. [data/lab10](#datalab10)
7. [images/lab10](#imageslab10)
8. [P.S.](#ps)


# Теория
Стек работает по принципу LIFO, последний пришёл, первый вышел. У очереди
принцип FIFO, первый пришёл, первый вышел. Связный список это цепочка узлов,
где каждый узел хранит значение и ссылку на следующий.

Основные сложности:

| Структура | Операция | Сложность |
|-----------|----------|-----------|
| Стек на list | push, pop, peek | O(1) |
| Очередь на deque | enqueue, dequeue, peek | O(1) |
| Очередь на list | pop(0) | O(n), потому что все элементы сдвигаются |
| Связный список | prepend | O(1) |
| Связный список | append без tail | O(n) |
| Связный список | доступ по индексу, поиск | O(n) |
| Связный список | reverse | O(n) по времени, O(1) по памяти |

Главная ловушка связного списка в том, что голова может измениться. Если
функция добавила или удалила первый узел, она возвращает новую голову, и
результат надо присвоить: `head = ll_prepend(head, value)`.

# structures.py
Код тут: [ТЫК](structures.py)

## Стек
Стек это обычный `list`, вершина у него справа. Все операции идут с концом
списка, поэтому сдвигать элементы не нужно.

```py
from src.lab10.structures import (
    stack_is_empty,
    stack_peek,
    stack_pop,
    stack_push,
)

st = []
stack_push(st, "a")
stack_push(st, "b")

print(stack_peek(st))        # b
print(stack_pop(st))         # b
print(stack_is_empty(st))    # False
print(stack_pop(st))         # a
print(stack_is_empty(st))    # True
```

### stack_push
Кладёт элемент на вершину. Для `list` это `append`, то есть O(1)
амортизированно.

```py
def stack_push(st, item) -> None:
    st.append(item)
```

### stack_pop
Снимает верхний элемент и возвращает его. На пустом стеке кидаю `IndexError`
с нормальным сообщением, а не голое `pop from empty list`.

```py
def stack_pop(st):
    if stack_is_empty(st):
        raise IndexError("pop from empty stack")
    return st.pop()
```

### stack_peek
Смотрит на верхний элемент, но не снимает его. На пустом стеке возвращает
`None`. Это поведение выбрано специально, чтобы не ловить исключение при
каждой проверке.

```py
def stack_peek(st):
    if stack_is_empty(st):
        return None
    return st[-1]
```

### stack_is_empty
Проверяет, пуст ли стек. Пустой список в Python ложный, поэтому хватает
`not st`.

```py
def stack_is_empty(st) -> bool:
    return not st
```

## Очередь
Очередь построена на `collections.deque`. Голова у неё слева, новые элементы
добавляются справа. `deque` умеет снимать с любого конца за O(1), поэтому
это честная очередь, а не `list.pop(0)`.

```py
from collections import deque
from src.lab10.structures import (
    queue_dequeue,
    queue_enqueue,
    queue_is_empty,
    queue_peek,
)

q = deque()
queue_enqueue(q, 1)
queue_enqueue(q, 2)

print(queue_peek(q))         # 1
print(queue_dequeue(q))      # 1
print(queue_is_empty(q))     # False
```

### queue_enqueue
Добавляет элемент в конец очереди. Для `deque` это `append` за O(1).

```py
def queue_enqueue(q, item) -> None:
    q.append(item)
```

### queue_dequeue
Забирает элемент из начала очереди. На пустой очереди кидаю `IndexError`.

```py
def queue_dequeue(q):
    if queue_is_empty(q):
        raise IndexError("dequeue from empty queue")
    return q.popleft()
```

### queue_peek
Смотрит на первый элемент, не вынимая его. Для пустой очереди возвращает
`None`, как и стек.

```py
def queue_peek(q):
    if queue_is_empty(q):
        return None
    return q[0]
```

### queue_is_empty
Проверяет, пуста ли очередь.

```py
def queue_is_empty(q) -> bool:
    return not q
```

## is_balanced
Проверяет правильность скобочной последовательности для `()`, `[]` и `{}`.
Остальные символы игнорируются. Прохожу строку один раз, открывающие скобки
кладу в стек. На закрывающей проверяю, что сверху лежит парная открывающая.
В конце стек должен быть пустым.

```py
def is_balanced(s: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}
    st = []

    for char in s:
        if char in "([{":
            stack_push(st, char)
        elif char in pairs:
            if stack_is_empty(st) or stack_peek(st) != pairs[char]:
                return False
            stack_pop(st)

    return stack_is_empty(st)
```

### Пример запуска
```py
print(is_balanced("([]{})"))  # True
print(is_balanced("([)]"))    # False
print(is_balanced("(("))      # False
print(is_balanced(""))        # True
print(is_balanced("a + b"))   # True, не скобки просто пропущены
```


# linked_list.py
Код тут: [ТЫК](linked_list.py)

Список задаётся ссылкой на голову, то есть `Node` или `None`. Никакой
обёртки-класса нет, поэтому все функции принимают `head` и возвращают
новую голову, если она могла измениться.

## Node
Единственный класс в этой лабе, и у него только конструктор. Это запись
из двух полей, всё поведение живёт в функциях `ll_*`.

```py
class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next
```

## ll_from_list
Собирает список из обычного `list`. Иду по значениям с конца и цепляю
каждый новый узел перед предыдущим, так получается O(n).

```py
def ll_from_list(values) -> Node | None:
    head = None

    for value in reversed(list(values)):
        head = Node(value, head)

    return head
```

### Пример запуска
```py
from src.lab10.linked_list import ll_from_list, ll_repr

head = ll_from_list([1, 2, 3])
print(ll_repr(head))  # [1] -> [2] -> [3] -> None
print(ll_from_list([]))  # None
```

## ll_to_list
Превращает список обратно в обычный `list`.

```py
def ll_to_list(head) -> list:
    values = []
    current = head

    while current is not None:
        values.append(current.value)
        current = current.next

    return values
```

### Пример запуска
```py
print(ll_to_list(head))  # [1, 2, 3]
```

## ll_length
Считает узлы проходом от головы. Длина отдельно не хранится, поэтому
операция O(n).

```py
def ll_length(head) -> int:
    length = 0
    current = head

    while current is not None:
        length += 1
        current = current.next

    return length
```

### Пример запуска
```py
print(ll_length(head))  # 3
```

## ll_prepend
Добавляет элемент в начало за O(1). Новый узел ссылается на старую голову,
и его надо присвоить обратно в `head`.

```py
def ll_prepend(head, value) -> Node:
    return Node(value, head)
```

### Пример запуска
```py
head = ll_prepend(head, 0)
print(ll_repr(head))  # [0] -> [1] -> [2] -> [3] -> None
```

## ll_append
Добавляет элемент в конец. Хвост отдельно не хранится, поэтому иду до
последнего узла, это O(n). Для пустого списка новая голова и есть новый узел.

```py
def ll_append(head, value) -> Node:
    new_node = Node(value)

    if head is None:
        return new_node

    current = head
    while current.next is not None:
        current = current.next

    current.next = new_node
    return head
```

### Пример запуска
```py
head = ll_append(head, 4)
print(ll_repr(head))  # [0] -> [1] -> [2] -> [3] -> [4] -> None
```

## ll_insert
Вставляет значение по индексу. Индекс может быть от 0 до длины списка
включительно. Всё остальное это `IndexError`. До места вставки нужно дойти
от головы, поэтому операция O(n).

```py
def ll_insert(head, idx: int, value) -> Node:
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
```

### Пример запуска
```py
head = ll_insert(head, 2, 99)
print(ll_repr(head))  # [0] -> [1] -> [99] -> [2] -> [3] -> [4] -> None
```

## ll_remove
Удаляет первое вхождение значения. Если значение стоит в голове, голова
меняется, поэтому результат надо присвоить. Если значения нет, кидаю
`ValueError`, как `list.remove`.

```py
def ll_remove(head, value):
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
```

### Пример запуска
```py
head = ll_remove(head, 99)
print(ll_repr(head))  # [0] -> [1] -> [2] -> [3] -> [4] -> None

ll_remove(head, 42)
# ValueError: 42 not found in list
```

## ll_remove_at
Удаляет узел по индексу. Добавил этот вариант дополнительно, потому что
по ТЗ можно было выбрать любой. Некорректный индекс даёт `IndexError`.
Удаление головы это O(1), удаление из середины O(n) из-за прохода.

```py
def ll_remove_at(head, idx: int):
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
```

### Пример запуска
```py
head = ll_remove_at(head, 0)
print(ll_repr(head))  # [1] -> [2] -> [3] -> [4] -> None
```

## ll_reverse
Разворачивает список на месте итеративно, тремя ссылками `prev`, `current`
и `nxt`. Новый список не создаётся, значения в `list` не копируются.

```py
def ll_reverse(head):
    previous = None
    current = head

    while current is not None:
        nxt = current.next
        current.next = previous
        previous = current
        current = nxt

    return previous
```

### Пример запуска
```py
head = ll_reverse(head)
print(ll_repr(head))  # [4] -> [3] -> [2] -> [1] -> None
```

## ll_repr
Строковое представление списка. Для пустого списка возвращает `None`.

```py
def ll_repr(head) -> str:
    parts = []
    current = head

    while current is not None:
        parts.append(f"[{current.value}]")
        current = current.next

    if not parts:
        return "None"

    return " -> ".join(parts) + " -> None"
```

### Пример запуска
```py
print(ll_repr(ll_from_list([1, 2, 3])))  # [1] -> [2] -> [3] -> None
print(ll_repr(None))                     # None
```

## Дополнительное задание
### ll_middle
Средний узел за один проход двумя указателями. Медленный идёт на один узел,
быстрый на два. Для чётной длины возвращается второй из двух средних.

```py
def ll_middle(head):
    slow = head
    fast = head

    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next

    return slow
```

```py
print(ll_middle(ll_from_list([1, 2, 3, 4, 5])).value)  # 3
print(ll_middle(ll_from_list([1, 2, 3, 4])).value)     # 3
```

### ll_has_cycle
Проверка цикла алгоритмом Флойда. Если быстрый указатель догнал медленный,
значит цикл есть. Множество посещённых узлов не используется.

```py
def ll_has_cycle(head) -> bool:
    slow = head
    fast = head

    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next

        if slow is fast:
            return True

    return False
```

```py
plain = ll_from_list([1, 2, 3])
print(ll_has_cycle(plain))  # False

cyclic = ll_from_list([1, 2, 3])
cyclic.next.next.next = cyclic
print(ll_has_cycle(cyclic))  # True
```

### DoublyNode, dll_from_list, dll_append, dll_repr
Двусвязный список хранит ещё и `prev`, поэтому по нему можно идти в обе
стороны. Формат вывода из ТЗ: `None <- [A] <-> [B] <-> [C] -> None`.

```py
class DoublyNode:
    def __init__(self, value, prev=None, next=None):
        self.value = value
        self.prev = prev
        self.next = next


def dll_from_list(values) -> DoublyNode | None:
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
    parts = []
    current = head

    while current is not None:
        parts.append(f"[{current.value}]")
        current = current.next

    if not parts:
        return "None"

    return "None <- " + " <-> ".join(parts) + " -> None"
```

```py
dll = dll_from_list(["A", "B", "C"])
print(dll_repr(dll))
# None <- [A] <-> [B] <-> [C] -> None

dll = dll_append(dll, "D")
print(dll_repr(dll))
# None <- [A] <-> [B] <-> [C] <-> [D] -> None
```

### rpn
Калькулятор обратной польской записи на стеке. Числа кладутся в стек,
на операторе снимаются два верхних значения, результат кладётся обратно.

```py
def rpn(expr: str) -> float:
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
```

```py
print(rpn("3 4 + 2 *"))  # 14.0
print(rpn("7 2 /"))      # 3.5
```


# bench.py
Код тут: [ТЫК](bench.py)

Замеры через `timeit`. Для стабильности каждый замер повторяется три раза
и берётся минимум, потому что первый запуск часто чуть медленнее из-за
прогрева интерпретатора. Данные для очереди создаются заново на каждый
прогон, иначе после первого замера структура была бы уже пустой.

Что сравнивается:

- удаление из начала: `list.pop(0)` против `deque.popleft()`;
- вставка в начало: `list.insert(0, x)` против `ll_prepend(head, x)`.

Таблица печатается в консоль и пишется в `data/lab10/bench.csv` через
`write_csv` из ЛР04.

### Запуск
```text
$ python -m src.lab10.bench
```

# Таблица бенчмарка
Значения на моей машине, в секундах. Последний столбец показывает, во
сколько раз `list` медленнее второго варианта.

```text
┌───────────┬────────┬──────────┬──────────┬────────┐
│ operation │ n      │ list     │ deque/ll │ times  │
├───────────┼────────┼──────────┼──────────┼────────┤
│ queue pop │ 10000  │ 0.005676 │ 0.000297 │ 19.1   │
│ prepend   │ 10000  │ 0.013271 │ 0.000946 │ 14.0   │
│ queue pop │ 100000 │ 0.718501 │ 0.00338  │ 212.6  │
│ prepend   │ 100000 │ 1.4908   │ 0.01537  │ 97.0   │
└───────────┴────────┴──────────┴──────────┴────────┘
```

Почему `pop(0)` медленный: при удалении первого элемента `list` сдвигает
все оставшиеся элементы на одну позицию влево. На n удалений суммарно
получается примерно n²/2 сдвигов, то есть O(n²) на всю серию. `deque`
устроен как блоки, и `popleft` просто отрезает левый блок, поэтому O(1)
на операцию. Отсюда разница в 19 раз на 10 000 и в 213 раз на 100 000.

Почему `ll_prepend` не замедляется с ростом n: вставка в начало связного
списка не зависит от длины. Создаётся один узел, его `next` указывает на
старую голову, и всё. Это O(1) на операцию. У `list.insert(0, x)` всё
наоборот: каждый раз сдвигается весь массив, поэтому на 100 000 элементов
разница выросла примерно в сто раз.

# data/lab10
Файл [bench.csv](../../data/lab10/bench.csv) с результатами замеров.

```csv
operation,n,list,deque/ll,times
queue pop,10000,0.005676,0.000297,19.1
prepend,10000,0.013271,0.000946,14.0
queue pop,100000,0.718501,0.00338,212.6
prepend,100000,1.4908,0.01537,97.0
```

# images/lab10
Папка под скриншоты уже создана. Сюда лягут примеры структур в интерпретаторе,
`ll_repr` до и после `ll_reverse`, а также таблица бенчмарка.

# P.S.
Скриншоты сниму сам. Классов в коде только два: `Node` и `DoublyNode` из
дополнительного задания, и у обоих только `__init__`. В `ll_reverse` список
разворачивается на месте, значения в обычный `list` не копируются.
