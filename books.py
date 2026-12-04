"""Persistence and operations for the Shelfmark book collection."""

import json
import os
import tempfile
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path
from typing import List


@dataclass
class Book:
    title: str
    author: str
    year: int
    read: bool = False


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
            return [Book(**item) for item in data]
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
        query = query.casefold()
        return [book for book in self.books if query in book.title.casefold()]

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

    def remove(self, title: str) -> bool:
        for index, book in enumerate(self.books):
            if book.title.casefold() == title.strip().casefold():
                updated = self.books[:index] + self.books[index + 1:]
                self._save(updated)
                self.books = updated
                return True
        return False
