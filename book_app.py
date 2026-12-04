"""A small terminal app for managing a book collection."""

import argparse
import os
import sys
from pathlib import Path

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from books import BookCollection, CollectionError, InvalidBookError


ROOT = Path(__file__).resolve().parent
console = Console()
error_console = Console(stderr=True)


def create_parser():
    parser = argparse.ArgumentParser(
        prog="shelfmark",
        description="A clear view of your reading list.",
        epilog="Use a command followed by --help for its options.",
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=Path(os.environ.get("SHELFMARK_DATA", ROOT / "data.json")),
        help="collection JSON file (default: bundled sample data)",
    )
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("list", help="show the collection")
    search = commands.add_parser("search", help="search book titles")
    search.add_argument("query", help="title or part of a title")
    add = commands.add_parser("add", help="add a book")
    add.add_argument("title")
    add.add_argument("author")
    add.add_argument("year", type=int)
    remove = commands.add_parser("remove", help="remove a book by title")
    remove.add_argument("title")
    return parser


def show_welcome():
    console.print(
        Panel(
            "[bold]Your reading list, in one place.[/bold]\n"
            "[dim]Browse your collection or search for a title.[/dim]",
            title="[bold cyan]SHELFMARK[/bold cyan]",
            subtitle="[dim]A book collection for the terminal[/dim]",
            border_style="cyan",
            padding=(1, 2),
        )
    )
    commands = Table(box=None, show_header=False, padding=(0, 3))
    commands.add_column(style="bold cyan")
    commands.add_column()
    commands.add_row("list", "Show your collection")
    commands.add_row('search "title"', "Find a book by title")
    commands.add_row('add "title" "author" year', "Add a book")
    commands.add_row('remove "title"', "Remove a book")
    console.print(commands)
    console.print("\n[dim]Run python book_app.py --help for options.[/dim]")


def show_books(books, title):
    if not books:
        console.print(Panel("No books found.", title=title, border_style="yellow"))
        return
    table = Table(title=title, box=box.SIMPLE_HEAVY, header_style="bold cyan")
    table.add_column("Title", style="bold")
    table.add_column("Author")
    table.add_column("Year", justify="right")
    table.add_column("Status")
    for book in books:
        table.add_row(
            Text(book.title),
            Text(book.author),
            str(book.year),
            "Read" if book.read else "To read",
        )
    console.print(table)
    console.print(f"[dim]{len(books)} book(s)[/dim]")


def handle_list(collection, args):
    show_books(collection.list_books(), "Your collection")
    return 0


def handle_search(collection, args):
    show_books(collection.search(args.query), "Search results")
    return 0


def handle_add(collection, args):
    book = collection.add(args.title, args.author, args.year)
    console.print(Text(f"Added: {book.title}", style="green"))
    return 0


def handle_remove(collection, args):
    if not collection.remove(args.title):
        error_console.print(Text(f"Book not found: {args.title}", style="yellow"))
        return 1
    console.print(Text(f"Removed: {args.title}", style="green"))
    return 0


COMMANDS = {
    "list": handle_list,
    "search": handle_search,
    "add": handle_add,
    "remove": handle_remove,
}


def main(argv=None):
    parser = create_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        show_welcome()
        return 0
    try:
        collection = BookCollection(args.data)
        return COMMANDS[args.command](collection, args)
    except InvalidBookError as exc:
        error_console.print(Text(f"Invalid book: {exc}", style="bold red"))
        return 1
    except CollectionError as exc:
        error_console.print(Text(f"Collection error: {exc}", style="bold red"))
        return 1


if __name__ == "__main__":
    sys.exit(main())
