import json
from .models import Book
from .errors import BrokenFailError, InvalidBookError, DuplicateIdError


def save_to_json(catalog, filepath):
    # Собираем все книги в обычный список словарей
    items_list = []
    for book in catalog:
        book_dict = {
            "item_id": book.item_id,
            "name": book.name,
            "category": book.category,
            "year": book.year,
            "author": book.author,
            "pages": book.pages,
        }
        items_list.append(book_dict)

    # Формируем главный словарь со списком книг
    result = {
        "items": items_list,
        "format_version": 1
    }

    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=4)


def load_to_json(catalog, filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
    except Exception:
        raise BrokenFailError("Не удалось прочитать файл")

    # Проверяем, что внутри файла лежит словарь и список объектов
    if type(data) is not dict:
        raise BrokenFailError("Неверная структура файла")

    if "format_version" not in data:
        raise BrokenFailError("Отсутствует версия формата")

    if data["format_version"] != 1:
        raise InvalidBookError("Неподдерживаемая версия формата")

    if "items" not in data or type(data["items"]) is not list:
        raise BrokenFailError("Неверный список объектов")

    # Создаём книги во временном словаре, чтобы не сломать основной каталог
    temp_items = {}

    for item in data["items"]:
        if type(item) is not dict:
            raise BrokenFailError("Объект в списке не является словарём")

        # Пробуем создать объект книги(models.py)
        try:
            book = Book(
                item_id=item["item_id"],
                name=item["name"],
                category=item["category"],
                year=item["year"],
                author=item["author"],
                pages=item["pages"],
            )
        except InvalidBookError:
            raise BrokenFailError("Неверные данные книги")

        if book.item_id in temp_items:
            raise DuplicateIdError("Дубликат ID в файле")

        temp_items[book.item_id] = book

    # Если ни одной ошибки не было — заменяем данные в каталоге
    catalog.replace_all(temp_items)