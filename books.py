"""Persistence and operations for the BookApp book collection."""

import json
import os
import tempfile
import uuid
from dataclasses import asdict, dataclass, field, replace
from datetime import date
from pathlib import Path
from typing import Callable, Dict, List


@dataclass
class Book:
    title: str
    author: str
    year: int
    read: bool = False
    id: str = field(default_factory=lambda: uuid.uuid4().hex)


class CollectionError(Exception):
    """The collection could not be read or saved."""


class InvalidBookError(ValueError):
    """A book does not meet the collection's input rules."""


class BookCollection:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.books = self._load()

    def _load(self) -> List[Book]:
        if not self.path.exists():
            return []
        try:
            with self.path.open(encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("the top-level value must be a list")
            books = []
            for index, item in enumerate(data):
                if not isinstance(item, dict):
                    raise ValueError("each book must be an object")
                if "id" not in item:
                    # Keep IDs stable for older data until the next save.
                    item = dict(item)
                    contents = json.dumps(item, sort_keys=True, separators=(",", ":"))
                    item["id"] = uuid.uuid5(uuid.NAMESPACE_OID, f"{index}:{contents}").hex
                books.append(Book(**item))
            if any(not isinstance(book.id, str) or not book.id for book in books):
                raise ValueError("each book must have a valid ID")
            if len({book.id for book in books}) != len(books):
                raise ValueError("book IDs must be unique")
            if any(not isinstance(book.read, bool) for book in books):
                raise ValueError("the read status must be true or false")
            return books
        except (OSError, ValueError, TypeError) as exc:
            raise CollectionError(f"Cannot read {self.path}: {exc}") from exc

    def _save(self, books: List[Book]) -> None:
        temp_path = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent, delete=False
            ) as file:
                temp_path = Path(file.name)
                json.dump([asdict(book) for book in books], file, indent=2)
                file.write("\n")
            os.replace(temp_path, self.path)
        except OSError as exc:
            raise CollectionError(f"Cannot save {self.path}: {exc}") from exc
        finally:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

    def list_books(self) -> List[Book]:
        return list(self.books)

    def search(self, query: str) -> List[Book]:
        normalized_query = query.casefold()
        return [book for book in self.books if normalized_query in book.title.casefold()]

    def add(self, title: str, author: str, year: int) -> Book:
        if not isinstance(title, str) or not isinstance(author, str):
            raise InvalidBookError("Title and author must be text.")
        if not title.strip() or not author.strip():
            raise InvalidBookError("Title and author must not be blank.")
        if type(year) is not int:
            raise InvalidBookError("Year must be an integer.")
        if year < 1 or year > date.today().year:
            raise InvalidBookError("Year must be between 1 and the current year.")
        book = Book(title=title.strip(), author=author.strip(), year=year)
        updated = [*self.books, book]
        self._save(updated)
        self.books = updated
        return book

    def set_read(self, book_id: str, read: bool) -> bool:
        for index, book in enumerate(self.books):
            if book.id == book_id:
                updated = list(self.books)
                updated[index] = replace(book, read=read)
                self._save(updated)
                self.books = updated
                return True
        return False

    def remove(self, book_id: str) -> bool:
        for index, book in enumerate(self.books):
            if book.id == book_id:
                updated = self.books[:index] + self.books[index + 1:]
                self._save(updated)
                self.books = updated
                return True
        return False


DEFAULT_SORT = "added"

SORTERS: Dict[str, Callable[[List[Book]], List[Book]]] = {
    "added": lambda books: list(books),
    "title": lambda books: sorted(books, key=lambda book: book.title.casefold()),
    "author": lambda books: sorted(
        books, key=lambda book: (book.author.casefold(), book.title.casefold())
    ),
    "newest": lambda books: sorted(books, key=lambda book: book.year, reverse=True),
}


def sort_books(books: List[Book], order: str) -> List[Book]:
    return SORTERS.get(order, SORTERS[DEFAULT_SORT])(books)
