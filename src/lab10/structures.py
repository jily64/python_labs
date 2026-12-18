from collections import deque


def stack_push(st, item) -> None:
    """
    Кладёт элемент на вершину стека.

    Стек у нас обычный list, вершина у него справа. append добавляет в конец,
    поэтому операция O(1) амортизированно, сдвигать ничего не нужно.
    """
    st.append(item)


def stack_pop(st):
    """
    Снимает верхний элемент стека и возвращает его.

    Если стек пустой, list.pop() сам кинул бы голое "pop from empty list".
    Мне это сообщение кажется слишком техническим, поэтому кидаю IndexError
    с нормальным текстом.
    """
    if stack_is_empty(st):
        raise IndexError("pop from empty stack")
    return st.pop()


def stack_peek(st):
    """
    Смотрит на верхний элемент, но не снимает его.

    Для пустого стека возвращаю None. Это проще, чем ловить исключение
    на каждой проверке. Если на вершине реально лежит None, отличить его
    от пустого стека нельзя, но в этой лабе такие значения не используются.
    """
    if stack_is_empty(st):
        return None
    return st[-1]


def stack_is_empty(st) -> bool:
    """
    Проверяет, пуст ли стек.

    Пустой список в Python ложный, поэтому хватает not st.
    """
    return not st


def queue_enqueue(q, item) -> None:
    """
    Добавляет элемент в конец очереди.

    Для deque append это O(1), потому что внутри не массив с непрерывным
    куском памяти, а блоки, которые не нужно сдвигать.
    """
    q.append(item)


def queue_dequeue(q):
    """
    Забирает элемент из начала очереди и возвращает его.

    deque.popleft() снимает слева за O(1). Для пустой очереди кидаю
    IndexError с понятным текстом, как и в стеке.
    """
    if queue_is_empty(q):
        raise IndexError("dequeue from empty queue")
    return q.popleft()


def queue_peek(q):
    """
    Смотрит на первый элемент очереди, не вынимая его.

    Для пустой очереди возвращаю None. В README это поведение описано,
    чтобы не было сюрпризов.
    """
    if queue_is_empty(q):
        return None
    return q[0]


def queue_is_empty(q) -> bool:
    """
    Проверяет, пуста ли очередь.
    """
    return not q


def is_balanced(s: str) -> bool:
    """
    Проверяет правильность скобочной последовательности.

    Прохожу строку один раз. Открывающие скобки кладу в стек. На закрывающей
    смотрю, лежит ли сверху парная открывающая. Если стек пустой или верх
    не тот, последовательность сломана. Остальные символы просто пропускаю.
    В конце стек обязан быть пустым, иначе остались незакрытые скобки.
    """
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
