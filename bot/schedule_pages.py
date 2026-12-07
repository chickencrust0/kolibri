from datetime import date

from bot.formatting import lesson_sort_key
from max_api.keyboards import btn_callback, keyboard


PAGE_SIZE = 5


def parse_page(payload):
    _, start, end, number = payload.split(":")
    date.fromisoformat(start)
    date.fromisoformat(end)
    return start, end, int(number)


def schedule_page(lessons, page, role, start, end):
    ordered = sorted(lessons, key=lambda lesson: (*lesson_sort_key(lesson), str(lesson["id"])))
    pages = max(1, (len(ordered) + PAGE_SIZE - 1) // PAGE_SIZE)
    page = min(max(page, 1), pages)
    offset = (page - 1) * PAGE_SIZE
    rows = []
    navigation = []
    for label, target in [("« Первая", 1), ("‹ Назад", page - 1),
                          ("Далее ›", page + 1), ("Последняя »", pages)]:
        if target == page or not 1 <= target <= pages:
            continue
        payload = f"{role}_page:{start}:{end}:{target}"
        if all(button["payload"] != payload for button in navigation):
            navigation.append(btn_callback(label, payload))
    if navigation:
        rows.append(navigation)
    rows.append([btn_callback("Другой период", f"menu:{role}:schedule"),
                 btn_callback("Главное меню", "menu:start")])
    return ordered[offset:offset + PAGE_SIZE], f"Страница {page} из {pages}", [keyboard(rows)]
