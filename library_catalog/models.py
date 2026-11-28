from dataclasses import dataclass
from library_catalog.errors import InvalidBookError

@dataclass
class Book:
    item_id: str
    name: str
    category: str
    year: int
    author: str
    pages: int

    def __post_init__(self) -> None:

        if type(self.item_id) is not str or not self.item_id.strip():
            raise InvalidBookError(f"ID книги должен быть непустой строкой")
        if type(self.name) is not str or not self.name.strip():
            raise InvalidBookError(f"Название книги должно быть непустой строкой")
        if type(self.category) is not str or not self.category.strip():
            raise InvalidBookError(f"Жанр книги должен быть непустой строкой")
        if type(self.year) is not int or (self.year < 1564):
            raise InvalidBookError(f"Год издания книги должен быть числом >= 1564 ")
        if type(self.author) is not str or not self.author.strip():
            raise InvalidBookError(f"Имя и фамили автора должны быть непустой строкой")
        if type(self.pages) is not int or (self.pages <= 0):
            raise InvalidBookError(f"Количество страниц книги должно быть числом")