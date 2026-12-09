
from django.db import transaction

from catalog.models import Book,BookCopy
from academics.models import Grade


@transaction.atomic
def create_book(*, title, subject, grade, isbn=None, edition="", publisher=""):

    # Lock the grade record to coordinate book creation
    locked_grade = Grade.objects.select_for_update().get(
        pk=grade.pk
    )

    # Find the highest book number for this subject and grade
    last_book = (
        Book.objects
        .filter(subject=subject, grade=locked_grade)
        .order_by("-book_number")
        .first()
    )

    next_number = (
        1 if last_book is None
        else last_book.book_number + 1
    )

    book_code = (
        f"{subject.code}{locked_grade.level:02d}-{next_number:03d}"
    )

    book = Book.objects.create(
        title=title,
        subject=subject,
        grade=locked_grade,
        isbn=isbn,
        edition=edition,
        publisher=publisher,
        book_number=next_number,
        book_code=book_code,
    )

    return book


@transaction.atomic
def create_book_copy(*, book, acquired_at=None):
    # Lock the parent textbook
    locked_book = Book.objects.select_for_update().get(pk=book.pk)

    # Find the highest existing copy number
    last_copy = (
        BookCopy.objects
        .filter(book=locked_book)
        .order_by("-copy_number")
        .first()
    )

    next_number = 1 if last_copy is None else last_copy.copy_number + 1

    copy_code = f"{locked_book.book_code}-{next_number:03d}"

    return BookCopy.objects.create(
        book=locked_book,
        copy_number=next_number,
        copy_code=copy_code,
        acquired_at=acquired_at,
    )