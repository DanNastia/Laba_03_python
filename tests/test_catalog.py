import json
import pytest

from library_catalog.models import Book
from library_catalog.catalog import Catalog
from library_catalog.storage import save_to_json, load_to_json
from library_catalog.errors import InvalidBookError, DuplicateIdError, BookNotFoundError, BrokenFailError



def make_books():
    book1 = Book("b1", "Война и мир", "Классика", 1869, "Лев Толстой", 1225)
    book2 = Book("b2", "Мастер и Маргарита", "Классика", 1967, "Михаил Булгаков", 480)
    book3 = Book("b3", "Дюна", "Фантастика", 1965, "Фрэнк Герберт", 700)
    return book1, book2, book3


def test_create_valid_and_invalid_entity():
    book = Book("b1", "Война и мир", "Классика", 1869, "Лев Толстой", 1225)
    assert book.item_id == "b1"
    assert book.name == "Война и мир"

    with pytest.raises(InvalidBookError):
        Book("", "Название", "Жанр", 2000, "Автор", 100)

    with pytest.raises(InvalidBookError):
        Book("b2", "Название", "Жанр", -10, "Автор", 100)

    with pytest.raises(InvalidBookError):
        Book("b3", "Название", "Жанр", 2000, "Автор", 0)



def test_add_get_remove():
    book1, _, _ = make_books()
    catalog = Catalog()

    catalog.add(book1)
    assert len(catalog) == 1
    assert "b1" in catalog
    assert catalog.get("b1") == book1

    catalog.remove("b1")
    assert len(catalog) == 0
    assert "b1" not in catalog

    with pytest.raises(BookNotFoundError):
        catalog.get("b1")

    with pytest.raises(BookNotFoundError):
        catalog.remove("b1")


def test_duplicate_id():
    book1, _, _ = make_books()
    catalog = Catalog()
    catalog.add(book1)

    duplicate = Book("b1", "Другая книга", "Наука", 2020, "Иванов", 200)
    with pytest.raises(DuplicateIdError):
        catalog.add(duplicate)


def test_search_by_category_and_name():
    book1, book2, book3 = make_books()
    catalog = Catalog()
    catalog.add(book1)
    catalog.add(book2)
    catalog.add(book3)

    classics = catalog.find_by_category("Классика")
    assert classics == [book1, book2]

    found = catalog.find_by_name("мастер")
    assert found == [book2]


def test_iteration_order():
    book1, book2, book3 = make_books()
    catalog = Catalog()
    catalog.add(book3)
    catalog.add(book1)
    catalog.add(book2)

    assert list(catalog) == [book3, book1, book2]


def test_json_round_trip(tmp_path):
    book1, book2, _ = make_books()
    catalog = Catalog()
    catalog.add(book1)
    catalog.add(book2)

    file_path = tmp_path / "catalog.json"
    save_to_json(catalog, str(file_path))

    loaded_catalog = Catalog()
    load_to_json(loaded_catalog, str(file_path))

    assert list(loaded_catalog) == [book1, book2]


def test_corrupted_json_and_unknown_version(tmp_path):
    catalog = Catalog()

    broken_file = tmp_path / "broken.json"
    broken_file.write_text("{broken json...", encoding="utf-8")

    with pytest.raises(BrokenFailError):
        load_to_json(catalog, str(broken_file))

    wrong_version_file = tmp_path / "wrong_version.json"
    wrong_version_file.write_text(
        json.dumps({"format_version": 999, "items": []}),
        encoding="utf-8",
    )

    with pytest.raises(InvalidBookError):
        load_to_json(catalog, str(wrong_version_file))


def test_no_partial_update_on_load_error(tmp_path):
    book1, _, _ = make_books()
    catalog = Catalog()
    catalog.add(book1)

    bad_data = {
        "format_version": 1,
        "items": [
            {
                "item_id": "b2",
                "name": "Хорошая книга",
                "category": "Жанр",
                "year": 2000,
                "author": "Автор",
                "pages": 100,
            },
            {
                "item_id": "b3",
                "name": "Сломанная книга",
                "category": "Жанр",
                "year": -10,
                "author": "Автор",
                "pages": 100,
            },
        ],
    }

    bad_file = tmp_path / "partial_bad.json"
    bad_file.write_text(json.dumps(bad_data, ensure_ascii=False), encoding="utf-8")

    with pytest.raises(BrokenFailError):
        load_to_json(catalog, str(bad_file))

    assert list(catalog) == [book1]
