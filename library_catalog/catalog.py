from library_catalog.errors import DuplicateIdError, BookNotFoundError, InvalidBookError
from .models import Book


class Catalog:
    """
    Каталог книг.
    Порядок итерации детерминирован: элементы возвращаются в порядке их добавления.
    """

    def __init__(self) -> None:
        self.items = {} #Словарь для хранения книг в формате ключ значение

    def add(self, item: Book) -> None:

        if type(item) is not Book:
            raise InvalidBookError(f"Можно добавлять книгу только с полной её характеристикой")
        
        if item.item_id in self.items:
            raise DuplicateIdError(f"Книга с {item.item_id} уже существует в каталоге")

        self.items[item.item_id] = item # сохранение конкретной книги под её индивидуальном айди

    def get(self, item_id: str) -> Book:

        if item_id not in self.items:
            raise BookNotFoundError(f"Книга с {item_id} не найдена в каталоге")
        
        return self.items[item_id]

    def remove(self, item_id: str) -> None:

        if item_id not in self.items:
            raise BookNotFoundError(f"Книга с {item_id} не найдена каталоге")
        
        self.items.pop(item_id)

    def find_by_category(self, category: str) -> list[Book]:

        result_category = []

        for item in self.items.values():
            if item.category == category:
                result_category.append(item)

        return result_category

    def find_by_name(self, query: str) -> list[Book]:

        result_name = []
        query = query.lower()

        for item in self.items.values():
            if query in item.name.lower():
                result_name.append(item)
        return result_name

    def __len__(self) -> int:
        return len(self.items)

    def __iter__(self):

        return iter(self.items.values()) # Итерация по значениям словаря в порядке добавления

    def __contains__(self, item_id: str) -> bool:

        return item_id in self.items

    def replace_all(self, new_items: dict[str, Book]) -> None:
        self.items = new_items




        




